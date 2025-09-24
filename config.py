from datetime import timedelta

class Config:
    SQLALCHEMY_DATABASE_URI = "sqlite:///app.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = "change-this-secret"   # ⚠️ Change in production
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
