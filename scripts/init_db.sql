-- Initialize databases for the Social Media Engagement Data Platform

-- Create databases
CREATE DATABASE social_media_db;
CREATE DATABASE airflow_db;
CREATE DATABASE superset_db;

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE social_media_db TO postgres;
GRANT ALL PRIVILEGES ON DATABASE airflow_db TO postgres;
GRANT ALL PRIVILEGES ON DATABASE superset_db TO postgres;

-- Connect to social_media_db and create schemas
\c social_media_db;

-- Create schemas
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS analytics;

-- Grant permissions on schemas
GRANT ALL ON SCHEMA raw TO postgres;
GRANT ALL ON SCHEMA staging TO postgres;
GRANT ALL ON SCHEMA analytics TO postgres;

-- Create raw table for CSV ingestion
CREATE TABLE IF NOT EXISTS raw.social_media_engagement (
    post_id VARCHAR(50),
    timestamp TIMESTAMP,
    day_of_week VARCHAR(20),
    platform VARCHAR(20),
    user_id VARCHAR(50),
    location VARCHAR(100),
    language VARCHAR(10),
    text_content TEXT,
    hashtags TEXT,
    mentions TEXT,
    keywords TEXT,
    topic_category VARCHAR(50),
    sentiment_score DECIMAL(5,4),
    sentiment_label VARCHAR(20),
    emotion_type VARCHAR(20),
    toxicity_score DECIMAL(5,4),
    likes_count INTEGER,
    shares_count INTEGER,
    comments_count INTEGER,
    impressions INTEGER,
    engagement_rate DECIMAL(8,5),
    brand_name VARCHAR(100),
    product_name VARCHAR(100),
    campaign_name VARCHAR(100),
    campaign_phase VARCHAR(50),
    user_past_sentiment_avg DECIMAL(5,4),
    user_engagement_growth DECIMAL(5,4),
    buzz_change_rate DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_raw_post_id ON raw.social_media_engagement(post_id);
CREATE INDEX IF NOT EXISTS idx_raw_user_id ON raw.social_media_engagement(user_id);
CREATE INDEX IF NOT EXISTS idx_raw_timestamp ON raw.social_media_engagement(timestamp);
CREATE INDEX IF NOT EXISTS idx_raw_platform ON raw.social_media_engagement(platform);
CREATE INDEX IF NOT EXISTS idx_raw_brand_name ON raw.social_media_engagement(brand_name);

-- Create audit table for data quality monitoring
CREATE TABLE IF NOT EXISTS raw.data_quality_audit (
    audit_id SERIAL PRIMARY KEY,
    table_name VARCHAR(100),
    check_type VARCHAR(50),
    check_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    row_count BIGINT,
    duplicate_count BIGINT,
    null_count BIGINT,
    check_status VARCHAR(20),
    error_message TEXT
);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for updated_at
CREATE TRIGGER update_social_media_engagement_updated_at 
    BEFORE UPDATE ON raw.social_media_engagement 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
