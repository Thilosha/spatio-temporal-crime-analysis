from typing import List, Optional, Literal
from datetime import datetime
from pydantic import BaseModel, Field, validator

class CallRecord(BaseModel):
    timestamp: datetime = Field(..., description="UTC timestamp in ISO8601")
    lon: float = Field(..., ge=-180, le=180, description="Longitude (WGS84)")
    lat: float = Field(..., ge=-90, le=90, description="Latitude (WGS84)")
    call_type: Optional[str] = Field(default="unknown")
    source: Optional[str] = Field(default="unknown")

class IngestCallsJSON(BaseModel):
    records: List[CallRecord]

class GeocodeBatchRequest(BaseModel):
    addresses: List[str]

class TimeWindow(BaseModel):
    start: datetime
    end: datetime

    @validator("end")
    def end_after_start(cls, v, values):
        if "start" in values and v <= values["start"]:
            raise ValueError("end must be after start")
        return v

class KDEParams(BaseModel):
    bandwidth: float = Field(1500.0, gt=0)
    grid: int = Field(128, ge=16, le=2048)

class ForecastQuery(BaseModel):
    geography: Literal["tract", "bg"] = "tract"
    limit: int = Field(20000, ge=1, le=200000)

class AlertsQuery(BaseModel):
    since: Optional[datetime] = None
