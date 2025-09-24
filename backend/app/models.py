"""
Pydantic models for API request/response validation
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ThreatEventCreate(BaseModel):
    event_type: str
    source_type: str = "legacy"
    source_name: Optional[str] = None
    source_address: Optional[str] = None
    destination_ip: Optional[str] = None
    severity: str = "Medium"
    message: Optional[str] = None
    confidence_score: float = 0.5
    
    # ESP32 specific fields
    threat_type: Optional[str] = None
    target_ssid: Optional[str] = None
    target_bssid: Optional[str] = None
    signal_strength: Optional[int] = None
    detection_rule: Optional[str] = None
    node_id: Optional[str] = None
    mac_address: Optional[str] = None

class ThreatEventResponse(BaseModel):
    id: int
    event_type: str
    source_type: str
    source_name: Optional[str]
    severity: str
    message: Optional[str]
    timestamp: datetime
    confidence_score: float
    
    class Config:
        from_attributes = True

class ESP32NodeResponse(BaseModel):
    id: int
    node_id: str
    mac_address: Optional[str]
    ip_address: Optional[str]
    last_heartbeat: Optional[datetime]
    status: str
    threats_detected: int
    
    class Config:
        from_attributes = True
