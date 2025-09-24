# IoT Security Mesh Guardian 🛡️

Enterprise-grade IoT Security Monitoring Platform with ESP32 integration, real-time threat detection, and modern web dashboard.

## 🏗️ Architecture

This project uses a modern, enterprise-ready technology stack:

- **React.js** - Component-based frontend framework for dynamic user interfaces
- **TailwindCSS** - Utility-first CSS framework for responsive and professional styling  
- **Chart.js** - Advanced data visualization library for network performance trends
- **Python FastAPI** - High-performance backend framework for REST API development
- **WebSocket Protocol** - Real-time bidirectional communication for live data streaming
- **ESP32 Microcontroller** - IoT hardware platform for sensor data collection and Wi-Fi monitoring
- **Firebase** - Robust database system for device management and data storage

## 🚀 Features

### 🔍 Advanced Threat Detection
- **ESP32 Network Monitoring** - Real-time WiFi threat analysis
- **USB Device Monitoring** - Detect unauthorized USB insertions
- **Failed Login Monitoring** - Track authentication attempts
- **Malicious IP Detection** - Monitor connections to known threat sources
- **Deauthentication Attack Detection** - Monitor mode packet analysis
- **Rogue Access Point Detection** - MAC OUI analysis and signal strength anomalies

### 📊 Real-Time Dashboard
- **Live Threat Feeds** - WebSocket-powered real-time updates
- **Interactive Charts** - Threat distribution and trend analysis  
- **ESP32 Node Management** - Monitor multiple ESP32 devices
- **System Health Monitoring** - Resource usage and connectivity status
- **Professional UI** - Responsive design with TailwindCSS

### 🌐 Backend Integration
- **FastAPI REST API** - High-performance asynchronous backend
- **Firebase Database** - Scalable cloud database with real-time sync
- **WebSocket Manager** - Real-time bidirectional communication
- **Health Monitoring** - System status and performance metrics

## 📁 Project Structure

```
iot-security-guardian/
├── backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── database.py     # Firebase integration
│   │   ├── models.py       # Pydantic data models
│   │   └── websocket_manager.py
│   ├── monitors/           # Security monitoring scripts
│   │   ├── usb_monitor.py
│   │   ├── failed_login_monitor.py
│   │   └── malicious_ip_monitor.py
│   ├── main.py            # FastAPI application
│   └── requirements.txt
├── frontend/              # React.js Frontend  
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── hooks/         # Custom React hooks
│   │   └── services/      # API services
│   ├── package.json
│   └── tailwind.config.js
├── esp32/                 # ESP32 Firmware
│   └── main.cpp          # Arduino IDE compatible
├── firebase/              # Firebase configuration
│   └── serviceAccountKey.json
└── docs/                  # Documentation
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- Arduino IDE (for ESP32)
- Firebase Project (optional, runs in mock mode)

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup  
```bash
cd frontend
npm install
npm start
```

### ESP32 Setup
1. Open `esp32/main.cpp` in Arduino IDE
2. Install ESP32 board support: `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
3. Install libraries: ArduinoJson, WiFi, WebServer, HTTPClient
4. Update WiFi credentials and FastAPI server IP
5. Upload to ESP32-D0WD-V3

### Quick Start (All Services)
```bash
# Install all dependencies
npm run install

# Start backend and frontend simultaneously  
npm run dev

# Start monitoring processes (separate terminal)
npm run monitors
```

## 🔧 Configuration

### Environment Variables (.env)
```env
# FastAPI Configuration
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000

# Firebase Configuration  
FIREBASE_PROJECT_ID=iot-security-guardian
GOOGLE_APPLICATION_CREDENTIALS=firebase/serviceAccountKey.json

# React Configuration
REACT_APP_API_URL=http://localhost:8000
REACT_APP_WS_URL=ws://localhost:8000
```

