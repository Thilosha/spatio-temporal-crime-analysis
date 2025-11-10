from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

# GeoJSON models (simplified for API typing)
class GeoJSONGeometry(BaseModel):
    type: str
    coordinates: Any

class GeoJSONFeature(BaseModel):
    type: str = "Feature"
    geometry: GeoJSONGeometry
    properties: Dict[str, Any] = Field(default_factory=dict)

class GeoJSONFeatureCollection(BaseModel):
    type: str = "FeatureCollection"
    features: List[GeoJSONFeature]

# Forecast outputs
class ForecastItem(BaseModel):
    tract: Optional[str] = None
    bg: Optional[str] = None
    t: datetime
    model: Optional[str] = None
    yhat: float
    yhat_lo: Optional[float] = None
    yhat_hi: Optional[float] = None
    horizon_h: Optional[int] = None
    version: Optional[str] = None

class ForecastResponse(BaseModel):
    predictions: List[ForecastItem]

# Alerts outputs
class AlertFeature(BaseModel):
    type: str = "Feature"
    geometry: Dict[str, Any]
    properties: Dict[str, Any]

class AlertsGeoJSON(BaseModel):
    type: str = "FeatureCollection"
    features: List[AlertFeature]
