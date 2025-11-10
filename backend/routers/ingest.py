import io
import pandas as pd
from flask import Blueprint, request, jsonify
from sqlalchemy import text
from db import engine
from datetime import datetime

ingest_bp = Blueprint("ingest", __name__, url_prefix="/ingest")

def parse_payload_to_df(file_storage=None, json_payload=None) -> pd.DataFrame:
    """
    Expect columns: timestamp, lon, lat, call_type, source.
    Returns DataFrame with ts (UTC), lon, lat, call_type, source, hour_of_week. [web:12][web:10]
    """
    if file_storage is not None:
        content = file_storage.read()
        df = pd.read_csv(io.BytesIO(content))
    elif json_payload is not None:
        df = pd.DataFrame(json_payload)
    else:
        raise ValueError("Provide file or JSON body")
    if "timestamp" not in df.columns:
        raise ValueError("Missing 'timestamp'")
    df["ts"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    if "lon" not in df.columns or "lat" not in df.columns:
        raise ValueError("Missing 'lon'/'lat'")
    df["hour_of_week"] = df["ts"].dt.dayofweek * 24 + df["ts"].dt.hour  # 0..167 [web:10]
    df["call_type"] = df.get("call_type", "unknown")
    df["source"] = df.get("source", "unknown")
    df = df.dropna(subset=["ts", "lon", "lat"])
    return df[["ts", "lon", "lat", "call_type", "source", "hour_of_week"]]

def upsert_calls(df: pd.DataFrame) -> int:
    """
    Minimal PostGIS insert using WKT -> ST_GeomFromText; assumes postgis enabled. [web:10]
    """
    rows = 0
    with engine.begin() as conn:
        for _, r in df.iterrows():
            ts = r["ts"].to_pydatetime()
            lon, lat = float(r["lon"]), float(r["lat"])
            call_type = str(r["call_type"])
            source = str(r["source"])
            stmt = text("""
                INSERT INTO call_events (ts, source, call_type, geom)
                VALUES (:ts, :source, :call_type, ST_SetSRID(ST_MakePoint(:lon, :lat), 4326))
            """)
            conn.execute(stmt, {"ts": ts, "source": source, "call_type": call_type, "lon": lon, "lat": lat})
            rows += 1
    return rows  # [web:10]

@ingest_bp.post("/calls")
def ingest_calls():
    """
    Upload CSV via multipart/form-data (key='file') or JSON array body. [web:12][web:10]
    """
    try:
        if "file" in request.files:
            df = parse_payload_to_df(file_storage=request.files["file"])
        else:
            payload = request.get_json(force=True, silent=False)
            df = parse_payload_to_df(json_payload=payload)
        count = upsert_calls(df)
        return jsonify({"rows_ingested": int(count)}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400
