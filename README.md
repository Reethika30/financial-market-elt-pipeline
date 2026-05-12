# Financial Market Data ELT Pipeline

A complete ELT pipeline for extracting, loading, and transforming financial market data using Python, Snowflake, dbt, and Airflow.

## Architecture

- **Extract**: Python scripts fetch daily historical equity data from Alpha Vantage API
- **Load**: Raw JSON data is loaded into Snowflake staging tables
- **Transform**: dbt models transform data into dimensional schema for portfolio analytics
- **Orchestrate**: Airflow DAGs manage the entire pipeline execution

## Prerequisites

- Python 3.8+
- Snowflake account with warehouse, database, and schema
- Alpha Vantage API key (free tier available)
- Docker (for local Airflow) or Airflow installation
- dbt CLI

## Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd financial-market-elt-pipeline
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   Create a `.env` file in the project root:
   ```
   ALPHA_VANTAGE_API_KEY=your_api_key_here
   SNOWFLAKE_ACCOUNT=your_account.snowflakecomputing.com
   SNOWFLAKE_USER=your_username
   SNOWFLAKE_PASSWORD=your_password
   SNOWFLAKE_DATABASE=FINANCIAL_DATA
   SNOWFLAKE_SCHEMA=PUBLIC
   SNOWFLAKE_WAREHOUSE=COMPUTE_WH
   ```

5. **Set up Snowflake**

   Create the required database and schema in Snowflake:
   ```sql
   CREATE DATABASE FINANCIAL_DATA;
   CREATE SCHEMA FINANCIAL_DATA.PUBLIC;
   CREATE WAREHOUSE COMPUTE_WH WITH WAREHOUSE_SIZE = 'XSMALL';
   ```

6. **Configure dbt**

   Update `dbt_project/profiles.yml` with your Snowflake credentials.

7. **Set up Airflow**

   For local development with Docker:
   ```bash
   # Ensure Docker is running
   docker run -d --name airflow -p 8080:8080 -v $(pwd)/dags:/opt/airflow/dags apache/airflow:2.8.0-python3.8
   ```

   Or install Airflow locally and copy DAGs to your dags folder.

## Usage

1. **Run data extraction manually** (for testing):
   ```bash
   python scripts/extract_equity_data.py --symbol AAPL --days 30
   ```

2. **Run dbt transformations**:
   ```bash
   cd dbt_project
   dbt run
   ```

3. **Trigger Airflow DAG**:
   - Access Airflow UI at http://localhost:8080
   - Enable and trigger the `financial_data_pipeline` DAG

## Project Structure

```
financial-market-elt-pipeline/
├── dags/
│   └── financial_data_pipeline.py    # Airflow DAG
├── scripts/
│   ├── extract_equity_data.py        # Data extraction script
│   └── snowflake_utils.py            # Snowflake connection utilities
├── dbt_project/
│   ├── dbt_project.yml               # dbt configuration
│   ├── profiles.yml                  # dbt profiles
│   ├── models/
│   │   ├── staging/                  # Raw data models
│   │   ├── intermediate/             # Intermediate transformations
│   │   └── marts/                    # Final dimensional models
│   ├── seeds/                        # Seed data
│   ├── tests/                        # dbt tests
│   └── macros/                       # dbt macros
├── config/
│   └── logging_config.yaml           # Logging configuration
├── logs/                             # Application logs
├── requirements.txt                  # Python dependencies
├── README.md                         # This file
└── .gitignore                        # Git ignore rules
```

## Pipeline Flow

1. **Extract Phase**: Fetch historical equity data for configured symbols
2. **Load Phase**: Store raw JSON data in Snowflake staging tables
3. **Transform Phase**: 
   - Parse JSON into structured tables
   - Create dimension tables (symbols, dates)
   - Build fact tables for price history
   - Calculate portfolio analytics metrics
4. **Quality Checks**: Validate data integrity and completeness

## Monitoring

- Check Airflow UI for DAG execution status
- Review logs in `logs/` directory
- Monitor dbt test results
- Query Snowflake for data validation

## Contributing

1. Follow Python best practices (PEP 8)
2. Add tests for new functionality
3. Update documentation for changes
4. Use meaningful commit messages

## License

MIT License