import os

class Config:
    # Core
    ENV = os.getenv("FLASK_ENV", "development")  # [web:10]
    DEBUG = ENV != "production"  # [web:10]
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")  # [web:10]

    # Database (PostGIS)
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:postgres@localhost:5432/riskdb"
    )  # [web:10]

    # Spatial reference systems
    REGION_CRS = os.getenv("REGION_CRS", "EPSG:26986")  # MA Mainland example [web:9]
    WEB_CRS = "EPSG:3857"  # tiles and web mapping [web:9]

    # Files and models
    DATA_DIR = os.getenv("DATA_DIR", "./data")  # [web:10]
    TILE_DIR = os.getenv("TILE_DIR", "./data/tiles")  # [web:7]
    MODEL_DIR = os.getenv("MODEL_DIR", "./models_store")  # [web:15]

    # Time bucketing
    TIME_BUCKET = os.getenv("TIME_BUCKET", "1H")  # hour buckets [web:10]

    # Ingest
    MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "50"))  # [web:10]

config = Config()
