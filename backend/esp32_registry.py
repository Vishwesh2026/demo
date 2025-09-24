# esp32_registry.py
import json
import time
from typing import Dict, Optional
from fastapi import WebSocket

class ESP32Registry:
    def __init__(self):
        self.devices: Dict[str, dict] = {}
        self.websockets: Dict[str, WebSocket] = {}
    
    async def register_device(self, device_id: str, device_info: dict, websocket: Optional[WebSocket] = None):
        """Register an ESP32 device"""
        self.devices[device_id] = {
            **device_info,
            "last_seen": time.time(),
            "status": "online",
            "connected_at": time.time()
        }
        
        if websocket:
            self.websockets[device_id] = websocket
        
        print(f"🔗 ESP32 device registered: {device_id}")
        await self.broadcast_device_update()
    
    async def unregister_device(self, device_id: str):
        """Remove ESP32 device from registry"""
        if device_id in self.devices:
            self.devices[device_id]["status"] = "offline"
            self.devices[device_id]["disconnected_at"] = time.time()
            
        if device_id in self.websockets:
            del self.websockets[device_id]
            
        print(f"🔌 ESP32 device disconnected: {device_id}")
        await self.broadcast_device_update()
    
    def get_devices(self):
        """Get all registered ESP32 devices"""
        return list(self.devices.values())
    
    def get_online_devices(self):
        """Get only online ESP32 devices"""
        return [device for device in self.devices.values() if device["status"] == "online"]
    
    async def update_device_heartbeat(self, device_id: str):
        """Update device last seen timestamp"""
        if device_id in self.devices:
            self.devices[device_id]["last_seen"] = time.time()
    
    async def broadcast_device_update(self):
        """Broadcast device list update to all connected clients"""
        from main import socket_manager  # Import your socket manager
        
        device_list = self.get_devices()
        message = {
            "type": "esp32_nodes_update",
            "devices": device_list,
            "online_count": len(self.get_online_devices()),
            "total_count": len(device_list)
        }
        
        await socket_manager.emit("esp32_nodes_update", message)

# Global registry instance
esp32_registry = ESP32Registry()