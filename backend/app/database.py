"""
Database models and Firebase integration for IoT Security Guardian
Supports both Firebase Firestore and SQLite backends
Version 3.0 - Enhanced with Firebase Admin SDK
"""

import os
import logging
from datetime import datetime, timedelta
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Optional, List
import firebase_admin
from firebase_admin import credentials, firestore

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Define SQLAlchemy Base
Base = declarative_base()

# ============================================================================
# SQLAlchemy Models
# ============================================================================

class ThreatEvent(Base):
    """SQLAlchemy model for threat events"""
    __tablename__ = 'threatevents'
    
    # Primary fields
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String, nullable=False)
    source_type = Column(String, default='legacy')
    source_name = Column(String, nullable=True)
    source_address = Column(String, nullable=True)
    destination_ip = Column(String, nullable=True)
    severity = Column(String, default='Medium')
    message = Column(Text, nullable=True)
    confidence_score = Column(Float, default=0.5)
    timestamp = Column(DateTime, default=datetime.utcnow)
    processed = Column(Boolean, default=False)
    
    # ESP32 specific fields
    threat_type = Column(String, nullable=True)
    target_ssid = Column(String, nullable=True)
    target_bssid = Column(String, nullable=True)
    signal_strength = Column(Integer, nullable=True)
    detection_rule = Column(String, nullable=True)
    node_id = Column(String, nullable=True)
    mac_address = Column(String, nullable=True)

class ESP32Node(Base):
    """SQLAlchemy model for ESP32 nodes"""
    __tablename__ = 'esp32nodes'
    
    id = Column(Integer, primary_key=True, index=True)
    node_id = Column(String, unique=True, index=True, nullable=False)
    mac_address = Column(String, unique=True, nullable=False)
    ip_address = Column(String, nullable=True)
    last_heartbeat = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default='active')
    threats_detected = Column(Integer, default=0)
    uptime_seconds = Column(Integer, default=0)

# ============================================================================
# Database Setup
# ============================================================================

# Database configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./iot_security.db')
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False}  # Only needed for SQLite
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
Base.metadata.create_all(bind=engine)

def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ============================================================================
# Firebase Integration Manager
# ============================================================================

class FirebaseManager:
    """Firebase Firestore integration manager"""
    
    def __init__(self):
        self.connected = False
        self.db = None
        self.credential_path = 'firebase_credentials.json'  # Update this path if needed
        
    def initialize(self):
        """Initialize Firebase with service account credentials"""
        try:
            # Check if Firebase is already initialized
            if firebase_admin._apps:
                logger.info("🔥 Firebase already initialized")
                self.db = firestore.client()
                self.connected = True
                return
            
            # Initialize with service account credentials
            if os.path.exists(self.credential_path):
                cred = credentials.Certificate(self.credential_path)
                firebase_admin.initialize_app(cred)
                self.db = firestore.client()
                self.connected = True
                logger.info("🔥 Firebase initialized with service account credentials")
            else:
                logger.warning(f"⚠️  Firebase credentials not found at {self.credential_path}")
                logger.info("🔥 Firebase Manager initialized (mock mode)")
                self.connected = False
                
        except Exception as e:
            logger.error(f"❌ Firebase initialization failed: {str(e)}")
            logger.info("🔥 Firebase Manager initialized (mock mode)")
            self.connected = False
    
    def add_threat_event(self, threat_data: dict):
        """Add threat event to Firestore"""
        if not self.connected:
            logger.info("📊 Mock Firebase: Added threat event (offline mode)")
            return
            
        try:
            # Prepare data for Firestore
            firestore_data = {
                'event_type': threat_data.get('event_type'),
                'source_type': threat_data.get('source_type'),
                'source_name': threat_data.get('source_name'),
                'source_address': threat_data.get('source_address'),
                'destination_ip': threat_data.get('destination_ip'),
                'severity': threat_data.get('severity'),
                'message': threat_data.get('message'),
                'confidence_score': threat_data.get('confidence_score'),
                'timestamp': firestore.SERVER_TIMESTAMP,
                'processed': threat_data.get('processed', False),
                
                # Additional metadata
                'created_at': datetime.now().isoformat(),
                'project_source': 'iot_security_guardian',
                'version': '3.0.0'
            }
            
            # Add to Firestore
            doc_ref = self.db.collection('threat_events').add(firestore_data)
            logger.info(f"✅ Firebase: Added threat event to Firestore: {doc_ref[1].id}")
            
        except Exception as e:
            logger.error(f"❌ Firebase error adding threat: {str(e)}")
    
    def get_threat_events(self, limit: int = 50):
        """Retrieve threat events from Firestore"""
        if not self.connected:
            logger.info("📊 Mock Firebase: Retrieved threat events (offline mode)")
            return []
            
        try:
            # Query Firestore
            threats_ref = self.db.collection('threat_events')
            query = threats_ref.order_by('timestamp', direction=firestore.Query.DESCENDING).limit(limit)
            docs = query.stream()
            
            threats = []
            for doc in docs:
                threat_data = doc.to_dict()
                threat_data['id'] = doc.id
                threats.append(threat_data)
            
            logger.info(f"✅ Firebase: Retrieved {len(threats)} threat events")
            return threats
            
        except Exception as e:
            logger.error(f"❌ Firebase error retrieving threats: {str(e)}")
            return []
    
    def add_esp32_node(self, node_data: dict):
        """Add/Update ESP32 node information"""
        if not self.connected:
            logger.info("📊 Mock Firebase: Added ESP32 node (offline mode)")
            return
            
        try:
            # Use node_id as document ID
            node_id = node_data.get('node_id', 'unknown')
            
            firestore_data = {
                'node_id': node_id,
                'mac_address': node_data.get('mac_address'),
                'ip_address': node_data.get('ip_address'),
                'last_heartbeat': firestore.SERVER_TIMESTAMP,
                'status': node_data.get('status', 'active'),
                'threats_detected': node_data.get('threats_detected', 0),
                'uptime_seconds': node_data.get('uptime_seconds', 0),
                'updated_at': datetime.now().isoformat()
            }
            
            # Use set with merge to update existing or create new
            self.db.collection('esp32_nodes').document(node_id).set(firestore_data, merge=True)
            logger.info(f"✅ Firebase: Updated ESP32 node: {node_id}")
            
        except Exception as e:
            logger.error(f"❌ Firebase error updating ESP32 node: {str(e)}")

