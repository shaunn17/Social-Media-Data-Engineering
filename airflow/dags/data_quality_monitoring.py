"""
Data Quality Monitoring DAG

This DAG runs data quality monitoring tasks to ensure data integrity
and alert on data quality issues.
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.operators.dummy import DummyOperator
from airflow.utils.dates import days_ago
import logging
import psycopg2
import pandas as pd

# Default arguments
default_args = {
    'owner': 'data-engineering-team',
    'depends_on_past': False,
    'start_date': days_ago(1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
    'catchup': False,
}

# DAG definition
dag = DAG(
    'data_quality_monitoring',
    default_args=default_args,
    description='Data Quality Monitoring and Alerting',
    schedule_interval='0 6 * * *',  # Run daily at 6 AM
    max_active_runs=1,
    tags=['data-quality', 'monitoring', 'alerting'],
)

# Database configuration
DB_CONFIG = {
    'host': 'postgres',
    'port': '5432',
    'database': 'social_media_db',
    'user': 'postgres',
    'password': 'postgres'
}

def check_data_freshness(**context):
    """Check if data is fresh and up-to-date"""
    try:
        logging.info("Checking data freshness...")
        
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Check latest data timestamp
        cursor.execute("""
            SELECT MAX(timestamp) as latest_post 
            FROM raw.social_media_engagement
        """)
        latest_post = cursor.fetchone()[0]
        
        # Check if data is older than 2 days
        from datetime import datetime, timedelta
        two_days_ago = datetime.now() - timedelta(days=2)
        
        if latest_post < two_days_ago:
            raise Exception(f"Data is stale. Latest post: {latest_post}")
        
        logging.info(f"Data is fresh. Latest post: {latest_post}")
        
        cursor.close()
        conn.close()
        
        return f"Data freshness check passed. Latest post: {latest_post}"
        
    except Exception as e:
        logging.error(f"Data freshness check failed: {e}")
        raise

def check_data_completeness(**context):
    """Check data completeness and missing values"""
    try:
        logging.info("Checking data completeness...")
        
        conn = psycopg2.connect(**DB_CONFIG)
        
        # Check for missing critical fields
        critical_fields = ['post_id', 'user_id', 'timestamp', 'platform', 'engagement_rate']
        
        for field in critical_fields:
            query = f"""
                SELECT COUNT(*) as null_count 
                FROM raw.social_media_engagement 
                WHERE {field} IS NULL
            """
            null_count = pd.read_sql(query, conn).iloc[0]['null_count']
            
            if null_count > 0:
                raise Exception(f"Found {null_count} null values in critical field: {field}")
        
        logging.info("Data completeness check passed")
        
        conn.close()
        
        return "Data completeness check passed"
        
    except Exception as e:
        logging.error(f"Data completeness check failed: {e}")
        raise

def check_data_consistency(**context):
    """Check data consistency and business rules"""
    try:
        logging.info("Checking data consistency...")
        
        conn = psycopg2.connect(**DB_CONFIG)
        
        # Check for negative engagement metrics
        query = """
            SELECT COUNT(*) as negative_count 
            FROM raw.social_media_engagement 
            WHERE likes_count < 0 OR shares_count < 0 OR comments_count < 0 OR impressions < 0
        """
        negative_count = pd.read_sql(query, conn).iloc[0]['negative_count']
        
        if negative_count > 0:
            raise Exception(f"Found {negative_count} records with negative engagement metrics")
        
        # Check for invalid sentiment scores
        query = """
            SELECT COUNT(*) as invalid_sentiment_count 
            FROM raw.social_media_engagement 
            WHERE sentiment_score < -1 OR sentiment_score > 1
        """
        invalid_sentiment = pd.read_sql(query, conn).iloc[0]['invalid_sentiment_count']
        
        if invalid_sentiment > 0:
            raise Exception(f"Found {invalid_sentiment} records with invalid sentiment scores")
        
        # Check for invalid engagement rates
        query = """
            SELECT COUNT(*) as invalid_engagement_count 
            FROM raw.social_media_engagement 
            WHERE engagement_rate < 0 OR engagement_rate > 1
        """
        invalid_engagement = pd.read_sql(query, conn).iloc[0]['invalid_engagement_count']
        
        if invalid_engagement > 0:
            raise Exception(f"Found {invalid_engagement} records with invalid engagement rates")
        
        logging.info("Data consistency check passed")
        
        conn.close()
        
        return "Data consistency check passed"
        
    except Exception as e:
        logging.error(f"Data consistency check failed: {e}")
        raise

def check_data_volume(**context):
    """Check data volume and growth patterns"""
    try:
        logging.info("Checking data volume...")
        
        conn = psycopg2.connect(**DB_CONFIG)
        
        # Check total row count
        query = "SELECT COUNT(*) as total_rows FROM raw.social_media_engagement"
        total_rows = pd.read_sql(query, conn).iloc[0]['total_rows']
        
        # Check daily row count for last 7 days
        query = """
            SELECT DATE(timestamp) as post_date, COUNT(*) as daily_count
            FROM raw.social_media_engagement 
            WHERE timestamp >= CURRENT_DATE - INTERVAL '7 days'
            GROUP BY DATE(timestamp)
            ORDER BY post_date DESC
        """
        daily_counts = pd.read_sql(query, conn)
        
        # Check for significant drops in daily volume
        if len(daily_counts) > 1:
            avg_daily = daily_counts['daily_count'].mean()
            latest_daily = daily_counts.iloc[0]['daily_count']
            
            if latest_daily < avg_daily * 0.5:  # 50% drop
                raise Exception(f"Significant drop in daily volume. Latest: {latest_daily}, Average: {avg_daily}")
        
        logging.info(f"Data volume check passed. Total rows: {total_rows}")
        
        conn.close()
        
        return f"Data volume check passed. Total rows: {total_rows}"
        
    except Exception as e:
        logging.error(f"Data volume check failed: {e}")
        raise

def generate_quality_report(**context):
    """Generate comprehensive data quality report"""
    try:
        logging.info("Generating data quality report...")
        
        conn = psycopg2.connect(**DB_CONFIG)
        
        # Generate quality metrics
        quality_metrics = {}
        
        # Row count
        query = "SELECT COUNT(*) as total_rows FROM raw.social_media_engagement"
        quality_metrics['total_rows'] = pd.read_sql(query, conn).iloc[0]['total_rows']
        
        # Duplicate count
        query = """
            SELECT COUNT(*) - COUNT(DISTINCT post_id) as duplicates 
            FROM raw.social_media_engagement
        """
        quality_metrics['duplicates'] = pd.read_sql(query, conn).iloc[0]['duplicates']
        
        # Null counts for key fields
        key_fields = ['post_id', 'user_id', 'timestamp', 'platform', 'engagement_rate']
        for field in key_fields:
            query = f"SELECT COUNT(*) as null_count FROM raw.social_media_engagement WHERE {field} IS NULL"
            quality_metrics[f'{field}_nulls'] = pd.read_sql(query, conn).iloc[0]['null_count']
        
        # Data freshness
        query = "SELECT MAX(timestamp) as latest_post FROM raw.social_media_engagement"
        quality_metrics['latest_post'] = pd.read_sql(query, conn).iloc[0]['latest_post']
        
        # Log quality report
        logging.info("=== DATA QUALITY REPORT ===")
        for metric, value in quality_metrics.items():
            logging.info(f"{metric}: {value}")
        logging.info("=== END REPORT ===")
        
        conn.close()
        
        return f"Quality report generated successfully. Total rows: {quality_metrics['total_rows']}"
        
    except Exception as e:
        logging.error(f"Quality report generation failed: {e}")
        raise

# Task definitions
start_task = DummyOperator(
    task_id='start_quality_monitoring',
    dag=dag,
)

freshness_check = PythonOperator(
    task_id='check_data_freshness',
    python_callable=check_data_freshness,
    dag=dag,
)

completeness_check = PythonOperator(
    task_id='check_data_completeness',
    python_callable=check_data_completeness,
    dag=dag,
)

consistency_check = PythonOperator(
    task_id='check_data_consistency',
    python_callable=check_data_consistency,
    dag=dag,
)

volume_check = PythonOperator(
    task_id='check_data_volume',
    python_callable=check_data_volume,
    dag=dag,
)

quality_report = PythonOperator(
    task_id='generate_quality_report',
    python_callable=generate_quality_report,
    dag=dag,
)

end_task = DummyOperator(
    task_id='end_quality_monitoring',
    dag=dag,
)

# Task dependencies
start_task >> [freshness_check, completeness_check, consistency_check, volume_check]
[freshness_check, completeness_check, consistency_check, volume_check] >> quality_report
quality_report >> end_task
