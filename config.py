import os
from typing import Optional

class Config:
    # Flask Configuration
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
    PORT = int(os.environ.get('PORT', 5000))
    HOST = os.environ.get('HOST', '0.0.0.0')
    
    # Redis Configuration
    REDIS_HOST = os.environ.get('REDIS_HOST', 'localhost')
    REDIS_PORT = int(os.environ.get('REDIS_PORT', 6379))
    REDIS_DB = int(os.environ.get('REDIS_DB', 0))
    
    # Aviation Edge API Configuration
    AVIATION_EDGE_API_KEY = os.environ.get('AVIATION_EDGE_API_KEY')
    
    # Cache Configuration
    CACHE_DEFAULT_TTL = int(os.environ.get('CACHE_DEFAULT_TTL', 300))  # 5 minutes
    FLIGHT_CACHE_TTL = int(os.environ.get('FLIGHT_CACHE_TTL', 180))   # 3 minutes
    
    # Scraper Configuration
    SCRAPER_TIMEOUT = int(os.environ.get('SCRAPER_TIMEOUT', 10))
    USE_MOCK_DATA = os.environ.get('USE_MOCK_DATA', 'False').lower() == 'true'
    
    # API Configuration
    MAX_PER_PAGE = int(os.environ.get('MAX_PER_PAGE', 100))
    DEFAULT_PER_PAGE = int(os.environ.get('DEFAULT_PER_PAGE', 50))
    
    # Logging Configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO').upper()
    
    # IAA URLs
    IAA_BASE_URL = "https://www.iaa.gov.il"
    IAA_ARRIVALS_URL = f"{IAA_BASE_URL}/en/airports/ben-gurion/flight-board/?flightType=arrivals"
    IAA_DEPARTURES_URL = f"{IAA_BASE_URL}/en/airports/ben-gurion/flight-board/?flightType=departures"
    
    @classmethod
    def get_config_dict(cls) -> dict:
        return {
            'debug': cls.DEBUG,
            'port': cls.PORT,
            'host': cls.HOST,
            'redis_host': cls.REDIS_HOST,
            'redis_port': cls.REDIS_PORT,
            'cache_ttl': cls.CACHE_DEFAULT_TTL,
            'has_aviation_api_key': bool(cls.AVIATION_EDGE_API_KEY),
            'use_mock_data': cls.USE_MOCK_DATA,
            'max_per_page': cls.MAX_PER_PAGE,
            'log_level': cls.LOG_LEVEL
        }