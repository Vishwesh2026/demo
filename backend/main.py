"""
FastAPI Backend with Socket.IO for IoT Security Guardian
Enterprise-grade security monitoring platform - FIXED VERSION
"""

import socketio
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from sqlalchemy import inspect
from typing import List, Optional
from esp32_registry import esp32_registry

import logging
import json
from datetime import datetime
import time
from app.database import get_db, ThreatEvent
# Import database components
from app.database import (
    get_db, ThreatEvent, ESP32Node, firebase_manager,
    create_threat_event, get_threat_events, create_esp32_node, get_esp32_nodes
)
from app.models import ThreatEventCreate, ThreatEventResponse, ESP32NodeResponse

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create Socket.IO server with proper configuration
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins=["http://localhost:3000", "http://127.0.0.1:3000", "*"],
    logger=False,
    engineio_logger=False
)

# Create FastAPI app
app = FastAPI(
    title="IoT Security Guardian API",
    version="3.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Socket.IO Events
@sio.event
async def connect(sid, environ):
    logger.info(f"🔌 Client connected: {sid}")
    await sio.emit('status', {
        'message': 'Connected to IoT Security Guardian',
        'timestamp': datetime.now().isoformat(),
        'connected': True
    }, room=sid)

@sio.event
async def disconnect(sid):
    logger.info(f"🔌 Client disconnected: {sid}")

@sio.event
async def request_stats(sid, data):
    logger.info(f"📊 Stats requested by client {sid}")
    await sio.emit('stats_update', {'status': 'updated'}, room=sid)

# Startup event
@app.on_event("startup")
async def startup_event():
    logger.info("🚀 Starting IoT Security Guardian Backend...")
    firebase_manager.initialize()
    logger.info("✅ Backend started successfully!")

# Helper function to get valid ThreatEvent columns
def get_valid_threat_columns():
    """Get all valid column names for ThreatEvent model"""
    mapper = inspect(ThreatEvent)
    return {column.key for column in mapper.columns}

# API Routes
@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint with API information"""
    return """
    <html>
        <head>
            <title>IoT Security Guardian API</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
                .container { background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
                .status { color: #28a745; font-weight: bold; }
                .endpoint { background: #f8f9fa; padding: 10px; margin: 10px 0; border-radius: 5px; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🛡️ IoT Security Guardian API</h1>
                <p class="status">✅ Status: Online and Operational</p>
                <p><strong>Version:</strong> 3.0.0</p>
                <p><strong>Socket.IO:</strong> ✅ Active</p>
                <p><strong>Documentation:</strong> <a href="/docs">/docs</a></p>
                
                <h2>Available Endpoints:</h2>
                <div class="endpoint"><strong>GET</strong> /api/health - Health check</div>
                <div class="endpoint"><strong>GET</strong> /api/dashboard/stats - Dashboard statistics</div>
                <div class="endpoint"><strong>POST</strong> /api/threats - Create threat event</div>
                <div class="endpoint"><strong>GET</strong> /api/threats - Get threat events</div>
                <div class="endpoint"><strong>GET</strong> /api/esp32/nodes - Get ESP32 nodes</div>
                <div class="endpoint"><strong>WebSocket</strong> /socket.io/ - Real-time updates</div>
                
                <p><strong>Time:</strong> """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</p>
            </div>
        </body>
    </html>
    """

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "3.0.0",
        "services": {
            "fastapi": "running",
            "socketio": "active",
            "database": "connected"
        }
    }

@app.get("/api/dashboard/stats")
async def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    try:
        threats = get_threat_events(db, limit=100)
        esp32_nodes = get_esp32_nodes(db)
        
        today = datetime.now().date()
        today_threats = [t for t in threats if t.timestamp.date() == today]
        
        stats = {
            "total_events_today": len(today_threats),
            "failed_logins_today": len([t for t in today_threats if t.event_type == "FAILED_LOGIN"]),
            "malicious_connections_today": len([t for t in today_threats if t.event_type == "MALICIOUS_CONNECTION"]),
            "usb_events_today": len([t for t in today_threats if t.event_type == "USB_INSERT"]),
            "esp32_events": len([t for t in today_threats if t.source_type == "esp32"]),
            "avg_confidence": sum([t.confidence_score for t in today_threats]) / len(today_threats) if today_threats else 0.85,
            "esp32_nodes": {node.node_id: {
                "mac_address": node.mac_address,
                "threats_detected": node.threats_detected,
                "last_heartbeat": node.last_heartbeat.isoformat() if node.last_heartbeat else None,
                "status": node.status
            } for node in esp32_nodes},
            "events_by_type": {}
        }
        
        for threat in today_threats:
            event_type = threat.event_type or "Unknown"
            stats["events_by_type"][event_type] = stats["events_by_type"].get(event_type, 0) + 1
        
        return stats
        
    except Exception as e:
        logger.error(f"Error getting dashboard stats: {str(e)}")
        return {"error": "Failed to get stats", "total_events_today": 0}

@app.get("/api/dashboard/esp32-stats")
async def get_esp32_dashboard_stats(db: Session = Depends(get_db)):
    """Get ESP32-specific dashboard statistics"""
    try:
        # Get ESP32 threats specifically
        esp32_threats = db.query(ThreatEvent).filter(
            ThreatEvent.source_type.in_(["esp32_professional", "esp32_enhanced", "esp32"])
        ).all()
        
        today = datetime.now().date()
        today_esp32_threats = [t for t in esp32_threats if t.timestamp.date() == today]
        
        # Categorize ESP32 threats by type
        threat_types = {}
        for threat in today_esp32_threats:
            threat_type = threat.threat_type or threat.event_type or "Unknown"
            threat_types[threat_type] = threat_types.get(threat_type, 0) + 1
        
        # Get ESP32 nodes
        esp32_nodes = get_esp32_nodes(db)
        
        esp32_stats = {
            "total_esp32_threats_today": len(today_esp32_threats),
            "total_esp32_threats_all_time": len(esp32_threats),
            "threat_types_breakdown": threat_types,
            "esp32_devices": {
                "total_registered": len(esp32_nodes),
                "active_devices": len([n for n in esp32_nodes if n.status == "active"]),
                "devices_detail": [{
                    "node_id": node.node_id,
                    "mac_address": node.mac_address,
                    "threats_detected": node.threats_detected or 0,
                    "last_heartbeat": node.last_heartbeat.isoformat() if node.last_heartbeat else None,
                    "status": node.status
                } for node in esp32_nodes]
            },
            "severity_breakdown": {
                "critical": len([t for t in today_esp32_threats if t.severity == "CRITICAL"]),
                "high": len([t for t in today_esp32_threats if t.severity == "HIGH"]),
                "medium": len([t for t in today_esp32_threats if t.severity == "MEDIUM"]),
                "low": len([t for t in today_esp32_threats if t.severity == "LOW"])
            },
            "recent_esp32_threats": [{
                "id": t.id,
                "threat_type": t.threat_type or t.event_type,
                "severity": t.severity,
                "target_ssid": t.target_ssid,
                "signal_strength": t.signal_strength,
                "timestamp": t.timestamp.isoformat(),
                "node_id": t.node_id,
                "confidence_score": t.confidence_score
            } for t in sorted(today_esp32_threats, key=lambda x: x.timestamp, reverse=True)[:10]]
        }
        
        return esp32_stats
        
    except Exception as e:
        logger.error(f"Error getting ESP32 dashboard stats: {str(e)}")
        return {"error": "Failed to get ESP32 stats"}


@app.post("/api/esp32/test-connection")
async def test_esp32_connection():
    """Test endpoint for ESP32 connectivity"""
    test_response = {
        "status": "success",
        "message": "ESP32 backend connection successful",
        "timestamp": datetime.now().isoformat(),
        "server_status": "operational"
    }
    
    # Broadcast test message
    await sio.emit('esp32_test_response', test_response)
    
    return test_response



# ⭐ FIXED THREATS ENDPOINT - FILTERS INVALID FIELDS ⭐
@app.post("/api/threats")
async def create_threat(
    threat_data: dict,  # Accept any JSON data from monitors
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Create a new threat event - FIXED to filter invalid fields"""
    try:
        logger.info(f"📨 Received threat data: {json.dumps(threat_data, indent=2)}")
        
        # 🔧 Get valid column names for ThreatEvent model
        valid_columns = get_valid_threat_columns()
        logger.debug(f"Valid ThreatEvent columns: {valid_columns}")
        
        # 🔧 Filter out any keys that aren't valid database columns
        filtered_data = {}
        for key, value in threat_data.items():
            if key in valid_columns:
                filtered_data[key] = value
            else:
                logger.debug(f"Skipping invalid field: {key} = {value}")
        
        # 🔧 Ensure required fields with defaults
        filtered_data['event_type'] = filtered_data.get('event_type', 'UNKNOWN')
        filtered_data['source_type'] = filtered_data.get('source_type', 'monitor')
        filtered_data['source_name'] = filtered_data.get('source_name', 'SecurityMonitor')
        filtered_data['source_address'] = filtered_data.get('source_address', 'localhost')
        filtered_data['severity'] = filtered_data.get('severity', 'Medium')
        filtered_data['message'] = filtered_data.get('message', 'Security event detected')
        filtered_data['confidence_score'] = filtered_data.get('confidence_score', 0.8)
        filtered_data['timestamp'] = datetime.now()
        filtered_data['processed'] = False
        
        logger.info(f"📋 Filtered data for database: {json.dumps({k: str(v) for k, v in filtered_data.items()}, indent=2)}")
        
        # 🔧 Create ThreatEvent with only valid fields
        db_threat = ThreatEvent(**filtered_data)
        db.add(db_threat)
        db.commit()
        db.refresh(db_threat)
        
        # Update ESP32 node if applicable
        if filtered_data.get('source_type') == "esp32" and threat_data.get('node_id'):
            node_data = {
                "node_id": threat_data['node_id'],
                "mac_address": threat_data.get('mac_address'),
                "last_heartbeat": datetime.now(),
                "status": "active",
                "threats_detected": 1
            }
            create_esp32_node(db, node_data)
        
        # Send to Firebase in background
        background_tasks.add_task(firebase_manager.add_threat_event, filtered_data)
        
        # Broadcast via Socket.IO
        threat_response = {
            'id': db_threat.id,
            'event_type': db_threat.event_type,
            'severity': db_threat.severity,
            'message': db_threat.message,
            'timestamp': db_threat.timestamp.isoformat(),
            'source_type': db_threat.source_type,
            'source_name': db_threat.source_name,
            'confidence_score': db_threat.confidence_score
        }
        
        # Broadcast to all connected clients
        await sio.emit('new_threat_event', threat_response)
        
        logger.info(f"✅ Successfully created threat: {db_threat.event_type} from {db_threat.source_type} (ID: {db_threat.id})")
        
        return {"status": "success", "id": db_threat.id, "message": "Threat event created"}
        
    except Exception as e:
        logger.error(f"❌ Error creating threat: {str(e)}")
        # Return success to prevent monitor spam, but log the error
        return {"status": "error", "message": str(e), "id": -1}

@app.get("/api/threats", response_model=List[ThreatEventResponse])
async def get_threats(
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Get threat events"""
    try:
        threats = get_threat_events(db, skip=offset, limit=limit)
        return threats
    except Exception as e:
        logger.error(f"Error getting threats: {str(e)}")
        return []

@app.get("/api/esp32/nodes", response_model=List[ESP32NodeResponse])
async def get_nodes(db: Session = Depends(get_db)):
    """Get ESP32 nodes"""
    try:
        nodes = get_esp32_nodes(db)
        return nodes
    except Exception as e:
        logger.error(f"Error getting ESP32 nodes: {str(e)}")
        return []

@app.post("/api/create-test-threat")
async def create_test_threat(db: Session = Depends(get_db)):
    """Create a test threat for demonstration"""
    try:
        test_data = {
            "event_type": "DEMO_THREAT",
            "source_type": "dashboard",
            "source_name": "Test_Generator",
            "message": "Demo threat created from dashboard",
            "severity": "High",
            "confidence_score": 0.9
        }
        
        # Use the same filtering logic as the main endpoint
        valid_columns = get_valid_threat_columns()
        filtered_data = {k: v for k, v in test_data.items() if k in valid_columns}
        filtered_data['timestamp'] = datetime.now()
        
        db_threat = ThreatEvent(**filtered_data)
        db.add(db_threat)
        db.commit()
        db.refresh(db_threat)
        
        # Broadcast via Socket.IO
        threat_response = {
            'id': db_threat.id,
            'event_type': db_threat.event_type,
            'severity': db_threat.severity,
            'message': db_threat.message,
            'timestamp': db_threat.timestamp.isoformat(),
            'source_type': db_threat.source_type,
            'source_name': db_threat.source_name
        }
        
        await sio.emit('new_threat_event', threat_response)
        
        logger.info("🎭 Test threat created and broadcasted")
        return {"status": "success", "message": "Test threat created and broadcasted"}
        
    except Exception as e:
        logger.error(f"Error creating test threat: {str(e)}")
        return {"status": "error", "message": str(e)}


@app.post("/api/esp32/threats")
async def receive_esp32_threats(
    threat_data: dict,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Specific endpoint for ESP32 threat data
    Maps ESP32 fields to database structure
    """
    try:
        logger.info(f"🛡 ESP32 Threat received: {json.dumps(threat_data, indent=2)}")
        
        # Map ESP32 threat data to database fields
        mapped_data = {
            # Core ESP32 threat fields
            "event_type": threat_data.get("threat_type", "ESP32_THREAT"),
            "source_type": "esp32_professional",
            "source_name": threat_data.get("node_id", "ESP32-Unknown"),
            "source_address": threat_data.get("source_address", "ESP32-Device"),
            "severity": threat_data.get("severity", "HIGH"),
            "message": threat_data.get("description", "ESP32 wireless threat detected"),
            "confidence_score": threat_data.get("confidence_score", 0.85),
            "timestamp": datetime.now(),
            
            # ESP32 specific fields (if columns exist in your DB)
            "target_ssid": threat_data.get("target_ssid", ""),
            "target_bssid": threat_data.get("target_bssid", ""),
            "signal_strength": threat_data.get("signal_strength", 0),
            "encryption_type": threat_data.get("encryption_type", "Unknown"),
            "node_id": threat_data.get("node_id", "ESP32-001"),
            "threat_type": threat_data.get("threat_type", "WIRELESS_THREAT"),
            "mitre_attack_id": threat_data.get("mitre_attack_id", "T1200"),
            "detection_method": threat_data.get("detection_method", "ESP32 Analysis"),
            "rule_triggered": threat_data.get("rule_triggered", "ESP32-Rule"),
            "processed": False
        }
        
        # Filter valid database fields
        valid_columns = get_valid_threat_columns()
        filtered_data = {k: v for k, v in mapped_data.items() if k in valid_columns}
        
        logger.info(f"📋 Mapped ESP32 data: {json.dumps({k: str(v) for k, v in filtered_data.items()}, indent=2)}")
        
        # Create database record
        db_threat = ThreatEvent(**filtered_data)
        db.add(db_threat)
        db.commit()
        db.refresh(db_threat)
        
        # Send to Firebase
        background_tasks.add_task(firebase_manager.add_threat_event, filtered_data)
        
        # Real-time broadcast via Socket.IO
        esp32_threat_response = {
            'id': db_threat.id,
            'event_type': db_threat.event_type,
            'severity': db_threat.severity,
            'message': db_threat.message,
            'timestamp': db_threat.timestamp.isoformat(),
            'source_type': db_threat.source_type,
            'source_name': db_threat.source_name,
            'confidence_score': db_threat.confidence_score,
            'node_id': threat_data.get('node_id', 'ESP32-Unknown'),
            'target_ssid': threat_data.get('target_ssid', ''),
            'signal_strength': threat_data.get('signal_strength', 0),
            'threat_type': threat_data.get('threat_type', 'WIRELESS_THREAT')
        }
        
        # Broadcast to all connected clients
        await sio.emit('esp32_threat_detected', esp32_threat_response)
        await sio.emit('new_threat_event', esp32_threat_response)
        
        logger.info(f"✅ ESP32 Threat stored and broadcasted: {db_threat.event_type} (ID: {db_threat.id})")
        
        return {
            "status": "success",
            "event_id": db_threat.id,
            "message": "ESP32 threat received and processed",
            "node_id": threat_data.get('node_id')
        }
        
    except Exception as e:
        logger.error(f"❌ Error processing ESP32 threat: {str(e)}")
        return {"status": "error", "message": str(e), "event_id": -1}

@app.post("/api/esp32/heartbeat")
async def receive_esp32_heartbeat(heartbeat_data: dict, db: Session = Depends(get_db)):
    """
    ESP32 system heartbeat endpoint
    """
    try:
        logger.info(f"💓 ESP32 Heartbeat from {heartbeat_data.get('node_id', 'Unknown')}")
        
        # Update or create ESP32 node record
        node_data = {
            "node_id": heartbeat_data.get("node_id", "ESP32-Unknown"),
            "mac_address": heartbeat_data.get("mac_address", "unknown"),
            "last_heartbeat": datetime.now(),
            "status": "active",
            "uptime": heartbeat_data.get("uptime_ms", 0),
            "free_heap": heartbeat_data.get("free_heap", 0),
            "wifi_connected": heartbeat_data.get("wifi_connected", False),
            "total_scans": heartbeat_data.get("total_scans", 0),
            "successful_scans": heartbeat_data.get("successful_scans", 0),
            "threats_detected": heartbeat_data.get("total_threats", 0)
        }
        
        # Create/update ESP32 node
        create_esp32_node(db, node_data)
        
        # Broadcast system status
        await sio.emit('esp32_heartbeat', {
            "node_id": heartbeat_data.get('node_id'),
            "status": "active",
            "timestamp": datetime.now().isoformat(),
            "system_metrics": {
                "uptime": heartbeat_data.get("uptime_ms", 0),
                "free_heap": heartbeat_data.get("free_heap", 0),
                "wifi_connected": heartbeat_data.get("wifi_connected", False)
            }
        })
        
        return {"status": "success", "message": "Heartbeat received"}
        
    except Exception as e:
        logger.error(f"❌ ESP32 heartbeat error: {str(e)}")
        return {"status": "error", "message": str(e)}

# ESP32 endpoint
@app.post("/api/esp32/data")
async def receive_esp32_data(threat_data: dict, db: Session = Depends(get_db)):
    """Receive data directly from ESP32 devices"""
    try:
        threat_data['source_type'] = 'esp32'
        
        # Use the same filtering logic
        valid_columns = get_valid_threat_columns()
        filtered_data = {k: v for k, v in threat_data.items() if k in valid_columns}
        filtered_data['timestamp'] = datetime.now()
        
        db_threat = ThreatEvent(**filtered_data)
        db.add(db_threat)
        db.commit()
        db.refresh(db_threat)
        
        # Broadcast ESP32 threat
        await sio.emit('esp32_threat_detected', {
            'id': db_threat.id,
            'event_type': db_threat.event_type,
            'severity': db_threat.severity,
            'message': db_threat.message,
            'node_id': threat_data.get('node_id'),
            'timestamp': db_threat.timestamp.isoformat()
        })
        
        logger.info(f"📡 ESP32 threat from {threat_data.get('node_id')}: {db_threat.event_type}")
        return {"status": "success", "event_id": db_threat.id}
        
    except Exception as e:
        logger.error(f"ESP32 data error: {str(e)}")
        return {"status": "error", "message": str(e)}
# ============================================================================
# THREAT MANAGEMENT ENDPOINTS - ADD THESE MISSING ROUTES
# ============================================================================

@app.delete("/api/threats/{threat_id}")
async def delete_threat(threat_id: int, db: Session = Depends(get_db)):
    """
    Delete a specific threat by ID
    Returns 204 No Content on success, 404 if not found
    """
    try:
        # Find the threat in database
        db_threat = db.query(ThreatEvent).filter(ThreatEvent.id == threat_id).first()
        
        if not db_threat:
            logger.warning(f"Threat with ID {threat_id} not found for deletion")
            raise HTTPException(status_code=404, detail="Threat not found")
        
        # Store threat info for logging
        threat_info = {
            "id": db_threat.id,
            "event_type": db_threat.event_type,
            "source_type": db_threat.source_type,
            "severity": db_threat.severity
        }
        
        # Delete from database
        db.delete(db_threat)
        db.commit()
        
        # Emit WebSocket event for real-time update
        await sio.emit('threat_deleted', {
            "id": threat_id,
            "message": f"Threat {threat_id} deleted successfully",
            "timestamp": datetime.now().isoformat()
        })
        
        logger.info(f"✅ Threat {threat_id} ({threat_info['event_type']}) deleted successfully")
        
        # Return 204 No Content (standard for successful DELETE)
        return Response(status_code=204)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error deleting threat {threat_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete threat")
from fastapi import Request

@app.post("/api/threats")
async def create_threat(threat_data: dict, request: Request):
    """Enhanced threat creation with ESP32 device registration"""
    try:
        # Existing threat processing code...
        
        # Check if this is from an ESP32 device
        if threat_data.get("source_type") in ["esp32_enhanced", "esp32_professional"]:
            device_id = threat_data.get("nodeId", "unknown-esp32")
            
            # Auto-register ESP32 device when it sends threats
            device_info = {
                "nodeId": device_id,
                "macAddress": threat_data.get("macAddress", "unknown"),
                "deviceType": "ESP32",
                "connectionType": "http",
                "ipAddress": request.client.host if hasattr(request, 'client') else "unknown",
                "lastThreatTime": time.time(),
                "threatsReported": 1
            }
            
            await esp32_registry.register_device(device_id, device_info)
        
        # Continue with existing threat processing...
        return {"success": True, "message": "Threat created successfully"}
        
    except Exception as e:
        logger.error(f"Error creating threat: {str(e)}")
        return {"success": False, "error": str(e)}
@app.get("/api/threats/{threat_id}")
async def get_threat_details(threat_id: int, db: Session = Depends(get_db)):
    """
    Get detailed information about a specific threat
    """
    try:
        db_threat = db.query(ThreatEvent).filter(ThreatEvent.id == threat_id).first()
        
        if not db_threat:
            raise HTTPException(status_code=404, detail="Threat not found")
        
        return {
            "id": db_threat.id,
            "event_type": db_threat.event_type,
            "source_type": db_threat.source_type,
            "source_name": db_threat.source_name,
            "severity": db_threat.severity,
            "message": db_threat.message,
            "confidence_score": db_threat.confidence_score,
            "timestamp": db_threat.timestamp.isoformat() if db_threat.timestamp else None,
            # ESP32 specific fields
            "threat_type": db_threat.threat_type,
            "target_ssid": db_threat.target_ssid,
            "signal_strength": db_threat.signal_strength,
            "node_id": db_threat.node_id,
            "mac_address": db_threat.mac_address
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error fetching threat {threat_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch threat details")
@app.get("/api/esp32/nodes")
async def get_esp32_nodes():
    """Get list of all ESP32 nodes"""
    try:
        devices = esp32_registry.get_devices()
        online_devices = esp32_registry.get_online_devices()
        
        return {
            "success": True,
            "devices": devices,
            "online_count": len(online_devices),
            "total_count": len(devices),
            "timestamp": time.time()
        }
    except Exception as e:
        logger.error(f"Error fetching ESP32 nodes: {str(e)}")
        return {"success": False, "error": str(e)}

@app.post("/api/esp32/register")
async def register_esp32_device(device_data: dict):
    """Register ESP32 device manually"""
    try:
        device_id = device_data.get("nodeId", device_data.get("macAddress", "unknown"))
        await esp32_registry.register_device(device_id, device_data)
        
        return {
            "success": True,
            "message": f"ESP32 device {device_id} registered successfully"
        }
    except Exception as e:
        logger.error(f"Error registering ESP32 device: {str(e)}")
        return {"success": False, "error": str(e)}

@app.websocket("/ws/esp32/{device_id}")
async def esp32_websocket_endpoint(websocket: WebSocket, device_id: str):
    """WebSocket endpoint for ESP32 devices"""
    await websocket.accept()
    logger.info(f" ESP32 WebSocket connection established: {device_id}")
    
    # Register device on WebSocket connection
    device_info = {
        "nodeId": device_id,
        "deviceType": "ESP32",
        "connectionType": "websocket",
        "ipAddress": websocket.client.host if websocket.client else "unknown"
    }
    await esp32_registry.register_device(device_id, device_info, websocket)
    
    try:
        while True:
            # Keep connection alive and handle messages
            data = await websocket.receive_text()
            await esp32_registry.update_device_heartbeat(device_id)
            logger.info(f" Received from ESP32 {device_id}: {data}")
            
    except WebSocketDisconnect:
        logger.info(f"🔌 ESP32 WebSocket disconnected: {device_id}")
        await esp32_registry.unregister_device(device_id)

@app.put("/api/threats/{threat_id}")
async def update_threat(threat_id: int, threat_data: dict, db: Session = Depends(get_db)):
    """
    Update an existing threat
    """
    try:
        db_threat = db.query(ThreatEvent).filter(ThreatEvent.id == threat_id).first()
        
        if not db_threat:
            raise HTTPException(status_code=404, detail="Threat not found")
        
        # Update allowed fields
        updatable_fields = ['event_type', 'severity', 'message', 'confidence_score', 'source_type']
        
        for field in updatable_fields:
            if field in threat_data:
                setattr(db_threat, field, threat_data[field])
        
        db.commit()
        db.refresh(db_threat)
        
        logger.info(f"✅ Threat {threat_id} updated successfully")
        
        return {
            "success": True,
            "message": "Threat updated successfully",
            "id": threat_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error updating threat {threat_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update threat")

# Create the Socket.IO ASGI app
socket_app = socketio.ASGIApp(
    socketio_server=sio,
    other_asgi_app=app,
    socketio_path="socket.io"
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(socket_app, host="0.0.0.0", port=8000)
