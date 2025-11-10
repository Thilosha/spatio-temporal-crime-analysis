from flask import Blueprint
# Create a package-level blueprint container; individual modules register their own blueprints here. [web:10]

api = Blueprint("api", __name__)

# Convenience re-exports to allow: from routers import api, ingest_bp, ...
from .ingest import ingest_bp  # noqa: F401  [web:10]
from .hotspots import hotspots_bp  # noqa: F401  [web:2]
from .forecasts import forecasts_bp  # noqa: F401  [web:15]
from .alerts import alerts_bp  # noqa: F401  [web:2]
from .geocode import geocode_bp  # noqa: F401  [web:10]
from .features import features_bp  # noqa: F401  [web:15]
