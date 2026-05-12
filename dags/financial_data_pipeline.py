from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.utils.dates import days_ago
import os
import sys

# Add scripts directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from extract_equity_data import EquityDataExtractor

# Default arguments for the DAG
default_args = {
    'owner': 'financial_pipeline',
    'depends_on_past': False,
    'start_date': days_ago(1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# Define the DAG
dag = DAG(
    'financial_data_pipeline',
    default_args=default_args,
    description='ELT pipeline for financial market data',
    schedule_interval='@daily',  # Run daily
    catchup=False,
    tags=['financial', 'elt', 'snowflake', 'dbt'],
)

def extract_equity_data_task(symbol: str, **kwargs):
    """Task to extract data for a specific symbol."""
    extractor = EquityDataExtractor()
    success = extractor.extract_and_load(symbol, outputsize='compact')
    if not success:
        raise Exception(f"Failed to extract and load data for {symbol}")
    return f"Successfully processed {symbol}"

# List of symbols to process (can be moved to config)
symbols = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA']

# Create extraction tasks for each symbol
extract_tasks = []
for symbol in symbols:
    task = PythonOperator(
        task_id=f'extract_{symbol.lower()}',
        python_callable=extract_equity_data_task,
        op_kwargs={'symbol': symbol},
        dag=dag,
    )
    extract_tasks.append(task)

# Task to run dbt transformations
run_dbt = BashOperator(
    task_id='run_dbt_transformations',
    bash_command='cd /opt/airflow/dbt_project && dbt run',
    dag=dag,
)

# Task to run dbt tests
run_dbt_tests = BashOperator(
    task_id='run_dbt_tests',
    bash_command='cd /opt/airflow/dbt_project && dbt test',
    dag=dag,
)

# Task to generate dbt documentation
generate_docs = BashOperator(
    task_id='generate_dbt_docs',
    bash_command='cd /opt/airflow/dbt_project && dbt docs generate',
    dag=dag,
)

# Set up task dependencies
# All extraction tasks run in parallel, then dbt transformations
for task in extract_tasks:
    task >> run_dbt

run_dbt >> run_dbt_tests >> generate_docs