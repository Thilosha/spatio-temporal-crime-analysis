from flask import Blueprint, jsonify, request
from sqlalchemy import text
from db import engine

alerts_bp = Blueprint("alerts", __name__, url_prefix="/alerts")

@alerts_bp.get("")
def list_alerts():
    """
    Return active or recent alert clusters with categories and severity. [web:2]
    Query params: since=ISO8601 (optional). [web:2]
    """
    since = request.args.get("since", None)
    if since:
        sql = text("""
            SELECT id, category, severity, window_start, window_end,
                   ST_AsGeoJSON(geom)::json AS geometry
            FROM alert_clusters
            WHERE window_end >= :since
            ORDER BY window_end DESC
            LIMIT 500
        """)
        params = {"since": since}
    else:
        sql = text("""
            SELECT id, category, severity, window_start, window_end,
                   ST_AsGeoJSON(geom)::json AS geometry
            FROM alert_clusters
            ORDER BY window_end DESC
            LIMIT 500
        """)
        params = {}
    with engine.begin() as conn:
        rows = conn.execute(sql, params).mappings().all()
    features = [{
        "type": "Feature",
        "geometry": r["geometry"],
        "properties": {
            "id": r["id"],
            "category": r["category"],
            "severity": r["severity"],
            "window_start": r["window_start"].isoformat() if r["window_start"] else None,
            "window_end": r["window_end"].isoformat() if r["window_end"] else None
        }
    } for r in rows]
    return jsonify({"type": "FeatureCollection", "features": features})
# [web:2][web:10]
