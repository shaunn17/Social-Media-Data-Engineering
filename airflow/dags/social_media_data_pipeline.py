"""
Social Media Engagement Data Pipeline DAG

This DAG orchestrates the complete data pipeline:
1. Data ingestion from CSV to PostgreSQL
2. dbt transformations and data quality tests
3. Data quality monitoring and alerting
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.operators.dummy import DummyOperator
from airflow.utils.dates import days_ago
from airflow.models import Variable
import logging
import os
import sys

# Add the ingestion directory to Python path
sys.path.append('/opt/airflow/ingestion')

from data_ingestion import DataIngestion

# Default arguments
default_args = {
    'owner': 'data-engineering-team',
    'depends_on_past': False,
    'start_date': days_ago(1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'catchup': False,
}

# DAG definition
dag = DAG(
    'social_media_data_pipeline',
    default_args=default_args,
    description='Social Media Engagement Data Pipeline',
    schedule_interval='@daily',  # Run daily
    max_active_runs=1,
    tags=['social-media', 'engagement', 'data-pipeline'],
)

# Database configuration
DB_CONFIG = {
    'host': 'postgres',
    'port': '5432',
    'database': 'social_media_db',
    'user': 'postgres',
    'password': 'postgres'
}

def run_data_ingestion(**context):
    """Run data ingestion from CSV to PostgreSQL"""
    try:
        logging.info("Starting data ingestion process...")
        
        csv_path = '/opt/airflow/data/Social Media Engagement Dataset.csv'
        
        # Check if CSV file exists
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"CSV file not found: {csv_path}")
        
        # Run ingestion
        ingestion = DataIngestion(DB_CONFIG)
        ingestion.run_ingestion(csv_path)
        
        logging.info("Data ingestion completed successfully!")
        return "Data ingestion completed successfully"
        
    except Exception as e:
        logging.error(f"Data ingestion failed: {e}")
        raise

def run_data_quality_checks(**context):
    """Run additional data quality checks"""
    try:
        logging.info("Running data quality checks...")
        
        # This could include additional custom quality checks
        # For now, we'll just log some basic metrics
        
        import psycopg2
        
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Check row count
        cursor.execute("SELECT COUNT(*) FROM raw.social_media_engagement")
        row_count = cursor.fetchone()[0]
        logging.info(f"Total rows in raw table: {row_count}")
        
        # Check for duplicates
        cursor.execute("""
            SELECT COUNT(*) - COUNT(DISTINCT post_id) as duplicates 
            FROM raw.social_media_engagement
        """)
        duplicates = cursor.fetchone()[0]
        logging.info(f"Duplicate posts: {duplicates}")
        
        # Check data freshness
        cursor.execute("""
            SELECT MAX(timestamp) as latest_post 
            FROM raw.social_media_engagement
        """)
        latest_post = cursor.fetchone()[0]
        logging.info(f"Latest post timestamp: {latest_post}")
        
        cursor.close()
        conn.close()
        
        logging.info("Data quality checks completed successfully!")
        return "Data quality checks completed successfully"
        
    except Exception as e:
        logging.error(f"Data quality checks failed: {e}")
        raise

def send_slack_notification(message, is_success=True):
    """Send notification to Slack (placeholder for now)"""
    if is_success:
        logging.info(f"SUCCESS: {message}")
    else:
        logging.error(f"FAILURE: {message}")
    # In a real implementation, you would send to Slack here

# Task definitions
start_task = DummyOperator(
    task_id='start_pipeline',
    dag=dag,
)

data_ingestion_task = PythonOperator(
    task_id='data_ingestion',
    python_callable=run_data_ingestion,
    dag=dag,
    on_failure_callback=lambda context: send_slack_notification(
        f"Data ingestion failed: {context.get('exception')}", False
    ),
    on_success_callback=lambda context: send_slack_notification(
        "Data ingestion completed successfully", True
    ),
)

data_quality_task = PythonOperator(
    task_id='data_quality_checks',
    python_callable=run_data_quality_checks,
    dag=dag,
    on_failure_callback=lambda context: send_slack_notification(
        f"Data quality checks failed: {context.get('exception')}", False
    ),
)

dbt_deps_task = BashOperator(
    task_id='dbt_deps',
    bash_command='cd /opt/airflow/dbt && dbt deps',
    dag=dag,
)

dbt_run_task = BashOperator(
    task_id='dbt_run',
    bash_command='cd /opt/airflow/dbt && dbt run --profiles-dir .',
    dag=dag,
    on_failure_callback=lambda context: send_slack_notification(
        f"dbt run failed: {context.get('exception')}", False
    ),
)

dbt_test_task = BashOperator(
    task_id='dbt_test',
    bash_command='cd /opt/airflow/dbt && dbt test --profiles-dir .',
    dag=dag,
    on_failure_callback=lambda context: send_slack_notification(
        f"dbt tests failed: {context.get('exception')}", False
    ),
)

dbt_docs_task = BashOperator(
    task_id='dbt_docs',
    bash_command='cd /opt/airflow/dbt && dbt docs generate --profiles-dir .',
    dag=dag,
)

end_task = DummyOperator(
    task_id='end_pipeline',
    dag=dag,
    on_success_callback=lambda context: send_slack_notification(
        "Social media data pipeline completed successfully", True
    ),
)

# Task dependencies
start_task >> data_ingestion_task >> data_quality_task
data_quality_task >> dbt_deps_task
dbt_deps_task >> dbt_run_task
dbt_run_task >> dbt_test_task
dbt_test_task >> dbt_docs_task
dbt_docs_task >> end_task