### ESP32 Configuration
Update in `esp32/main.cpp`:
```cpp
const char* WIFI_SSID = "YourWiFiName";
const char* WIFI_PASSWORD = "YourWiFiPassword";  
const char* FASTAPI_SERVER = "http://YOUR_IP:8000";
```

## 📱 Usage

### Web Dashboard
- Access at: `http://localhost:8000`
- Real-time threat monitoring
- ESP32 node management
- System analytics and reporting

### ESP32 Web Interface
- Connect to ESP32 hotspot: `ESP32_Security_Guardian`
- Access at: `http://192.168.4.1`
- Manual threat testing and system status

### API Endpoints
- `GET /api/dashboard/stats` - Dashboard statistics
- `GET /api/threats` - Recent threats
- `POST /api/threats` - Create threat event
- `GET /api/esp32/nodes` - ESP32 node status
- `GET /api/health` - System health check

### WebSocket Events
- `new_threat_event` - New threat detected
- `esp32_status_update` - ESP32 node status change
- `stats_update` - Dashboard statistics update

## 🧪 Testing

### Create Test Threats
```bash
# Via API
curl -X POST http://localhost:8000/api/threats \
  -H "Content-Type: application/json" \
  -d '{"event_type":"TEST_THREAT","source_type":"legacy","message":"Test threat"}'

# Via ESP32 Serial Monitor
scan    # Perform network scan
demo    # Generate demo threat  
status  # Show system status
```

### Monitor Logs
```bash
# Backend logs
tail -f backend/logs/app.log

# Monitoring system logs  
tail -f backend/monitoring_system.log
```

## 🔒 Security Features

### ESP32 Threat Detection
- **Open Network Detection** - Identify unencrypted WiFi networks
- **Suspicious SSID Analysis** - Detect potentially malicious hotspots
- **Signal Strength Anomalies** - Identify possible rogue access points
- **Timing Attack Detection** - Analyze beacon frame intervals
- **Encryption Weakness Analysis** - Detect WEP and weak security protocols

### System Monitoring
- **USB Device Tracking** - Monitor unauthorized device connections
- **Network Connection Analysis** - Detect connections to malicious IPs
- **Authentication Monitoring** - Track failed login attempts
- **Real-time Alerting** - Instant notifications via WebSocket

## 📊 Dashboard Features

### Statistics Cards
- Total events today
- ESP32 threat count  
- Failed login attempts
- System health percentage

### Interactive Charts
- Threat distribution (doughnut chart)
- Trend analysis (line charts)
- Source breakdown (bar charts)

### Real-time Updates
- Live threat feed
- WebSocket status indicator
- Auto-refreshing statistics
- Toast notifications

## 🔧 Development

### Adding New Threat Types
1. Update `models.py` with new threat model
2. Add detection logic in monitoring scripts
3. Update frontend components for visualization
4. Test with API endpoints

### Custom ESP32 Detection Rules
```cpp
// Add to analyzeNetworkThreat() function
if (customCondition) {
    threatType = "CUSTOM_THREAT";
    severity = "High";
    message = "Custom threat detected";
    confidence = 85;
}
```

## 🐛 Troubleshooting

### Common Issues

**Backend Connection Failed**
```bash
# Check if FastAPI is running
curl http://localhost:8000/api/health

# Check logs
tail -f backend/logs/app.log
```

**ESP32 Not Connecting**
- Verify WiFi credentials
- Check FastAPI server IP address
- Ensure ESP32 and server are on same network
- Monitor ESP32 serial output

**Frontend Not Loading**
```bash
# Rebuild frontend
cd frontend && npm run build

# Check proxy configuration in package.json
"proxy": "http://localhost:8000"
```

**Firebase Connection Issues**
- Verify serviceAccountKey.json exists
- Check Firebase project configuration  
- System runs in mock mode without Firebase

## 📝 License

MIT License - see LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check documentation in `/docs`
- Review logs for debugging information

---

**IoT Security Mesh Guardian** - Enterprise-grade security monitoring for the modern connected world. 🛡️🌐
