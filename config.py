"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    \"\"\"BASE CONFIGURATION\"\"\"

    SECRET_KEY = os.environ.get('SECRET_KEY') or 'a-hard-to-get-string'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('SECRET_KEY')

class DevelopmentConfig(Config):
    \"\"\" Development Configuration \"\"\"
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get('DEV_DATABASE_URI') or \\
    'mysql+mysqlconnector://root:root@localhost/registration_details'

class TestingConfig(Config):
    \"\"\" Testing Configuration \"\"\"
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    JWT_SECRET_KEY = 'test-secret-key'

class ProductionConfig(Config):
    \"\"\" Production Configuration \"\"\"
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('PROD_DATABASE_URI')

config_by_name = {
    'dev': DevelopmentConfig,
    'test': TestingConfig,
    'prod': ProductionConfig
}
"""
