"""
Configuration management for Event Discovery API
Loads environment variables and provides configuration to Flask app
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base Configuration"""
    
    # Flask Settings
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    PORT = int(os.getenv('PORT', 8000))
    
    # Zoho OAuth Credentials
    CLIENT_ID = os.getenv('CLIENT_ID')
    CLIENT_SECRET = os.getenv('CLIENT_SECRET')
    REDIRECT_URI = os.getenv('REDIRECT_URI', 'http://localhost:8000/callback')
    
    # Zoho Sheet Details
    ORGANIZATION_KEY = os.getenv('ORGANIZATION_KEY')
    SHEET_ID = os.getenv('SHEET_ID', '0')
    ZOHO_DOMAIN = os.getenv('ZOHO_DOMAIN', 'https://sheet.zoho.com')
    
    # Zoho API Endpoints
    OAUTH_AUTHORIZE_URL = "https://accounts.zoho.com/oauth/v2/auth"
    OAUTH_TOKEN_URL = "https://accounts.zoho.com/oauth/v2/token"
    SHEETS_API_URL = f"{ZOHO_DOMAIN}/api/v2"
    
    # CORS Configuration
    CORS_ORIGINS = ["*"]  # For development only, restrict in production
    
    @staticmethod
    def validate_config():
        """Validate that all required config variables are set"""
        required_vars = ['CLIENT_ID', 'CLIENT_SECRET', 'ORGANIZATION_KEY']
        missing_vars = []
        
        for var in required_vars:
            if not getattr(Config, var, None):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")


class DevelopmentConfig(Config):
    """Development Configuration"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production Configuration"""
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    """Testing Configuration"""
    DEBUG = True
    TESTING = True


# Config dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
