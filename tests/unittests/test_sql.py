"""Tests for the SQL Server SQLAlchemy integration."""

import warnings

import pandas as pd
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.dialects import mssql

from nhs_herbot.errors import (
    DatabaseConnectionError,
    InvalidParametersError,
    SQLExecutionError,
)
from nhs_herbot.sql import SQLServer


def make_sql_server(engine):
    """Create a SQLServer instance around a supplied engine for isolated unit tests."""
    sql = object.__new__(SQLServer)
    sql._engine = engine
    sql._text = text
    return sql


class TestSQLServer:
    """Tests for SQLServer."""

    def test_init_builds_sqlalchemy_engine(self, mock_pyodbc, mocker):
        engine = mocker.MagicMock()
        create_engine_mock = mocker.patch("sqlalchemy.create_engine", return_value=engine)

        sql = SQLServer("server", "user", "database")

        assert sql.server == "server"
        assert sql.uid == "user"
        assert sql.database == "database"
        assert sql.driver == "ODBC Driver 17 for SQL Server"
        assert sql.timeout == 30
        engine.connect.assert_called_once()
        url = create_engine_mock.call_args.args[0]
        assert url.drivername == "mssql+pyodbc"
        assert "odbc_connect" in url.query

    def test_init_connection_failure(self, mock_pyodbc, mocker):
        engine = mocker.MagicMock()
        engine.connect.side_effect = Exception("Connection failed")
        mocker.patch("sqlalchemy.create_engine", return_value=engine)

        with pytest.raises(DatabaseConnectionError):
            SQLServer("server", "user", "database")

        engine.dispose.assert_called_once()

    def test_init_invalid_parameters(self, mock_pyodbc):
        with pytest.raises(InvalidParametersError):
            SQLServer("", "user", "database")
        with pytest.raises(InvalidParametersError):
            SQLServer("server", "", "database")
        with pytest.raises(InvalidParametersError):
            SQLServer("server", "user", "")
        with pytest.raises(InvalidParametersError):
            SQLServer("server", "user", "database", timeout=-1)

    def test_query_uses_bound_parameters(self, mocker):
        engine = mocker.MagicMock()
        connection = mocker.MagicMock()
        engine.connect.return_value.__enter__.return_value = connection
        mock_df = pd.DataFrame({"col1": [1, 2]})
        read_sql = mocker.patch("nhs_herbot.sql.pd.read_sql", return_value=mock_df)
        sql = make_sql_server(engine)

        result = sql.query(
            "SELECT * FROM records WHERE status = :status",
            params={"status": "active' OR 1=1 --"},
        )

        assert result.equals(mock_df)
        statement, passed_connection = read_sql.call_args.args
        assert "status = :status" in str(statement)
        assert passed_connection is connection
        assert read_sql.call_args.kwargs["params"] == {
            "status": "active' OR 1=1 --"
        }

    def test_query_does_not_emit_pandas_raw_connection_warning(self):
        engine = create_engine("sqlite://")
        sql = make_sql_server(engine)
        try:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                result = sql.query(
                    "SELECT :value AS value",
                    params={"value": "parameterized"},
                )
            assert result.loc[0, "value"] == "parameterized"
            assert not any(
                "pandas only supports SQLAlchemy connectable" in str(item.message)
                for item in caught
            )
        finally:
            sql.close()

    def test_query_empty_sql(self, mocker):
        sql = make_sql_server(mocker.MagicMock())
        with pytest.raises(InvalidParametersError):
            sql.query("")

    def test_query_execution_error(self, mocker):
        engine = mocker.MagicMock()
        connection = mocker.MagicMock()
        engine.connect.return_value.__enter__.return_value = connection
        mocker.patch(
            "nhs_herbot.sql.pd.read_sql",
            side_effect=Exception("SQL error"),
        )
        sql = make_sql_server(engine)

        with pytest.raises(SQLExecutionError):
            sql.query("SELECT * FROM records")

    def test_query_from_file_uses_params_and_quoted_identifiers(self, mocker, tmp_path):
        engine = mocker.MagicMock()
        engine.dialect = mssql.dialect()
        connection = mocker.MagicMock()
        engine.connect.return_value.__enter__.return_value = connection
        mock_df = pd.DataFrame({"record_id": [1]})
        read_sql = mocker.patch("nhs_herbot.sql.pd.read_sql", return_value=mock_df)
        sql = make_sql_server(engine)
        sql_file = tmp_path / "query.sql"
        sql_file.write_text(
            "SELECT * FROM {schema}.{table} WHERE status = :status",
            encoding="utf-8",
        )

        result = sql.query_from_file(
            sql_file,
            params={"status": "active"},
            identifier_replacements={"schema": "dbo", "table": "records"},
        )

        assert result.equals(mock_df)
        statement = read_sql.call_args.args[0]
        assert "[dbo].[records]" in str(statement)
        assert read_sql.call_args.kwargs["params"] == {"status": "active"}

    def test_query_from_file_requires_explicit_identifier_mapping(self, mocker, tmp_path):
        sql = make_sql_server(mocker.MagicMock())
        sql_file = tmp_path / "query.sql"
        sql_file.write_text("SELECT * FROM {table}", encoding="utf-8")

        with pytest.raises(InvalidParametersError, match="identifier_replacements"):
            sql.query_from_file(sql_file)

    def test_query_from_file_not_found(self, mocker):
        sql = make_sql_server(mocker.MagicMock())
        with pytest.raises(InvalidParametersError, match="SQL file not found"):
            sql.query_from_file("missing.sql")

    def test_identifier_replacements_quote_and_escape_names(self, mocker):
        engine = mocker.MagicMock()
        engine.dialect = mssql.dialect()
        sql = make_sql_server(engine)

        statement = sql._apply_identifier_replacements(
            "SELECT * FROM {table}",
            {"table": "patient]records"},
        )

        assert statement == "SELECT * FROM [patient]]records]"

    def test_identifier_replacements_reject_qualified_value(self, mocker):
        engine = mocker.MagicMock()
        engine.dialect = mssql.dialect()
        sql = make_sql_server(engine)

        with pytest.raises(InvalidParametersError, match="single identifier"):
            sql._apply_identifier_replacements(
                "SELECT * FROM {table}",
                {"table": "dbo.records"},
            )

    def test_identifier_replacements_reject_missing_mapping(self, mocker):
        sql = make_sql_server(mocker.MagicMock())
        with pytest.raises(InvalidParametersError, match="identifier_replacements"):
            sql._apply_identifier_replacements("SELECT * FROM {table}", None)

    def test_execute_non_query_uses_bound_parameters(self, mocker):
        engine = mocker.MagicMock()
        connection = mocker.MagicMock()
        connection.execute.return_value.rowcount = 4
        engine.begin.return_value.__enter__.return_value = connection
        sql = make_sql_server(engine)

        rowcount = sql.execute_non_query(
            "UPDATE records SET status = :status WHERE id = :record_id",
            params={"status": "active' OR 1=1 --", "record_id": 7},
        )

        assert rowcount == 4
        statement, params = connection.execute.call_args.args
        assert "status = :status" in str(statement)
        assert params == {"status": "active' OR 1=1 --", "record_id": 7}

    def test_execute_non_query_from_file_passes_params(self, mocker, tmp_path):
        engine = mocker.MagicMock()
        connection = mocker.MagicMock()
        connection.execute.return_value.rowcount = 2
        engine.begin.return_value.__enter__.return_value = connection
        sql = make_sql_server(engine)
        sql_file = tmp_path / "update.sql"
        sql_file.write_text(
            "UPDATE {schema}.{table} SET status = :status",
            encoding="utf-8",
        )

        rowcount = sql.execute_non_query_from_file(
            sql_file,
            params={"status": "processed"},
            identifier_replacements={"schema": "dbo", "table": "records"},
        )

        assert rowcount == 2
        statement, params = connection.execute.call_args.args
        assert "[dbo].[records]" in str(statement)
        assert params == {"status": "processed"}

    def test_execute_non_query_empty_sql(self, mocker):
        sql = make_sql_server(mocker.MagicMock())
        with pytest.raises(InvalidParametersError):
            sql.execute_non_query("")

    def test_execute_non_query_error(self, mocker):
        engine = mocker.MagicMock()
        connection = mocker.MagicMock()
        connection.execute.side_effect = Exception("SQL error")
        engine.begin.return_value.__enter__.return_value = connection
        sql = make_sql_server(engine)

        with pytest.raises(SQLExecutionError):
            sql.execute_non_query("INSERT INTO records (id) VALUES (:record_id)")

    def test_close_disposes_engine(self, mocker):
        engine = mocker.MagicMock()
        sql = make_sql_server(engine)

        sql.close()

        engine.dispose.assert_called_once()
        assert sql._engine is None

    def test_context_manager_closes_engine(self, mocker):
        engine = mocker.MagicMock()
        with make_sql_server(engine) as sql:
            assert isinstance(sql, SQLServer)

        engine.dispose.assert_called_once()

    def test_write_dataframe_uses_engine(self, mocker):
        engine = mocker.MagicMock()
        sql = make_sql_server(engine)
        df = pd.DataFrame({"col1": [1, 2]})
        to_sql = mocker.patch.object(df, "to_sql")

        sql.write_dataframe(df, "records")

        assert to_sql.call_args.kwargs["con"] is engine

    def test_write_dataframe_invalid_params(self, mocker):
        sql = make_sql_server(mocker.MagicMock())
        with pytest.raises(InvalidParametersError):
            sql.write_dataframe(pd.DataFrame(), "records")
        with pytest.raises(InvalidParametersError):
            sql.write_dataframe(pd.DataFrame({"id": [1]}), "")

    def test_table_exists_uses_bound_parameters(self, mocker):
        engine = mocker.MagicMock()
        connection = mocker.MagicMock()
        connection.execute.return_value.scalar.return_value = 1
        engine.connect.return_value.__enter__.return_value = connection
        sql = make_sql_server(engine)

        assert sql.table_exists("records", schema="clinical") is True

        statement, params = connection.execute.call_args.args
        assert "TABLE_SCHEMA = :schema" in str(statement)
        assert params == {"schema": "clinical", "table_name": "records"}

    def test_table_exists_false(self, mocker):
        engine = mocker.MagicMock()
        connection = mocker.MagicMock()
        connection.execute.return_value.scalar.return_value = 0
        engine.connect.return_value.__enter__.return_value = connection
        sql = make_sql_server(engine)

        assert sql.table_exists("missing") is False
