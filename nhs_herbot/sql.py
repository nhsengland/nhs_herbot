"""SQL Server database interaction module."""

import re
from pathlib import Path
from typing import Any, Mapping, Optional, Union

from loguru import logger
import pandas as pd

from nhs_herbot.errors import (
    DatabaseConnectionError,
    InvalidParametersError,
    SQLExecutionError,
)
from nhs_herbot.odbc_utils import ODBCDriverDetector, validate_odbc_setup


class SQLServer:
    """
    SQL Server database operations interface.

    Parameters
    ----------
    server : str
        SQL Server instance name
    uid : str
        User ID for authentication
    database : str
        Database name to connect to
    driver : str, optional
        ODBC driver version, by default "ODBC Driver 17 for SQL Server"
    timeout : int, optional
        Connection timeout in seconds, by default 30

    Examples
    --------
    >>> sql = SQLServer("myserver", "myuser", "mydatabase")
    >>> df = sql.query("SELECT * FROM table")
    >>> df2 = sql.query_from_file("query.sql", params={"param": "value"})
    """

    def __init__(
        self,
        server: str,
        uid: str,
        database: str,
        driver: str = "ODBC Driver 17 for SQL Server",
        timeout: int = 30,
    ):
        # Validate ODBC setup before proceeding
        validate_odbc_setup()

        # Get pyodbc module
        pyodbc = ODBCDriverDetector.get_pyodbc()
        if pyodbc is None:
            raise ImportError("pyodbc is required but not available")

        self._pyodbc = pyodbc
        self.server = server
        self.uid = uid
        self.database = database
        self.driver = driver
        self.timeout = timeout
        self._engine = None
        self._text = None

        # Validate inputs
        if not all([server, uid, database]):
            raise InvalidParametersError("Server, UID, and database must all be provided")

        if timeout <= 0:
            raise InvalidParametersError("Timeout must be positive")

        self._connect()

    def _connect(self) -> None:
        """Create and verify a SQLAlchemy engine for SQL Server."""
        pyodbc = ODBCDriverDetector.get_pyodbc()
        if pyodbc is None:
            raise ImportError("pyodbc is required for SQL Server support")

        try:
            from sqlalchemy import create_engine, text
            from sqlalchemy.engine import URL
        except ImportError as e:
            raise ImportError(
                "SQL Server support requires SQLAlchemy. Install it with "
                "`pip install nhs-herbot[sql]`."
            ) from e

        self._pyodbc = pyodbc
        conn_str = (
            f"DRIVER={{{self.driver}}};"
            f"SERVER={self.server};"
            f"UID={self.uid};"
            f"DATABASE={self.database};"
            f"TIMEOUT={self.timeout};"
            "Authentication=ActiveDirectoryInteractive;"
        )

        try:
            logger.info(
                f"Connecting to database '{self.database}' on server '{self.server}'"
            )
            connection_url = URL.create(
                "mssql+pyodbc",
                query={"odbc_connect": conn_str},
            )
            self._engine = create_engine(connection_url, pool_pre_ping=True)
            # Verify credentials and connectivity now, rather than deferring
            # connection errors until the first query.
            with self._engine.connect():
                pass
            self._text = text
            logger.success("Database connection successful")
        except Exception as e:
            if self._engine is not None:
                self._engine.dispose()
                self._engine = None
            error_msg = (
                f"Failed to connect to database '{self.database}' "
                f"on server '{self.server}': {str(e)}"
            )
            raise DatabaseConnectionError(error_msg) from e

    def _apply_identifier_replacements(
        self,
        sql: str,
        identifier_replacements: Optional[Mapping[str, str]],
    ) -> str:
        """Replace explicitly declared SQL identifier placeholders with quoted names.

        SQL bind parameters are for values, not table or schema names. Identifiers
        therefore use a separate opt-in mapping and are quoted by the active dialect.
        Each placeholder represents one identifier component; qualify names by using
        separate placeholders, for example ``{schema}.{table}``.
        """
        placeholders = set(re.findall(r"\{([A-Za-z_][A-Za-z0-9_]*)\}", sql))
        replacements = dict(identifier_replacements or {})

        if not placeholders and replacements:
            raise InvalidParametersError(
                "identifier_replacements was provided, but the SQL contains no "
                "identifier placeholders"
            )
        if placeholders and not replacements:
            raise InvalidParametersError(
                "SQL contains identifier placeholders; pass them explicitly using "
                "identifier_replacements"
            )
        missing = placeholders - replacements.keys()
        extra = replacements.keys() - placeholders
        if missing or extra:
            details = []
            if missing:
                details.append(f"missing identifiers: {', '.join(sorted(missing))}")
            if extra:
                details.append(f"unused identifiers: {', '.join(sorted(extra))}")
            raise InvalidParametersError("; ".join(details))

        if not placeholders:
            return sql
        if self._engine is None:
            raise SQLExecutionError("No database engine available")

        preparer = self._engine.dialect.identifier_preparer

        def quote_identifier(match: re.Match[str]) -> str:
            name = replacements[match.group(1)]
            if (
                not isinstance(name, str)
                or not name
                or "." in name
                or any(ord(character) < 32 for character in name)
            ):
                raise InvalidParametersError(
                    "Each identifier must be a non-empty, single identifier component "
                    "without control characters or dots"
                )
            return preparer.quote_identifier(name)

        return re.sub(r"\{([A-Za-z_][A-Za-z0-9_]*)\}", quote_identifier, sql)

    def query(
        self,
        sql: str,
        params: Optional[Mapping[str, Any]] = None,
        identifier_replacements: Optional[Mapping[str, str]] = None,
    ) -> pd.DataFrame:
        """
        Execute a parameterized SQL query and return results as a DataFrame.

        Values must be supplied through named SQLAlchemy bind parameters, e.g.
        ``WHERE status = :status`` with ``params={"status": "active"}``.
        SQL identifiers can only be substituted explicitly with
        ``identifier_replacements`` and are quoted by the SQL dialect.

        Parameters
        ----------
        sql : str
            SQL query to execute
        params : Mapping[str, Any], optional
            Values for named bind parameters
        identifier_replacements : Mapping[str, str], optional
            Explicit schema/table/column identifier replacements

        Returns
        -------
        pd.DataFrame
            Query results
        """
        if not sql or not sql.strip():
            raise InvalidParametersError("SQL query cannot be empty")
        if self._engine is None or self._text is None:
            raise SQLExecutionError("No database engine available")

        try:
            statement = self._apply_identifier_replacements(sql, identifier_replacements)
            logger.info("Executing SQL query")
            with self._engine.connect() as connection:
                df = pd.read_sql(self._text(statement), connection, params=dict(params or {}))
            logger.info(
                f"Query executed successfully, returned {len(df)} rows and {len(df.columns)} columns"
            )
            return df
        except (InvalidParametersError, SQLExecutionError):
            raise
        except Exception as e:
            error_msg = f"Failed to execute SQL query: {str(e)}"
            raise SQLExecutionError(error_msg) from e

    def query_from_file(
        self,
        file_path: Union[str, Path],
        params: Optional[Mapping[str, Any]] = None,
        identifier_replacements: Optional[Mapping[str, str]] = None,
    ) -> pd.DataFrame:
        """
        Load a SQL file and execute it with bound values and optional quoted identifiers.

        Parameters
        ----------
        file_path : Union[str, Path]
            Path to SQL file
        params : Mapping[str, Any], optional
            Values for named bind parameters in the SQL file
        identifier_replacements : Mapping[str, str], optional
            Explicit identifier placeholders, such as {"schema": "dbo", "table": "records"}

        Returns
        -------
        pd.DataFrame
            Query results
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise InvalidParametersError(f"SQL file not found: {file_path}")
        if not file_path.is_file():
            raise InvalidParametersError(f"Path is not a file: {file_path}")

        try:
            logger.info(f"Reading SQL query from file: {file_path}")
            sql = file_path.read_text(encoding="utf-8")
            return self.query(
                sql,
                params=params,
                identifier_replacements=identifier_replacements,
            )
        except (InvalidParametersError, SQLExecutionError):
            raise
        except OSError as e:
            raise InvalidParametersError(f"Failed to read SQL file '{file_path}': {e}") from e

    def close(self) -> None:
        """Dispose of the SQLAlchemy connection pool."""
        if self._engine is not None:
            try:
                self._engine.dispose()
                self._engine = None
                logger.info("Database connection closed")
            except Exception as e:
                logger.warning(f"Error closing database connection: {str(e)}")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

    def write_dataframe(
        self,
        df: pd.DataFrame,
        table_name: str,
        schema: str = "dbo",
        if_exists: str = "fail",
        index: bool = False,
        method: Optional[str] = None,
        chunksize: Optional[int] = None,
    ) -> None:
        """
        Write a pandas DataFrame to a SQL Server table.

        Parameters
        ----------
        df : pd.DataFrame
            DataFrame to write
        table_name : str
            Name of the target table
        schema : str, optional
            Database schema, by default "dbo"
        if_exists : str, optional
            How to behave if table exists {'fail', 'replace', 'append'}, by default "fail"
        index : bool, optional
            Whether to write DataFrame index as a column, by default False
        method : str, optional
            Method to use for writing {'multi', None, callable}, by default None
        chunksize : int, optional
            Number of rows to write at a time, by default None

        Raises
        ------
        InvalidParametersError
            If parameters are invalid
        SQLExecutionError
            If write operation fails
        """
        if df is None or df.empty:
            raise InvalidParametersError("DataFrame cannot be None or empty")

        if not table_name or not table_name.strip():
            raise InvalidParametersError("Table name cannot be empty")

        if if_exists not in ["fail", "replace", "append"]:
            raise InvalidParametersError("if_exists must be 'fail', 'replace', or 'append'")

        valid_methods = [None, "multi"]
        if method is not None and method not in valid_methods:
            raise InvalidParametersError("method must be None or 'multi'")

        try:
            full_table_name = f"{schema}.{table_name}"
            logger.info(f"Writing DataFrame to table {full_table_name}")
            df.to_sql(
                name=table_name,
                con=self._engine,
                schema=schema,
                if_exists=if_exists,  # type: ignore
                index=index,
                method=method,  # type: ignore
                chunksize=chunksize,
            )
            logger.info(f"Successfully wrote {len(df)} rows to {full_table_name}")
        except Exception as e:
            error_msg = f"Failed to write DataFrame to {schema}.{table_name}: {str(e)}"
            raise SQLExecutionError(error_msg) from e

    def execute_non_query(
        self,
        sql: str,
        params: Optional[Mapping[str, Any]] = None,
        identifier_replacements: Optional[Mapping[str, str]] = None,
    ) -> int:
        """
        Execute a parameterized non-query SQL statement (INSERT, UPDATE, DELETE, etc.).

        Use named bind parameters for values, e.g. ``SET status = :status``.
        Identifiers must be supplied separately through ``identifier_replacements``.

        Returns
        -------
        int
            Number of rows affected
        """
        if not sql or not sql.strip():
            raise InvalidParametersError("SQL statement cannot be empty")
        if self._engine is None or self._text is None:
            raise SQLExecutionError("No database engine available")

        try:
            statement = self._apply_identifier_replacements(sql, identifier_replacements)
            logger.info("Executing non-query SQL statement")
            with self._engine.begin() as connection:
                result = connection.execute(self._text(statement), dict(params or {}))
                rowcount = result.rowcount
            logger.info(f"Non-query executed successfully, {rowcount} rows affected")
            return rowcount
        except (InvalidParametersError, SQLExecutionError):
            raise
        except Exception as e:
            error_msg = f"Failed to execute non-query: {str(e)}"
            raise SQLExecutionError(error_msg) from e

    def execute_non_query_from_file(
        self,
        file_path: Union[str, Path],
        params: Optional[Mapping[str, Any]] = None,
        identifier_replacements: Optional[Mapping[str, str]] = None,
    ) -> int:
        """Execute a parameterized non-query SQL statement from a file."""
        file_path = Path(file_path)
        if not file_path.exists():
            raise InvalidParametersError(f"SQL file not found: {file_path}")
        if not file_path.is_file():
            raise InvalidParametersError(f"Path is not a file: {file_path}")

        try:
            logger.info(f"Reading non-query SQL from file: {file_path}")
            sql_content = file_path.read_text(encoding="utf-8")
            return self.execute_non_query(
                sql_content,
                params=params,
                identifier_replacements=identifier_replacements,
            )
        except (InvalidParametersError, SQLExecutionError):
            raise
        except OSError as e:
            raise InvalidParametersError(
                f"Failed to read SQL file '{file_path}': {e}"
            ) from e

    def bulk_insert(
        self,
        df: pd.DataFrame,
        table_name: str,
        schema: str = "dbo",
        batch_size: int = 1000,
    ) -> None:
        """
        Perform bulk insert using SQL Server's bulk insert capabilities.

        Parameters
        ----------
        df : pd.DataFrame
            DataFrame to insert
        table_name : str
            Target table name
        schema : str, optional
            Database schema, by default "dbo"
        batch_size : int, optional
            Number of rows to insert per batch, by default 1000

        Raises
        ------
        InvalidParametersError
            If parameters are invalid
        SQLExecutionError
            If bulk insert fails
        """
        if df is None or df.empty:
            raise InvalidParametersError("DataFrame cannot be None or empty")

        if not table_name or not table_name.strip():
            raise InvalidParametersError("Table name cannot be empty")

        if batch_size <= 0:
            raise InvalidParametersError("Batch size must be positive")

        try:
            full_table_name = f"{schema}.{table_name}"
            logger.info(f"Starting bulk insert to {full_table_name} with batch size {batch_size}")

            # Use pandas to_sql with method='multi' for better performance
            df.to_sql(
                name=table_name,
                con=self._engine,
                schema=schema,
                if_exists="append",
                index=False,
                method="multi",
                chunksize=batch_size,
            )

            logger.info(f"Bulk insert completed: {len(df)} rows inserted to {full_table_name}")

        except Exception as e:
            error_msg = f"Bulk insert failed for {schema}.{table_name}: {str(e)}"
            raise SQLExecutionError(error_msg) from e

    def create_table_from_dataframe(
        self,
        df: pd.DataFrame,
        table_name: str,
        schema: str = "dbo",
        dtype_mapping: Optional[dict[str, str]] = None,
    ) -> None:
        """
        Create a new table based on DataFrame structure.

        Parameters
        ----------
        df : pd.DataFrame
            DataFrame to base table structure on
        table_name : str
            Name of table to create
        schema : str, optional
            Database schema, by default "dbo"
        dtype_mapping : dict, optional
            Optional mapping of column names to SQL types, by default None

        Raises
        ------
        InvalidParametersError
            If parameters are invalid
        SQLExecutionError
            If table creation fails
        """
        if df is None or df.empty:
            raise InvalidParametersError("DataFrame cannot be None or empty")

        if not table_name or not table_name.strip():
            raise InvalidParametersError("Table name cannot be empty")

        try:
            full_table_name = f"{schema}.{table_name}"
            logger.info(f"Creating table {full_table_name} from DataFrame structure")

            # Write just the structure (0 rows) to create the table
            empty_df = df.iloc[0:0].copy()

            # Apply dtype mapping if provided
            if dtype_mapping:
                logger.info(f"Applying {len(dtype_mapping)} data type mappings")
                empty_df = empty_df.astype(dtype_mapping)

            empty_df.to_sql(
                name=table_name,
                con=self._engine,
                schema=schema,
                if_exists="fail",
                index=False,
            )

            logger.info(f"Table {full_table_name} created successfully")

        except Exception as e:
            error_msg = f"Failed to create table {schema}.{table_name}: {str(e)}"
            raise SQLExecutionError(error_msg) from e

    def table_exists(self, table_name: str, schema: str = "dbo") -> bool:
        """
        Check if a table exists in the database using bound parameters.

        Parameters
        ----------
        table_name : str
            Name of table to check
        schema : str, optional
            Database schema, by default "dbo"

        Returns
        -------
        bool
            True if the table exists, False otherwise
        """
        if not table_name or not table_name.strip():
            raise InvalidParametersError("Table name cannot be empty")
        if self._engine is None or self._text is None:
            raise SQLExecutionError("No database engine available")

        statement = self._text(
            """
            SELECT COUNT(*) AS table_count
            FROM INFORMATION_SCHEMA.TABLES
            WHERE TABLE_SCHEMA = :schema AND TABLE_NAME = :table_name
            """
        )
        try:
            with self._engine.connect() as connection:
                result = connection.execute(
                    statement,
                    {"schema": schema, "table_name": table_name},
                )
                return bool(result.scalar())
        except Exception as e:
            error_msg = f"Failed to check if table {schema}.{table_name} exists: {str(e)}"
            raise SQLExecutionError(error_msg) from e
