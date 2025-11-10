from sqlalchemy import Column, Integer, String, DateTime, Index
from sqlalchemy.dialects.postgresql import JSONB
from geoalchemy2 import Geometry
from db import Base
from sqlalchemy.sql import func

class CallEvent(Base):
    __tablename__ = "call_events"

    id = Column(Integer, primary_key=True)
    ts = Column(DateTime(timezone=True), nullable=False, index=True)  # event timestamp [web:10]
    source = Column(String(50), nullable=False, index=True)  # 911, helpline, etc. [web:12]
    call_type = Column(String(100), nullable=True, index=True)  # category [web:12]
    tract = Column(String(11), nullable=True, index=True)  # GEOID tract [web:10]
    bg = Column(String(12), nullable=True, index=True)  # GEOID block group [web:10]
    props = Column(JSONB, nullable=True)  # raw or extra attributes [web:10]

    # PostGIS point in WGS84
    geom = Column(Geometry(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False)  # [web:10]

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)  # [web:10]
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())  # [web:10]

# Common indices to accelerate typical queries
Index("ix_calls_ts_source", CallEvent.ts, CallEvent.source)  # [web:10]
Index("ix_calls_geom_gist", CallEvent.geom, postgresql_using="gist")  # PostGIS index [web:10]
