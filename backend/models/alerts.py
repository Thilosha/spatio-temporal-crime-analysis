from sqlalchemy import Column, Integer, String, DateTime, Float, Index
from geoalchemy2 import Geometry
from db import Base

class AlertCluster(Base):
    __tablename__ = "alert_clusters"

    id = Column(Integer, primary_key=True)
    category = Column(String(32), nullable=False, index=True)  # new|intensifying|persistent [web:2]
    severity = Column(Float, nullable=False)  # numeric score (e.g., Gi* z or likelihood) [web:2]
    window_start = Column(DateTime(timezone=True), nullable=False, index=True)  # [web:2]
    window_end = Column(DateTime(timezone=True), nullable=False, index=True)  # [web:2]
    notes = Column(String(256), nullable=True)  # optional annotation [web:2]

    # Spatial footprint of cluster (polygon or multipolygon) in WGS84
    geom = Column(Geometry(geometry_type="MULTIPOLYGON", srid=4326, spatial_index=True), nullable=False)  # [web:2][web:10]

Index("ix_alerts_window", AlertCluster.window_start, AlertCluster.window_end)  # [web:2]
