import os
import warnings
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'case-management-secret-key-2024'
    
    MYSQL_HOST = os.environ.get('MYSQL_HOST') or 'localhost'
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT') or 3306)
    MYSQL_USER = os.environ.get('MYSQL_USER') or 'root'
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD') or '1234'
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE') or 'case_management'
    
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}?charset=utf8mb4"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    REDIS_HOST = os.environ.get('REDIS_HOST') or 'localhost'
    REDIS_PORT = int(os.environ.get('REDIS_PORT') or 6379)
    REDIS_PASSWORD = os.environ.get('REDIS_PASSWORD') or ''
    REDIS_DB = int(os.environ.get('REDIS_DB') or 0)
    
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-2024'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)
    
    MAX_LOGIN_FAIL_COUNT = 5
    LOGIN_LOCK_DURATION = 30 * 60
    
    PASSWORD_MIN_LENGTH = 8
    PASSWORD_EXPIRE_DAYS = 90
    
    UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    
    WECHAT_MINI_APPID = os.environ.get('WECHAT_MINI_APPID') or ''
    WECHAT_MINI_SECRET = os.environ.get('WECHAT_MINI_SECRET') or ''


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_ECHO = True


class ProductionConfig(Config):
    DEBUG = False
    
    @classmethod
    def init_app(cls, app):
        Config.init_app(app)
        
        if not os.environ.get('SECRET_KEY'):
            warnings.warn(
                'SECRET_KEY not set in environment! Using default key is insecure in production.',
                RuntimeWarning
            )
        
        if not os.environ.get('JWT_SECRET_KEY'):
            warnings.warn(
                'JWT_SECRET_KEY not set in environment! Using default key is insecure in production.',
                RuntimeWarning
            )
        
        if cls.MYSQL_PASSWORD == '1234':
            warnings.warn(
                'Using default MySQL password "1234" is insecure in production!',
                RuntimeWarning
            )


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
