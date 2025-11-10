from sqlalchemy import Column, Integer, String, DateTime, Float, Index
from db import Base

class ForecastTractHourly(Base):
    __tablename__ = "forecast_tract_hourly"

    id = Column(Integer, primary_key=True)
    tract = Column(String(11), nullable=False, index=True)  # GEOID tract [web:15]
    t = Column(DateTime(timezone=True), nullable=False, index=True)  # forecast timestamp [web:15]
    model = Column(String(32), nullable=False, index=True)  # "gbm" | "poisson" | "ensemble" [web:15]
    yhat = Column(Float, nullable=False)  # predicted intensity [web:15]
    yhat_lo = Column(Float, nullable=True)  # optional lower bound [web:15]
    yhat_hi = Column(Float, nullable=True)  # optional upper bound [web:15]
    horizon_h = Column(Integer, nullable=True)  # hours ahead [web:15]
    version = Column(String(40), nullable=True)  # model version/hash [web:15]

Index("ix_forecast_tract_t", ForecastTractHourly.tract, ForecastTractHourly.t)  # [web:15]


class ForecastBgHourly(Base):
    __tablename__ = "forecast_bg_hourly"

    id = Column(Integer, primary_key=True)
    bg = Column(String(12), nullable=False, index=True)  # GEOID BG [web:15]
    t = Column(DateTime(timezone=True), nullable=False, index=True)
    model = Column(String(32), nullable=False, index=True)
    yhat = Column(Float, nullable=False)
    yhat_lo = Column(Float, nullable=True)
    yhat_hi = Column(Float, nullable=True)
    horizon_h = Column(Integer, nullable=True)
    version = Column(String(40), nullable=True)

Index("ix_forecast_bg_t", ForecastBgHourly.bg, ForecastBgHourly.t)  # [web:15]
