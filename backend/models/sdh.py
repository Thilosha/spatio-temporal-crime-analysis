from sqlalchemy import Column, Integer, String, Float, UniqueConstraint
from geoalchemy2 import Geometry
from db import Base

class SdohTract(Base):
    __tablename__ = "sdoh_tract"

    id = Column(Integer, primary_key=True)
    tract = Column(String(11), nullable=False, index=True)  # GEOID tract [web:13]
    median_income = Column(Float, nullable=True)  # e.g., ACS variable [web:13]
    housing_instability = Column(Float, nullable=True)  # proxy index [web:13]
    transit_access = Column(Float, nullable=True)  # e.g., stops per km² [web:13]
    green_space_pct = Column(Float, nullable=True)  # % area greenspace [web:13]
    population = Column(Integer, nullable=True)  # denominator for rates [web:13]

    # Optional tract polygon for joins/visualization
    geom = Column(Geometry(geometry_type="MULTIPOLYGON", srid=4326, spatial_index=True), nullable=True)  # [web:10]

    __table_args__ = (
        UniqueConstraint("tract", name="uq_sdoh_tract_geoid"),
    )

class SdohBlockGroup(Base):
    __tablename__ = "sdoh_bg"

    id = Column(Integer, primary_key=True)
    bg = Column(String(12), nullable=False, index=True)  # GEOID block group [web:13]
    median_income = Column(Float, nullable=True)
    housing_instability = Column(Float, nullable=True)
    transit_access = Column(Float, nullable=True)
    green_space_pct = Column(Float, nullable=True)
    population = Column(Integer, nullable=True)

    geom = Column(Geometry(geometry_type="MULTIPOLYGON", srid=4326, spatial_index=True), nullable=True)  # [web:10]

    __table_args__ = (
        UniqueConstraint("bg", name="uq_sdoh_bg_geoid"),
    )
