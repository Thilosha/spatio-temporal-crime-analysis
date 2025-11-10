import pandas as pd
from flask import Blueprint, request, jsonify
from sqlalchemy import text
from db import engine

features_bp = Blueprint("features", __name__, url_prefix="/features")

@features_bp.get("/tract/hourly")
def build_tract_hourly():
    """
    On-demand feature assembly by tract and hour bucket (simplified).
    Returns counts per tract per hour for a date window. [web:15]
    Query params: start=ISO8601, end=ISO8601. [web:10]
    """
    start = request.args.get("start")
    end = request.args.get("end")
    if not start or not end:
        return jsonify({"error": "start and end required"}), 400

    sql = text("""
        WITH calls AS (
          SELECT date_trunc('hour', ts) AS t_hour,
                 tract,
                 COUNT(*)::int AS n
          FROM call_events
          WHERE ts >= :start AND ts < :end
          GROUP BY 1, 2
        )
        SELECT t_hour AS t, tract, n
        FROM calls
        ORDER BY t, tract
    """)
    with engine.begin() as conn:
        rows = conn.execute(sql, {"start": start, "end": end}).mappings().all()
    df = pd.DataFrame(rows)
    if df.empty:
        return jsonify({"features": []})
    # wide pivot for model input shape (demo)
    pivot = df.pivot_table(index="t", columns="tract", values="n", fill_value=0).reset_index()
    # serialize to plain lists
    records = df.to_dict(orient="records")
    return jsonify({"features": records, "wide": pivot.to_dict(orient="list")})
# [web:15][web:10]
