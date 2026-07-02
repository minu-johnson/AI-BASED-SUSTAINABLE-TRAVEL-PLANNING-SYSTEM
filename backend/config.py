"""
Configuration file for EcoVoyage application
Contains all application settings, API keys, and constants
"""

import os
from datetime import timedelta

class Config:
    """Base configuration class"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'ecovoyage-super-secret-key-2024-change-in-production'
    
    # Database settings
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DATABASE_PATH = os.path.join(BASE_DIR, '..', 'database', 'ecovoyage.db')
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{DATABASE_PATH}'
    
    # Session settings
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # CORS settings
    CORS_HEADERS = 'Content-Type'
    
    # API Keys (use dummy keys for development)
    WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY') or 'dummy_weather_api_key_12345'
    MAPS_API_KEY = os.environ.get('MAPS_API_KEY') or 'dummy_maps_api_key_12345'
    NEWS_API_KEY = os.environ.get('NEWS_API_KEY') or 'dummy_news_api_key_12345'
    
    # Application constants
    MAX_ITINERARY_DAYS = 30
    MIN_BUDGET = 100
    MAX_BUDGET = 100000
    
    # Eco-score weights (used in sustainability calculation)
    ECO_WEIGHTS = {
        'carbon_footprint': 0.35,
        'renewable_energy': 0.25,
        'waste_management': 0.20,
        'local_economy': 0.20
    }
    
    # Crisis threshold (safety score below this triggers rerouting)
    SAFETY_THRESHOLD = 60
    
    # Similarity threshold for destination matching
    SIMILARITY_THRESHOLD = 0.65
    
    # Pre-seeded destinations data
    SEED_DESTINATIONS = [
        {
            'name': 'Bali, Indonesia',
            'category': 'Beach',
            'climate': 'Tropical',
            'avg_budget': 1500,
            'activities': ['Beach', 'Culture', 'Adventure', 'Wellness'],
            'eco_score': 78,
            'safety_score': 85,
            'description': 'Tropical paradise with rich culture and beautiful beaches',
            'carbon_offset': 'High',
            'renewable_energy': 65,
            'approved': True
        },
        {
            'name': 'Reykjavik, Iceland',
            'category': 'Nature',
            'climate': 'Cold',
            'avg_budget': 3500,
            'activities': ['Nature', 'Adventure', 'Photography'],
            'eco_score': 92,
            'safety_score': 95,
            'description': 'Land of fire and ice with stunning natural wonders',
            'carbon_offset': 'Very High',
            'renewable_energy': 98,
            'approved': True
        },
        {
            'name': 'Kyoto, Japan',
            'category': 'Cultural',
            'climate': 'Temperate',
            'avg_budget': 2500,
            'activities': ['Culture', 'History', 'Food', 'Photography'],
            'eco_score': 85,
            'safety_score': 98,
            'description': 'Ancient temples and traditional Japanese culture',
            'carbon_offset': 'High',
            'renewable_energy': 72,
            'approved': True
        },
        {
            'name': 'Costa Rica',
            'category': 'Eco-Tourism',
            'climate': 'Tropical',
            'avg_budget': 2000,
            'activities': ['Nature', 'Adventure', 'Wildlife', 'Beach'],
            'eco_score': 95,
            'safety_score': 88,
            'description': 'Eco-tourism paradise with incredible biodiversity',
            'carbon_offset': 'Very High',
            'renewable_energy': 95,
            'approved': True
        },
        {
            'name': 'Swiss Alps, Switzerland',
            'category': 'Mountain',
            'climate': 'Cold',
            'avg_budget': 4000,
            'activities': ['Adventure', 'Nature', 'Photography', 'Skiing'],
            'eco_score': 88,
            'safety_score': 99,
            'description': 'Majestic mountains with pristine natural beauty',
            'carbon_offset': 'High',
            'renewable_energy': 80,
            'approved': True
        },
        {
            'name': 'Santorini, Greece',
            'category': 'Beach',
            'climate': 'Mediterranean',
            'avg_budget': 2800,
            'activities': ['Beach', 'Culture', 'Food', 'Romance'],
            'eco_score': 75,
            'safety_score': 90,
            'description': 'Stunning white-washed buildings and blue-domed churches',
            'carbon_offset': 'Medium',
            'renewable_energy': 68,
            'approved': True
        },
        {
            'name': 'Maldives',
            'category': 'Beach',
            'climate': 'Tropical',
            'avg_budget': 5000,
            'activities': ['Beach', 'Diving', 'Wellness', 'Romance'],
            'eco_score': 70,
            'safety_score': 92,
            'description': 'Luxury island paradise with crystal-clear waters',
            'carbon_offset': 'Medium',
            'renewable_energy': 55,
            'approved': True
        },
        {
            'name': 'New Zealand',
            'category': 'Nature',
            'climate': 'Temperate',
            'avg_budget': 3800,
            'activities': ['Nature', 'Adventure', 'Hiking', 'Photography'],
            'eco_score': 90,
            'safety_score': 96,
            'description': 'Breathtaking landscapes and outdoor adventures',
            'carbon_offset': 'Very High',
            'renewable_energy': 85,
            'approved': True
        },
        {
            'name': 'Barcelona, Spain',
            'category': 'City',
            'climate': 'Mediterranean',
            'avg_budget': 2200,
            'activities': ['Culture', 'Food', 'Beach', 'History'],
            'eco_score': 76,
            'safety_score': 82,
            'description': 'Vibrant city with unique architecture and culture',
            'carbon_offset': 'Medium',
            'renewable_energy': 65,
            'approved': True
        },
        {
            'name': 'Norway Fjords',
            'category': 'Nature',
            'climate': 'Cold',
            'avg_budget': 4200,
            'activities': ['Nature', 'Cruise', 'Photography', 'Hiking'],
            'eco_score': 93,
            'safety_score': 97,
            'description': 'Stunning fjords and northern lights',
            'carbon_offset': 'Very High',
            'renewable_energy': 96,
            'approved': True
        }
    ]

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}