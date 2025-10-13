# Superset configuration for Social Media Engagement Data Platform

import os

# Database configuration
SQLALCHEMY_DATABASE_URI = 'postgresql://postgres:postgres@postgres:5432/superset_db'

# Security
SECRET_KEY = 'your-secret-key-change-this-in-production'

# Feature flags
FEATURE_FLAGS = {
    'ENABLE_TEMPLATE_PROCESSING': True,
    'DASHBOARD_NATIVE_FILTERS': True,
    'DASHBOARD_CROSS_FILTERS': True,
    'DASHBOARD_RBAC': True,
}

# Cache configuration
CACHE_CONFIG = {
    'CACHE_TYPE': 'simple',
    'CACHE_DEFAULT_TIMEOUT': 300
}

# Data source configuration
DATA_SOURCES = {
    'social_media_db': {
        'type': 'postgresql',
        'host': 'postgres',
        'port': 5432,
        'database': 'social_media_db',
        'username': 'postgres',
        'password': 'postgres'
    }
}
