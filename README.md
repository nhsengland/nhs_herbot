# NHS HERBOT

[![CCDS: Project Template](https://img.shields.io/badge/CCDS-Project%20template-328F97?logo=cookiecutter)](https://cookiecutter-data-science.drivendata.org/ "cookiecutter-data-science")
[![RAP Status: Work in Progress](https://img.shields.io/badge/RAP_Status-WIP-red)](https://nhsdigital.github.io/rap-community-of-practice/introduction_to_RAP/levels_of_RAP/ "WIP RAP")
[![licence: MIT](https://img.shields.io/badge/Licence-MIT-yellow.svg)](https://opensource.org/licenses/MIT "MIT License")
[![licence: OGL3](https://img.shields.io/badge/Licence-OGL3-darkgrey "licence: Open Government Licence 3")](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)
[![JIRA EPIC: DC-908](https://img.shields.io/badge/JIRA-DC--908-purple?link=https%3A%2F%2Fnhsd-jira.digital.nhs.uk%2Fbrowse%2FDC-908)](https://nhsd-jira.digital.nhs.uk/browse/DC-908 "DC-908")
[![Tests and Linting](https://github.com/nhsengland/nhs_herbot/actions/workflows/python-package.yml/badge.svg?branch=main)](https://github.com/nhsengland/nhs_herbot/actions/workflows/python-package.yml)
[![Python 3.9](https://img.shields.io/badge/Python-3.9-blue)](https://www.python.org/downloads/release/python-390/)
[![Python 3.10](https://img.shields.io/badge/Python-3.10-blue)](https://www.python.org/downloads/release/python-3100/)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/downloads/release/python-3110/)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue)](https://www.python.org/downloads/release/python-3120/)

``` ascii
.....................................................................
...................####--+++####.....................................
...................#############.....................................
...................#####++++####.....................................
....................-##+---+###-.....................................
.....................##+---+-###+....................................
.....................##-+---+-###....................................
....................+##++----#+###...................................
....................###+-----+#####..................................
....................##-+------######.................................
...................+##-+------+#-###.................................
...................###-+-------##-###................................
...................##++--------+######...............................
...................##++---------##+####..............................
..................+##-+---------+##+####.............................
..................###------------###-####............................
..................##+-------------##+-####...........................
.................+##--++----------+###-###+..........................
.................###---+##+-----+####++-####.........................
.................##+-+++--++########+--++###+........................
...............+###+-++---+#####+-+++-+-+-##########.................
...........+#######+---+##+-------+####++--###########...............
........+#########-+---####++-----##+###-++--#+-+-#####..............
.......+#####++##-#----####+------####+###--++#++-+####..............
.......###+-+-++-++--+-+##++#########+++###+++##+######..............
.......#####--+#-++-+##+###++++#######++++##+#+#######+..............
.......+########++#++######+++++--#######-+++#-#####+................
........-########-+##+++#-##+++++########+++#####+###############+...
..............####-+########++-+############++######################.
..............+#####+--+###+--+++---+-+-++--########+##+###+++#++###.
.........+##############+-++-----------+#####+####-###############+#.
......#############-+-+##################+#+-################-+--++#.
....+#####++######+-+++---++-+--+++-++--++---+++-+###########++---+#.
.-#####+--+#+++##+------++##########-+#+-+++###########....###----+#.
.#####----+######+---+++++##-++++++#####+##########-###+..+###++++##.
.##+-------+##+--+++#################++##+#-----+###+###..###+++--#+.
.#---++++++#########################-+++#+#--+-+++++-###..######+#-#.
.###############+++++++++###+-#++----++++-++++++++#+++##.-##+++++++#.
.################-+###++++####+-######+++++#+++--+++-###-+##########.
.-+#######+-...+##+#####################+---------+#+-###-##########.
................-##+++####++++++-------------------+#####-.+#######+.
.................###+--------------------------------+-###...........
.................###-++++--------------------+###+---++###...........
.................-##-------------++#############+++--+####...........
..................##++++########################+++---+###...........
..................########+############+++######+++----###...........
..................-############++##......####################........
........................#######++##......####################........
........................##---++++##......####################........
........................##----+--##......####################........
........................##+--++-+##......##--------------##..........
......................+###-+++++-######..##--------------####-.......
....................###################+.##--------------+#####-.....
....................#####+########+-+###.##+----------------+###.....
....................####++--+###########.+#+--------++++------##+....
....................+##################-.+#+--------++++++++---##....
.....................+##########+----+#-.##+----++++++++++++++-##....
......................##--------------##.-##-++++------------+##-....
......................+##-------------##..#####++++++++++++++##+.....
.......................+#+------------##..+##++++++++++++++##+.......
........................##++----------+#+............................
......................+###++-----------##+...........................
.....................-###-+-------------##...........................
.....................+#+#+++------------##...........................
.....................+#-+--------------+#-...........................
.....................+#+-++----++++-++###............................
.....................................................................
```

*Hi there, I am HERBOT (pronounced Herbert)! Healthcare's Handy, Easy, and Reusable Box of Tricks!*

## Project Description

NHS HERBOT (Healthcare's Handy, Easy, and Reusable Box of Tricks) is a Python package providing common utilities and functions for healthcare data analysis and processing. This toolkit is designed for NHS England data analysts, researchers, and developers working with healthcare datasets in Reproducible Analytical Pipelines (RAPs).

**Intended Purpose:** To standardise and simplify common data processing tasks across NHS England analytical projects, reducing code duplication and ensuring consistent data handling practices.

**Operating Environment:** Python-based data analysis environments, suitable for use in NHS England's analytical infrastructure and local development environments.

**Intended Users:** Data analysts, data scientists, and developers within NHS England working on healthcare data analysis projects.

## Development Status

**Current Status:** Work in Progress (Alpha)
**Version:** see `nhs_herbot.__version__` (the single source of truth, defined in `nhs_herbot/__init__.py`)
**Maintenance:** Actively maintained
**Last Updated:** August 2025

## Contact Information

**Primary Maintainer:** [Joseph Wilson](https://github.com/josephwilson8-nhs)
**Contact:** [Contact via GitHub Issues](https://github.com/nhsengland/nhs_herbot/issues) for project-related queries

## Data Description

This project processes and produces various types of healthcare data:

**Data Dependencies:**

- CSV files containing healthcare datasets
- SQL Server databases with healthcare information
- Date/time data in various formats including financial year periods

**Data Outputs:**

- Processed pandas DataFrames
- Normalised data with standardised column names
- Joined datasets from multiple sources
- Date/time conversions for financial year reporting

## Prerequisites and Dependencies

**Programming Requirements:**

- Python 3.9 or higher
- pandas (data manipulation)
- loguru (logging)
- numpy (numerical operations)
- tqdm (progress bars)

**Optional Dependencies:**

- SQL Server connectivity drivers (for database operations)
- pytest (for running tests)
- ruff and tox (for development, formatting and code quality)

**System Requirements:**

- Compatible with Windows, macOS, and Linux
- Sufficient memory to handle your datasets in pandas DataFrames

## Installation and Usage

### Installation

Install NHS HERBOT using pip:

```bash
pip install nhs-herbot
```

For SQL Server functionality, install with the sql extras:

```bash
pip install nhs-herbot[sql]
```

Or for development:

```bash
git clone https://github.com/nhsengland/nhs_herbot.git
cd nhs_herbot
pip install -e .[sql,dev]
```

### Basic Usage

This example runs as written, without a database:

<!-- readme-example: runnable -->
```python
import io

import nhs_herbot as herbot

# Load CSV data (any argument accepted by pandas.read_csv can be passed)
data = herbot.load_csv_data(
    "referrals",
    filepath_or_buffer=io.StringIO("Patient ID,Org Code\n1,A01\n2,B02\n"),
)

# Normalise column names: "Patient ID" -> "patient_id", "Org Code" -> "org_code"
data = herbot.normalise_column_names(data)

# Join datasets; columns can have different names on each side
orgs = herbot.normalise_column_names(
    herbot.load_csv_data(
        "organisations",
        filepath_or_buffer=io.StringIO("Code,Name\nA01,Practice A\nB02,Practice B\n"),
    )
)
joined = herbot.join_datasets(data, orgs, left_on="org_code", right_on="code")

# Convert a financial period to a date: month 1 is April, and the year is
# written as CCYY1YY2, so 2024-25 is 202425. Month 4 of 2024-25 is July 2024.
period_start = herbot.convert_fin_dates(fin_month=4, fin_year=202425)
```

SQL Server operations need a reachable server, the ODBC system libraries and the `sql` extras (see below):

```python
import nhs_herbot as herbot

with herbot.SQLServer(server="your_server", uid="your_user", database="your_db") as sql:
    # Read data
    results = sql.query("SELECT * FROM your_table")

    # Write data
    sql.write_dataframe(results, "new_table", if_exists="replace")

    # Non-query statements. Parameters are substituted with Python's str.format,
    # so use {name} placeholders and pass trusted values only (this is not SQL
    # parameter binding).
    rows_affected = sql.execute_non_query(
        "UPDATE your_table SET status = '{status}'", {"status": "processed"}
    )

    # Bulk insert for large datasets
    sql.bulk_insert(results, "bulk_table", batch_size=5000)

    # Check if a table exists
    if sql.table_exists("target_table"):
        print("Table exists!")
```

### System Dependencies for SQL Server

If you use SQL Server features, you'll need ODBC system libraries installed:

**Ubuntu/Debian:**
```bash
sudo apt-get install unixodbc-dev
```

**RHEL/CentOS/Fedora:**
```bash
sudo yum install unixODBC-devel
```

**macOS:**
```bash
brew install unixodbc
```

Then install the package with SQL support:
```bash
uv pip install nhs-herbot[sql]
```

For SQL Server connections, you may also need the [Microsoft ODBC driver](https://learn.microsoft.com/en-us/sql/connect/odbc/linux-mac/installing-the-microsoft-odbc-driver-for-sql-server).

**Note:** The package will automatically detect missing dependencies and provide helpful error messages with installation instructions if you try to use SQL features without the required drivers.

### Core Functionality

- **Data Loading:** CSV file loading with custom error handling
- **Data Processing:** Column name normalisation and data type conversion
- **Database Operations:** SQL Server connectivity, querying, and data writing
  - Read operations: Execute SELECT queries and load results into DataFrames
  - Write operations: Insert DataFrames, execute non-queries, bulk operations
  - Table management: Create tables, check existence, transaction support
- **Data Joining:** Flexible dataset joining with validation
- **Date Utilities:** Financial year date conversions and parsing
- **Error Handling:** Custom exceptions for robust data pipelines

### Running Tests

```bash
pytest tests/
```

## Development

### Multi-Python Version Testing with Tox

This project uses [tox](https://tox.readthedocs.io/) to test across multiple Python versions (3.9-3.12) and maintain code quality.

**Quick Start:**
```bash
# Install development dependencies
pip install -e ".[dev]"

# Format code
tox run -e format

# Run linting
tox run -e lint

# Test with current Python version
tox run -e py312  # or py39, py310, py311

# Run all environments (requires all Python versions)
tox
```

**Available environments:**
- `py39`, `py310`, `py311`, `py312`: Run tests with different Python versions
- `lint`: Code quality checks with ruff (`ruff check` and `ruff format --check`)
- `format`: Auto-format code with ruff
- `docs`: Build documentation with MkDocs

For detailed tox usage, see [docs/tox-usage.md](docs/docs/tox-usage.md).

## System Dependencies for SQL Server Features

If you plan to use the SQL Server functionality (`nhs_herbot.sql.SQLServer`), you'll need system ODBC drivers installed:

**Ubuntu/Debian:**

```bash
sudo apt-get install unixodbc-dev
```

**RHEL/CentOS/Fedora:**

```bash
sudo yum install unixODBC-devel
# or: sudo dnf install unixODBC-devel
```

Then install pyodbc:

```bash
pip install pyodbc
```

For SQL Server connections, you may also need the Microsoft ODBC driver. See [Microsoft's installation guide](https://learn.microsoft.com/en-us/sql/connect/odbc/linux-mac/installing-the-microsoft-odbc-driver-for-sql-server) for your distribution.

### Development Workflow

1. **Format code:** `tox run -e format`
2. **Check quality:** `tox run -e lint`
3. **Run tests:** `tox run -e py312`
4. **Full test suite:** `tox` (if all Python versions available)

## Licence

This project is dual-licensed under:

- **MIT License** - See [LICENSE](LICENSE) file for software components
- **Open Government Licence v3.0** - For documentation and non-software content

## Legal and Regulatory Requirements

This software is developed for use within NHS England and follows:

- NHS England's open source policy and guidelines
- Data protection requirements as per UK GDPR
- NHS Information Governance standards
- Government Digital Service (GDS) coding standards

**Important:** Users must ensure compliance with local data governance policies when using this toolkit with healthcare data. This software does not include any patient data or identifiable information.
