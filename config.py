import os
from datetime import timedelta

class Config:
    """Configuration de base pour l'application Flask"""
    
    # Clés secrètes (À CHANGER EN PRODUCTION)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production-12345'
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-change-in-production-67890'
    
    # Configuration de la base de données
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///blog.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Configuration JWT
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # Configuration CORS
    CORS_HEADERS = 'Content-Type'
    
    # Pagination
    ARTICLES_PER_PAGE = 10
    USERS_PER_PAGE = 20
