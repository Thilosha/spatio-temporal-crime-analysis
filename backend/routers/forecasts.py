import pandas as pd
from flask import Blueprint, jsonify, request
from sqlalchemy import text
from db import engine

forecasts_bp = Blueprint("forecasts", __name__, url_prefix="/forecast")

@forecasts_bp.get("/tract")
def forecast_tract():
    """
    Return most recent saved hourly forecasts from DB if available,
    otherwise return an empty set. Expected table: forecast_tract_hourly. [web:15]
    """
    limit = int(request.args.get("limit", "20000"))
    sql = text("""
        SELECT tract, t, model, yhat, yhat_lo, yhat_hi, horizon_h, version
        FROM forecast_tract_hourly
        ORDER BY t DESC
        LIMIT :limit
    """)
    with engine.begin() as conn:
        rows = conn.execute(sql, {"limit": limit}).mappings().all()
    return jsonify({"predictions": rows})
# [web:15]

@forecasts_bp.get("/bg")
def forecast_bg():
    """
    Return BG-level hourly forecasts if present. [web:15]
    """
    limit = int(request.args.get("limit", "20000"))
    sql = text("""
        SELECT bg, t, model, yhat, yhat_lo, yhat_hi, horizon_h, version
        FROM forecast_bg_hourly
        ORDER BY t DESC
        LIMIT :limit
    """)
    with engine.begin() as conn:
        rows = conn.execute(sql, {"limit": limit}).mappings().all()
    return jsonify({"predictions": rows})
# [web:15]
