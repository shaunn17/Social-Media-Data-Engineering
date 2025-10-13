# Social Media Engagement Data Platform

A comprehensive end-to-end data engineering project that simulates the work of a Data Foundations team at a company like Sprout Social. This platform processes social media engagement data using free and open-source tools.

## 🏗️ Architecture Overview

This project implements a modern data engineering stack with the following components:

- **Data Ingestion**: Python scripts to load CSV data into PostgreSQL
- **Data Transformation**: dbt-core for data modeling and transformations
- **Orchestration**: Apache Airflow for pipeline orchestration
- **Data Quality**: Comprehensive testing and monitoring
- **Visualization**: Apache Superset for dashboards and analytics
- **Infrastructure**: Docker Compose for local development

## 📊 Data Flow Diagram

```
CSV Data → Python Ingestion → PostgreSQL (Raw) → dbt Transformations → PostgreSQL (Analytics) → Superset Dashboards
                ↓
        Airflow Orchestration
                ↓
        Data Quality Monitoring
```

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Git
- At least 8GB RAM and 20GB disk space

### Setup Instructions

1. **Clone and Navigate**
   ```bash
   git clone <repository-url>
   cd social-media-engagement-data-platform
   ```

2. **Start Services**
   ```bash
   docker-compose up -d
   ```

3. **Wait for Services to Initialize**
   ```bash
   # Check service status
   docker-compose ps
   
   # Wait for all services to be healthy (this may take 5-10 minutes)
   ```

4. **Access Services**
   - **Airflow Web UI**: http://localhost:8080 (admin/airflow)
   - **Superset**: http://localhost:8088 (admin/admin)
   - **PostgreSQL**: localhost:5432 (postgres/postgres)

## 📁 Project Structure

```
social-media-engagement-data-platform/
├── data/
│   └── Social Media Engagement Dataset.csv
├── ingestion/
│   ├── data_ingestion.py
│   └── requirements.txt
├── dbt/
│   ├── models/
│   │   ├── staging/
│   │   │   ├── stg_social_media_engagement.sql
│   │   │   ├── stg_users.sql
│   │   │   └── stg_hashtags.sql
│   │   └── marts/
│   │       ├── fact_posts.sql
│   │       ├── dim_users.sql
│   │       ├── dim_hashtags.sql
│   │       └── analytics/
│   │           └── daily_engagement_metrics.sql
│   ├── tests/
│   │   └── schema.yml
│   ├── dbt_project.yml
│   ├── profiles.yml
│   └── packages.yml
├── airflow/
│   ├── dags/
│   │   ├── social_media_data_pipeline.py
│   │   └── data_quality_monitoring.py
│   ├── logs/
│   ├── plugins/
│   └── config/
├── superset/
│   ├── superset_config.py
│   └── dashboards/
│       └── engagement_dashboard.json
├── scripts/
│   └── init_db.sql
├── docker-compose.yml
└── README.md
```

## 🔧 Data Models

### Raw Layer (`raw.social_media_engagement`)
- Source CSV data loaded directly into PostgreSQL
- 28 columns including engagement metrics, sentiment analysis, and user data
- ~12,000 rows of social media posts

### Staging Layer
- **`stg_social_media_engagement`**: Cleaned and standardized engagement data
- **`stg_users`**: User dimension with aggregated metrics
- **`stg_hashtags`**: Hashtag analysis and performance metrics

### Analytics Layer (Marts)
- **`fact_posts`**: Main fact table with all engagement metrics
- **`dim_users`**: Comprehensive user dimension
- **`dim_hashtags`**: Hashtag dimension with performance metrics
- **`daily_engagement_metrics`**: Daily aggregated metrics for BI

## 🔄 Pipeline Orchestration

### Main Pipeline (`social_media_data_pipeline`)
1. **Data Ingestion**: Load CSV data into PostgreSQL
2. **Data Quality Checks**: Validate data integrity
3. **dbt Dependencies**: Install dbt packages
4. **dbt Run**: Execute transformations
5. **dbt Test**: Run data quality tests
6. **dbt Docs**: Generate documentation

### Quality Monitoring (`data_quality_monitoring`)
1. **Data Freshness**: Check if data is up-to-date
2. **Data Completeness**: Validate required fields
3. **Data Consistency**: Check business rules
4. **Data Volume**: Monitor data growth patterns
5. **Quality Report**: Generate comprehensive quality metrics

## 📈 Data Quality & Testing