# Global Firebase manager instance
firebase_manager = FirebaseManager()

# ============================================================================
# Database Helper Functions
# ============================================================================

def create_threat_event(db: Session, threat_data: dict) -> ThreatEvent:
    """Create a new threat event in the database"""
    db_threat = ThreatEvent(**threat_data)
    db.add(db_threat)
    db.commit()
    db.refresh(db_threat)
    return db_threat

def get_threat_events(db: Session, skip: int = 0, limit: int = 50) -> List[ThreatEvent]:
    """Get threat events from database"""
    return db.query(ThreatEvent).offset(skip).limit(limit).all()

def create_esp32_node(db: Session, node_data: dict) -> ESP32Node:
    """Create or update ESP32 node in database"""
    existing_node = db.query(ESP32Node).filter(ESP32Node.node_id == node_data.get('node_id')).first()
    
    if existing_node:
        # Update existing node
        for key, value in node_data.items():
            setattr(existing_node, key, value)
        db.commit()
        db.refresh(existing_node)
        return existing_node
    else:
        # Create new node
        db_node = ESP32Node(**node_data)
        db.add(db_node)
        db.commit()
        db.refresh(db_node)
        return db_node

def get_esp32_nodes(db: Session) -> List[ESP32Node]:
    """Get all ESP32 nodes from database"""
    return db.query(ESP32Node).all()

# ============================================================================
# Initialization
# ============================================================================

logger.info("✅ Database module loaded successfully")

# Additional utility functions for advanced queries
def get_threat_events_by_type(db: Session, event_type: str, limit: int = 50) -> List[ThreatEvent]:
    """Get threat events filtered by type"""
    return db.query(ThreatEvent).filter(ThreatEvent.event_type == event_type).limit(limit).all()

def get_recent_threat_events(db: Session, hours: int = 24, limit: int = 100) -> List[ThreatEvent]:
    """Get recent threat events within specified hours"""
    since = datetime.utcnow() - timedelta(hours=hours)
    return db.query(ThreatEvent).filter(ThreatEvent.timestamp >= since).limit(limit).all()

def get_threat_stats(db: Session) -> dict:
    """Get basic threat statistics"""
    total_threats = db.query(ThreatEvent).count()
    today_threats = db.query(ThreatEvent).filter(
        ThreatEvent.timestamp >= datetime.utcnow().date()
    ).count()
    
    return {
        'total_threats': total_threats,
        'today_threats': today_threats,
        'esp32_nodes': db.query(ESP32Node).count()
    }
