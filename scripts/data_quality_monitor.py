#!/usr/bin/env python3
"""
Data Quality Monitoring Script

This script provides comprehensive data quality monitoring and alerting
for the social media engagement data platform.
"""

import psycopg2
import pandas as pd
import logging
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any
import argparse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DataQualityMonitor:
    """Comprehensive data quality monitoring and alerting"""
    
    def __init__(self, db_config: Dict[str, str]):
        self.db_config = db_config
        self.connection = None
        self.quality_metrics = {}
        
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
    
    def check_data_freshness(self) -> Dict[str, Any]:
        """Check if data is fresh and up-to-date"""
        try:
            logger.info("Checking data freshness...")
            
            cursor = self.connection.cursor()
            
            # Check latest data timestamp
            cursor.execute("""
                SELECT MAX(timestamp) as latest_post 
                FROM raw.social_media_engagement
            """)
            latest_post = cursor.fetchone()[0]
            
            # Check if data is older than 2 days
            two_days_ago = datetime.now() - timedelta(days=2)
            
            freshness_status = {
                'latest_post': latest_post,
                'is_fresh': latest_post >= two_days_ago,
                'days_old': (datetime.now() - latest_post).days if latest_post else None,
                'threshold_days': 2
            }
            
            if not freshness_status['is_fresh']:
                logger.warning(f"Data is stale. Latest post: {latest_post}")
            else:
                logger.info(f"Data is fresh. Latest post: {latest_post}")
            
            cursor.close()
            return freshness_status
            
        except Exception as e:
            logger.error(f"Data freshness check failed: {e}")
            raise
    
    def check_data_completeness(self) -> Dict[str, Any]:
        """Check data completeness and missing values"""
        try:
            logger.info("Checking data completeness...")
            
            # Check for missing critical fields
            critical_fields = ['post_id', 'user_id', 'timestamp', 'platform', 'engagement_rate']
            completeness_results = {}
            
            for field in critical_fields:
                query = f"""
                    SELECT COUNT(*) as null_count 
                    FROM raw.social_media_engagement 
                    WHERE {field} IS NULL
                """
                null_count = pd.read_sql(query, self.connection).iloc[0]['null_count']
                completeness_results[field] = {
                    'null_count': null_count,
                    'is_complete': null_count == 0
                }
                
                if null_count > 0:
                    logger.warning(f"Found {null_count} null values in critical field: {field}")
            
            logger.info("Data completeness check completed")
            return completeness_results
            
        except Exception as e:
            logger.error(f"Data completeness check failed: {e}")
            raise
    
    def check_data_consistency(self) -> Dict[str, Any]:
        """Check data consistency and business rules"""
        try:
            logger.info("Checking data consistency...")
            
            consistency_results = {}
            
            # Check for negative engagement metrics
            query = """
                SELECT COUNT(*) as negative_count 
                FROM raw.social_media_engagement 
                WHERE likes_count < 0 OR shares_count < 0 OR comments_count < 0 OR impressions < 0
            """
            negative_count = pd.read_sql(query, self.connection).iloc[0]['negative_count']
            consistency_results['negative_engagement'] = {
                'count': negative_count,
                'is_valid': negative_count == 0
            }
            
            # Check for invalid sentiment scores
            query = """
                SELECT COUNT(*) as invalid_sentiment_count 
                FROM raw.social_media_engagement 
                WHERE sentiment_score < -1 OR sentiment_score > 1
            """
            invalid_sentiment = pd.read_sql(query, self.connection).iloc[0]['invalid_sentiment_count']
            consistency_results['invalid_sentiment'] = {
                'count': invalid_sentiment,
                'is_valid': invalid_sentiment == 0
            }
            
            # Check for invalid engagement rates
            query = """
                SELECT COUNT(*) as invalid_engagement_count 
                FROM raw.social_media_engagement 
                WHERE engagement_rate < 0 OR engagement_rate > 1
            """
            invalid_engagement = pd.read_sql(query, self.connection).iloc[0]['invalid_engagement_count']
            consistency_results['invalid_engagement_rate'] = {
                'count': invalid_engagement,
                'is_valid': invalid_engagement == 0
            }
            
            logger.info("Data consistency check completed")
            return consistency_results
            
        except Exception as e:
            logger.error(f"Data consistency check failed: {e}")
            raise
    
    def check_data_volume(self) -> Dict[str, Any]:
        """Check data volume and growth patterns"""
        try:
            logger.info("Checking data volume...")
            
            # Check total row count
            query = "SELECT COUNT(*) as total_rows FROM raw.social_media_engagement"
            total_rows = pd.read_sql(query, self.connection).iloc[0]['total_rows']
            
            # Check daily row count for last 7 days
            query = """
                SELECT DATE(timestamp) as post_date, COUNT(*) as daily_count
                FROM raw.social_media_engagement 
                WHERE timestamp >= CURRENT_DATE - INTERVAL '7 days'
                GROUP BY DATE(timestamp)
                ORDER BY post_date DESC
            """
            daily_counts = pd.read_sql(query, self.connection)
            
            volume_results = {
                'total_rows': total_rows,
                'daily_counts': daily_counts.to_dict('records'),
                'avg_daily_count': daily_counts['daily_count'].mean() if len(daily_counts) > 0 else 0,
                'latest_daily_count': daily_counts['daily_count'].iloc[0] if len(daily_counts) > 0 else 0
            }
            
            # Check for significant drops in daily volume
            if len(daily_counts) > 1:
                avg_daily = daily_counts['daily_count'].mean()
                latest_daily = daily_counts.iloc[0]['daily_count']
                
                volume_results['volume_drop_detected'] = latest_daily < avg_daily * 0.5
                volume_results['volume_drop_percentage'] = ((avg_daily - latest_daily) / avg_daily * 100) if avg_daily > 0 else 0
                
                if volume_results['volume_drop_detected']:
                    logger.warning(f"Significant drop in daily volume. Latest: {latest_daily}, Average: {avg_daily}")
            
            logger.info(f"Data volume check completed. Total rows: {total_rows}")
            return volume_results
            
        except Exception as e:
            logger.error(f"Data volume check failed: {e}")
            raise
    
    def check_data_duplicates(self) -> Dict[str, Any]:
        """Check for duplicate data"""
        try:
            logger.info("Checking for duplicate data...")
            
            # Check for duplicate post_ids
            query = """
                SELECT COUNT(*) - COUNT(DISTINCT post_id) as duplicates 
                FROM raw.social_media_engagement
            """
            duplicates = pd.read_sql(query, self.connection).iloc[0]['duplicates']
            
            duplicate_results = {
                'duplicate_count': duplicates,
                'is_clean': duplicates == 0
            }
            
            if duplicates > 0:
                logger.warning(f"Found {duplicates} duplicate posts")
            else:
                logger.info("No duplicate posts found")
            
            return duplicate_results
            
        except Exception as e:
            logger.error(f"Duplicate check failed: {e}")
            raise
    
    def generate_quality_report(self) -> Dict[str, Any]:
        """Generate comprehensive data quality report"""
        try:
            logger.info("Generating comprehensive data quality report...")
            
            # Run all quality checks
            freshness = self.check_data_freshness()
            completeness = self.check_data_completeness()
            consistency = self.check_data_consistency()
            volume = self.check_data_volume()
            duplicates = self.check_data_duplicates()
            
            # Compile comprehensive report
            quality_report = {
                'timestamp': datetime.now().isoformat(),
                'freshness': freshness,
                'completeness': completeness,
                'consistency': consistency,
                'volume': volume,
                'duplicates': duplicates,
                'overall_quality_score': self._calculate_quality_score(
                    freshness, completeness, consistency, volume, duplicates
                )
            }
            
            # Log quality report
            logger.info("=== DATA QUALITY REPORT ===")
            logger.info(f"Overall Quality Score: {quality_report['overall_quality_score']}/100")
            logger.info(f"Data Freshness: {'✓' if freshness['is_fresh'] else '✗'}")
            logger.info(f"Data Completeness: {'✓' if all(field['is_complete'] for field in completeness.values()) else '✗'}")
            logger.info(f"Data Consistency: {'✓' if all(check['is_valid'] for check in consistency.values()) else '✗'}")
            logger.info(f"Data Volume: {volume['total_rows']} total rows")
            logger.info(f"Duplicates: {duplicates['duplicate_count']} duplicates")
            logger.info("=== END REPORT ===")
            
            return quality_report
            
        except Exception as e:
            logger.error(f"Quality report generation failed: {e}")
            raise
    
    def _calculate_quality_score(self, freshness, completeness, consistency, volume, duplicates) -> int:
        """Calculate overall data quality score (0-100)"""
        score = 100
        
        # Deduct points for freshness issues
        if not freshness['is_fresh']:
            score -= 20
        
        # Deduct points for completeness issues
        incomplete_fields = sum(1 for field in completeness.values() if not field['is_complete'])
        score -= incomplete_fields * 10
        
        # Deduct points for consistency issues
        invalid_checks = sum(1 for check in consistency.values() if not check['is_valid'])
        score -= invalid_checks * 15
        
        # Deduct points for duplicates
        if duplicates['duplicate_count'] > 0:
            score -= min(20, duplicates['duplicate_count'])
        
        # Deduct points for volume issues
        if volume.get('volume_drop_detected', False):
            score -= 10
        
        return max(0, score)
    
    def save_quality_report(self, report: Dict[str, Any], filename: str = None):
        """Save quality report to file"""
        if filename is None:
            filename = f"quality_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            logger.info(f"Quality report saved to {filename}")
        except Exception as e:
            logger.error(f"Failed to save quality report: {e}")
    
    def run_monitoring(self, save_report: bool = True):
        """Run complete data quality monitoring"""
        try:
            logger.info("Starting data quality monitoring...")
            
            # Connect to database
            self.connect_to_db()
            
            # Generate quality report
            report = self.generate_quality_report()
            
            # Save report if requested
            if save_report:
                self.save_quality_report(report)
            
            # Return report
            return report
            
        except Exception as e:
            logger.error(f"Data quality monitoring failed: {e}")
            raise
        finally:
            self.close_connection()

def main():
    """Main function to run data quality monitoring"""
    parser = argparse.ArgumentParser(description='Data Quality Monitoring')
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
    parser.add_argument('--save-report', action='store_true',
                       help='Save quality report to file')
    
    args = parser.parse_args()
    
    # Database configuration
    db_config = {
        'host': args.db_host,
        'port': args.db_port,
        'database': args.db_name,
        'user': args.db_user,
        'password': args.db_password
    }
    
    # Run monitoring
    monitor = DataQualityMonitor(db_config)
    report = monitor.run_monitoring(save_report=args.save_report)
    
    # Print summary
    print(f"\nData Quality Score: {report['overall_quality_score']}/100")
    print(f"Data Freshness: {'✓' if report['freshness']['is_fresh'] else '✗'}")
    print(f"Data Completeness: {'✓' if all(field['is_complete'] for field in report['completeness'].values()) else '✗'}")
    print(f"Data Consistency: {'✓' if all(check['is_valid'] for check in report['consistency'].values()) else '✗'}")

if __name__ == "__main__":
    main()