### dbt Tests
- **Not Null Tests**: Ensure critical fields are populated
- **Unique Tests**: Validate primary keys
- **Accepted Values**: Check valid platform values
- **Range Tests**: Validate numeric ranges (sentiment scores, engagement rates)
- **Referential Integrity**: Ensure data relationships

### Custom Quality Checks
- Row count monitoring
- Duplicate detection
- Data freshness validation
- Business rule validation
- Volume trend analysis

## 📊 Dashboards & Analytics

### Superset Dashboards
1. **Daily Engagement Trends**: Time series of engagement metrics
2. **Platform Performance**: Engagement rates by social media platform
3. **Brand Analysis**: Top performing brands and campaigns
4. **Sentiment Analysis**: Distribution of sentiment categories
5. **User Insights**: User activity levels and engagement patterns
6. **Hashtag Performance**: Most popular and engaging hashtags

## 🛠️ Development & Operations

### Running Individual Components

**Data Ingestion Only:**
```bash
cd ingestion
python data_ingestion.py --csv-path ./data/Social\ Media\ Engagement\ Dataset.csv
```

**dbt Transformations:**
```bash
cd dbt
dbt deps
dbt run
dbt test
dbt docs generate
```

**Airflow Tasks:**
```bash
# Trigger DAG manually
docker exec -it <airflow-webserver-container> airflow dags trigger social_media_data_pipeline
```

### Monitoring & Logs

**Airflow Logs:**
```bash
docker-compose logs airflow-webserver
docker-compose logs airflow-scheduler
```

**Database Access:**
```bash
docker exec -it <postgres-container> psql -U postgres -d social_media_db
```

## 📋 Example Queries

### Top Engaging Posts
```sql
SELECT 
    post_id,
    platform,
    brand_name,
    engagement_rate,
    total_engagement
FROM analytics.fact_posts 
ORDER BY engagement_rate DESC 
LIMIT 10;
```

### Daily Engagement Trends
```sql
SELECT 
    post_date,
    SUM(total_engagement) as daily_engagement,
    COUNT(*) as post_count
FROM analytics.daily_engagement_metrics 
GROUP BY post_date 
ORDER BY post_date;
```

### User Engagement Analysis
```sql
SELECT 
    engagement_tier,
    COUNT(*) as user_count,
    AVG(total_posts) as avg_posts,
    AVG(avg_engagement_rate) as avg_engagement
FROM analytics.dim_users 
GROUP BY engagement_tier;
```

### Hashtag Performance
```sql
SELECT 
    hashtag,
    usage_count,
    avg_engagement_rate,
    popularity_tier
FROM analytics.dim_hashtags 
WHERE usage_count >= 10
ORDER BY avg_engagement_rate DESC;
```

## 🔍 Data Quality Monitoring

The platform includes comprehensive data quality monitoring:

- **Automated Tests**: dbt tests run on every pipeline execution
- **Quality Checks**: Custom Python functions validate data integrity
- **Monitoring DAG**: Daily quality monitoring with alerting
- **Audit Tables**: Track data quality metrics over time
- **Alerting**: Failed tests trigger notifications

## 🚨 Troubleshooting

### Common Issues

1. **Services Not Starting**
   ```bash
   # Check Docker resources
   docker system df
   docker system prune
   
   # Restart services
   docker-compose down
   docker-compose up -d
   ```

2. **Database Connection Issues**
   ```bash
   # Check PostgreSQL logs
   docker-compose logs postgres
   
   # Verify database exists
   docker exec -it <postgres-container> psql -U postgres -l
   ```

3. **Airflow DAG Not Appearing**
   ```bash
   # Check Airflow logs
   docker-compose logs airflow-webserver
   
   # Restart Airflow
   docker-compose restart airflow-webserver
   ```

4. **dbt Connection Issues**
   ```bash
   # Test dbt connection
   cd dbt
   dbt debug
   ```

## 📚 Learning Resources

- [dbt Documentation](https://docs.getdbt.com/)
- [Apache Airflow Documentation](https://airflow.apache.org/docs/)
- [Apache Superset Documentation](https://superset.apache.org/docs/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

## 🤝 Contributing

This project demonstrates modern data engineering practices and can be extended with:

- Additional data sources
- More sophisticated transformations
- Advanced analytics models
- Real-time data processing
- Machine learning pipelines

## 📄 License

This project is for educational and portfolio purposes. The dataset is from Kaggle and should be used in accordance with their terms of service.

---

**Built with ❤️ using open-source tools for modern data engineering**
