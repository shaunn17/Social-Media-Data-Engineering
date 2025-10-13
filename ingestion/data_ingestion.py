#!/usr/bin/env python3
"""
Social Media Engagement Data Ingestion Script

This script loads the CSV data into PostgreSQL database with data quality checks.
"""

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import logging
import sys
import os
from datetime import datetime
import argparse
from typing import Dict, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ingestion.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class DataIngestion:
    """Handles data ingestion from CSV to PostgreSQL"""
    
    def __init__(self, db_config: Dict[str, str]):
        self.db_config = db_config
        self.connection = None
        
    def connect_to_db(self):
        """Establish connection to PostgreSQL database"""
        try:
            self.connection = psycopg2.connect(**self.db_config)
            logger.info("Successfully connected to PostgreSQL database")
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    def close_connection(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
    
    def load_csv_data(self, csv_path: str) -> pd.DataFrame:
        """Load CSV data into pandas DataFrame"""
        try:
            logger.info(f"Loading CSV data from {csv_path}")
            df = pd.read_csv(csv_path)
            logger.info(f"Successfully loaded {len(df)} rows from CSV")
            return df
        except Exception as e:
            logger.error(f"Failed to load CSV data: {e}")
            raise
    
    def perform_data_quality_checks(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Perform data quality checks on the DataFrame"""
        logger.info("Performing data quality checks...")
        
        checks = {
            'total_rows': len(df),
            'duplicate_rows': df.duplicated().sum(),
            'null_counts': df.isnull().sum().to_dict(),
            'data_types': df.dtypes.to_dict(),
            'unique_users': df['user_id'].nunique(),
            'unique_posts': df['post_id'].nunique(),
            'platforms': df['platform'].value_counts().to_dict(),
            'date_range': {
                'min_date': df['timestamp'].min(),
                'max_date': df['timestamp'].max()
            }
        }
        
        # Log quality check results
        logger.info(f"Data Quality Check Results:")
        logger.info(f"  Total rows: {checks['total_rows']}")
        logger.info(f"  Duplicate rows: {checks['duplicate_rows']}")
        logger.info(f"  Unique users: {checks['unique_users']}")
        logger.info(f"  Unique posts: {checks['unique_posts']}")
        logger.info(f"  Platforms: {checks['platforms']}")
        logger.info(f"  Date range: {checks['date_range']['min_date']} to {checks['date_range']['max_date']}")
        
        return checks
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and prepare data for database insertion"""
        logger.info("Cleaning data...")
        
        # Remove duplicates
        initial_rows = len(df)
        df = df.drop_duplicates()
        logger.info(f"Removed {initial_rows - len(df)} duplicate rows")
        
        # Handle missing values
        df['hashtags'] = df['hashtags'].fillna('')
        df['mentions'] = df['mentions'].fillna('')
        df['keywords'] = df['keywords'].fillna('')
        
        # Convert timestamp to datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Ensure numeric columns are properly typed
        numeric_columns = [
            'sentiment_score', 'toxicity_score', 'likes_count', 'shares_count',
            'comments_count', 'impressions', 'engagement_rate', 'user_past_sentiment_avg',
            'user_engagement_growth', 'buzz_change_rate'
        ]
        
        for col in numeric_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        logger.info("Data cleaning completed")
        return df
    
    def insert_data_to_db(self, df: pd.DataFrame, table_name: str = 'raw.social_media_engagement'):
        """Insert DataFrame data into PostgreSQL table"""
        try:
            logger.info(f"Inserting data into {table_name}")
            
            # Prepare data for insertion
            columns = list(df.columns)
            values = [tuple(row) for row in df.values]
            
            # Create insert query
            insert_query = f"""
                INSERT INTO {table_name} ({', '.join(columns)})
                VALUES %s
                ON CONFLICT (post_id) DO UPDATE SET
                    timestamp = EXCLUDED.timestamp,
                    likes_count = EXCLUDED.likes_count,
                    shares_count = EXCLUDED.shares_count,
                    comments_count = EXCLUDED.comments_count,
                    impressions = EXCLUDED.impressions,
                    engagement_rate = EXCLUDED.engagement_rate,
                    updated_at = CURRENT_TIMESTAMP
            """
            
            # Execute batch insert
            cursor = self.connection.cursor()
            execute_values(
                cursor, 
                insert_query, 
                values, 
                template=None, 
                page_size=1000
            )
            
            self.connection.commit()
            cursor.close()
            
            logger.info(f"Successfully inserted {len(df)} rows into {table_name}")
            
        except Exception as e:
            logger.error(f"Failed to insert data: {e}")
            self.connection.rollback()
            raise
    
    def log_audit_info(self, checks: Dict[str, Any], status: str = 'SUCCESS'):
        """Log audit information to data_quality_audit table"""
        try:
            cursor = self.connection.cursor()
            
            audit_query = """
                INSERT INTO raw.data_quality_audit 
                (table_name, check_type, row_count, duplicate_count, null_count, check_status)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            
            cursor.execute(audit_query, (
                'raw.social_media_engagement',
                'ingestion_check',
                checks['total_rows'],
                checks['duplicate_rows'],
                sum(checks['null_counts'].values()),
                status
            ))
            
            self.connection.commit()
            cursor.close()
            logger.info("Audit information logged successfully")
            
        except Exception as e:
            logger.error(f"Failed to log audit information: {e}")
    
    def run_ingestion(self, csv_path: str):
        """Main method to run the complete ingestion process"""
        try:
            logger.info("Starting data ingestion process...")
            
            # Connect to database
            self.connect_to_db()
            
            # Load CSV data
            df = self.load_csv_data(csv_path)
            
            # Perform data quality checks
            checks = self.perform_data_quality_checks(df)
            
            # Clean data
            df_clean = self.clean_data(df)
            
            # Insert data to database
            self.insert_data_to_db(df_clean)
            
            # Log audit information
            self.log_audit_info(checks, 'SUCCESS')
            
            logger.info("Data ingestion completed successfully!")
            
        except Exception as e:
            logger.error(f"Data ingestion failed: {e}")
            if self.connection:
                self.log_audit_info({'total_rows': 0, 'duplicate_rows': 0, 'null_counts': {}}, 'FAILED')
            raise
        finally:
            self.close_connection()

def main():
    """Main function to run the ingestion script"""
    parser = argparse.ArgumentParser(description='Social Media Data Ingestion')
    parser.add_argument('--csv-path', default='./data/Social Media Engagement Dataset.csv',
                       help='Path to the CSV file')
    parser.add_argument('--db-host', default='localhost',
                       help='Database host')
    parser.add_argument('--db-port', default='5432',
                       help='Database port')
    parser.add_argument('--db-name', default='social_media_db',
                       help='Database name')
    parser.add_argument('--db-user', default='postgres',
                       help='Database user')
    parser.add_argument('--db-password', default='postgres',
                       help='Database password')
    
    args = parser.parse_args()
    
    # Database configuration
    db_config = {
        'host': args.db_host,
        'port': args.db_port,
        'database': args.db_name,
        'user': args.db_user,
        'password': args.db_password
    }
    
    # Check if CSV file exists
    if not os.path.exists(args.csv_path):
        logger.error(f"CSV file not found: {args.csv_path}")
        sys.exit(1)
    
    # Run ingestion
    ingestion = DataIngestion(db_config)
    ingestion.run_ingestion(args.csv_path)

if __name__ == "__main__":
    main()
