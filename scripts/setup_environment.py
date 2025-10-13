#!/usr/bin/env python3
"""
Environment Setup Script

This script helps set up the development environment and validates
the data platform setup.
"""

import os
import sys
import subprocess
import psycopg2
import pandas as pd
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class EnvironmentSetup:
    """Environment setup and validation"""
    
    def __init__(self):
        self.db_config = {
            'host': 'localhost',
            'port': '5432',
            'database': 'social_media_db',
            'user': 'postgres',
            'password': 'postgres'
        }
    
    def check_docker_installation(self):
        """Check if Docker is installed and running"""
        try:
            result = subprocess.run(['docker', '--version'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                logger.info(f"Docker is installed: {result.stdout.strip()}")
                return True
            else:
                logger.error("Docker is not installed or not running")
                return False
        except FileNotFoundError:
            logger.error("Docker is not installed")
            return False
    
    def check_docker_compose_installation(self):
        """Check if Docker Compose is installed"""
        try:
            result = subprocess.run(['docker-compose', '--version'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                logger.info(f"Docker Compose is installed: {result.stdout.strip()}")
                return True
            else:
                logger.error("Docker Compose is not installed")
                return False
        except FileNotFoundError:
            logger.error("Docker Compose is not installed")
            return False
    
    def check_csv_file(self):
        """Check if the CSV data file exists"""
        csv_path = './data/Social Media Engagement Dataset.csv'
        if os.path.exists(csv_path):
            logger.info(f"CSV data file found: {csv_path}")
            
            # Check file size
            file_size = os.path.getsize(csv_path)
            logger.info(f"CSV file size: {file_size / (1024*1024):.2f} MB")
            
            # Check row count
            try:
                df = pd.read_csv(csv_path)
                logger.info(f"CSV contains {len(df)} rows and {len(df.columns)} columns")
                return True
            except Exception as e:
                logger.error(f"Error reading CSV file: {e}")
                return False
        else:
            logger.error(f"CSV data file not found: {csv_path}")
            return False
    
    def check_database_connection(self):
        """Check database connection"""
        try:
            conn = psycopg2.connect(**self.db_config)
            cursor = conn.cursor()
            
            # Check if databases exist
            cursor.execute("SELECT datname FROM pg_database WHERE datistemplate = false;")
            databases = [row[0] for row in cursor.fetchall()]
            
            required_databases = ['social_media_db', 'airflow_db', 'superset_db']
            missing_databases = [db for db in required_databases if db not in databases]
            
            if missing_databases:
                logger.error(f"Missing databases: {missing_databases}")
                return False
            
            logger.info("All required databases exist")
            
            # Check if raw table exists
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'raw' AND table_name = 'social_media_engagement'
            """)
            
            if cursor.fetchone():
                logger.info("Raw data table exists")
                
                # Check row count
                cursor.execute("SELECT COUNT(*) FROM raw.social_media_engagement")
                row_count = cursor.fetchone()[0]
                logger.info(f"Raw table contains {row_count} rows")
            else:
                logger.warning("Raw data table does not exist")
            
            cursor.close()
            conn.close()
            
            return True
            
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            return False
    
    def check_airflow_status(self):
        """Check Airflow services status"""
        try:
            # Check if Airflow containers are running
            result = subprocess.run(['docker-compose', 'ps'], 
                                  capture_output=True, text=True)
            
            if 'airflow-webserver' in result.stdout and 'Up' in result.stdout:
                logger.info("Airflow webserver is running")
                return True
            else:
                logger.error("Airflow webserver is not running")
                return False
                
        except Exception as e:
            logger.error(f"Error checking Airflow status: {e}")
            return False
    
    def check_superset_status(self):
        """Check Superset status"""
        try:
            # Check if Superset container is running
            result = subprocess.run(['docker-compose', 'ps'], 
                                  capture_output=True, text=True)
            
            if 'superset' in result.stdout and 'Up' in result.stdout:
                logger.info("Superset is running")
                return True
            else:
                logger.error("Superset is not running")
                return False
                
        except Exception as e:
            logger.error(f"Error checking Superset status: {e}")
            return False
    
    def run_environment_check(self):
        """Run complete environment check"""
        logger.info("Starting environment setup check...")
        
        checks = [
            ("Docker Installation", self.check_docker_installation),
            ("Docker Compose Installation", self.check_docker_compose_installation),
            ("CSV Data File", self.check_csv_file),
            ("Database Connection", self.check_database_connection),
            ("Airflow Status", self.check_airflow_status),
            ("Superset Status", self.check_superset_status),
        ]
        
        results = {}
        for check_name, check_func in checks:
            logger.info(f"Running check: {check_name}")
            try:
                results[check_name] = check_func()
            except Exception as e:
                logger.error(f"Check {check_name} failed with error: {e}")
                results[check_name] = False
        
        # Summary
        logger.info("\n=== ENVIRONMENT CHECK SUMMARY ===")
        passed_checks = sum(1 for result in results.values() if result)
        total_checks = len(results)
        
        for check_name, result in results.items():
            status = "✓ PASS" if result else "✗ FAIL"
            logger.info(f"{check_name}: {status}")
        
        logger.info(f"\nOverall: {passed_checks}/{total_checks} checks passed")
        
        if passed_checks == total_checks:
            logger.info("🎉 All checks passed! Environment is ready.")
        else:
            logger.warning("⚠️  Some checks failed. Please review the issues above.")
        
        return results
    
    def generate_setup_report(self, results):
        """Generate setup report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'environment_check_results': results,
            'setup_instructions': {
                'docker_install': 'Install Docker Desktop from https://www.docker.com/products/docker-desktop',
                'docker_compose_install': 'Docker Compose is included with Docker Desktop',
                'csv_data': 'Ensure Social Media Engagement Dataset.csv is in ./data/ directory',
                'services_start': 'Run: docker-compose up -d',
                'airflow_access': 'Access Airflow at http://localhost:8080 (admin/airflow)',
                'superset_access': 'Access Superset at http://localhost:8088 (admin/admin)',
                'database_access': 'Connect to PostgreSQL at localhost:5432 (postgres/postgres)'
            }
        }
        
        # Save report
        with open('setup_report.json', 'w') as f:
            import json
            json.dump(report, f, indent=2)
        
        logger.info("Setup report saved to setup_report.json")

def main():
    """Main function"""
    setup = EnvironmentSetup()
    results = setup.run_environment_check()
    setup.generate_setup_report(results)
    
    # Print quick start instructions
    print("\n" + "="*60)
    print("QUICK START INSTRUCTIONS")
    print("="*60)
    print("1. Start services: docker-compose up -d")
    print("2. Wait for services to initialize (5-10 minutes)")
    print("3. Access Airflow: http://localhost:8080 (admin/airflow)")
    print("4. Access Superset: http://localhost:8088 (admin/admin)")
    print("5. Connect to PostgreSQL: localhost:5432 (postgres/postgres)")
    print("="*60)

if __name__ == "__main__":
    main()
