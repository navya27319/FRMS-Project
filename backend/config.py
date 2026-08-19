import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "msil-frms-secret-jwt-key-2026-secure")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "msil-frms-jwt-token-key-2026")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    # Use SQLite by default for zero-setup, support MySQL when configured
    # e.g., mysql+mysqlconnector://root:password@localhost/frms_db
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", 
        f"sqlite:///{os.path.join(BASE_DIR, 'frms.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # ML Models directory
    MODELS_DIR = os.getenv(
        "MODELS_DIR", 
        os.path.abspath(os.path.join(BASE_DIR, "..", "models"))
    )
    
    # CORS configuration
    CORS_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"]
