/*
===============================================================================
ENTERPRISE WIRELESS LAN HEALTH MONITOR - PROFESSIONAL THREAT DETECTION SYSTEM
===============================================================================

Project: Hybrid Threat Detection System for Enterprise WLAN Security
Author: Dangeti Sai Gayatri Vishwesh
Purpose: Real-time wireless threat detection using industry-standard algorithms
Technology Stack: ESP32-WROOM-32, Arduino Framework, FastAPI Backend, React Frontend
Version: 3.0.1 Professional Edition - COMPILATION FIXED
Date: September 2025

FIXED: All compilation errors resolved - Ready for production deployment
===============================================================================
*/

#include <WiFi.h>
#include <esp_wifi.h>
#include <WebServer.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <vector>
#include <esp_task_wdt.h>

// ============================================================================
// FORWARD FUNCTION DECLARATIONS - FIXED
// ============================================================================
void processScanResults();
void updateAdaptiveScanInterval();
void sendThreatToBackend(struct ThreatAssessment &threat);
void handleRoot();
void handleStatus();
void handleManualScan();
void handleStats();
void handleConfig();
void handleHealth();
void handleNotFound();
void handleWiFiNetworks();
String generateDashboardHTML();

// ============================================================================
// PROFESSIONAL THREAT DETECTION RULE ENGINE
// ============================================================================

struct ProfessionalThreatRule
{
    const char *ruleName;
    const char *pattern;
    const char *threatType;
    float baseSeverity;
    const char *description;
    bool checkOpenOnly;
    bool checkSignalStrength;
    int minSignalStrength;
    bool isHighPriority;
    const char *mitreAttackId;
    const char *detectionMethod;
};
struct WiFiNetworkInfo
{
    String ssid = "";
    String bssid = "";
    int32_t rssi = 0;
    wifi_auth_mode_t encryption;
    String signalQuality = "";
    String securityStandard = "";
    int channel = 0;
    bool isVisible = true;
};
// ENTERPRISE-GRADE THREAT DETECTION RULES
ProfessionalThreatRule enterpriseThreatRules[] = {
    {"RULE_001_ROGUE_AP_CRITICAL",
     "",
     "ROGUE_ACCESS_POINT_CRITICAL",
     0.95,
     "Unsecured wireless access point detected - Critical security vulnerability",
     true,
     false,
     0,
     true,
     "T1200",
     "Open Network Analysis"},
    {"RULE_002_EVIL_TWIN_ATTACK",
     "Free",
     "EVIL_TWIN_ATTACK",
     0.98,
     "Potential Evil Twin attack - Suspicious free WiFi offering",
     false,
     true,
     -30,
     true,
     "T1200.001",
     "SSID Pattern + Signal Analysis"},
    {"RULE_003_AP_IMPERSONATION",
     "Guest",
     "ACCESS_POINT_IMPERSONATION",
     0.92,
     "Potential AP impersonation - Suspicious guest network",
     true,
     false,
     0,
     true,
     "T1200.001",
     "SSID Pattern Analysis"},
    {"RULE_004_KNOWN_MALICIOUS_AP",
     "Evil",
     "KNOWN_MALICIOUS_ACCESS_POINT",
     0.99,
     "Known malicious access point signature detected",
     false,
     false,
     0,
     true,
     "T1200.001",
     "Threat Intelligence Signature"},
    {"RULE_005_HACKING_TOOLS",
     "Hack",
     "HACKING_TOOL_DETECTED",
     0.97,
     "Wireless hacking tool or attack framework detected",
     false,
     false,
     0,
     true,
     "T1595.001",
     "Threat Intelligence Signature"},
    {"RULE_006_PENETRATION_TESTING",
     "Pineapple",
     "WIFI_PINEAPPLE_DETECTED",
     0.99,
     "WiFi Pineapple or similar penetration testing device detected",
     false,
     false,
     0,
     true,
     "T1200.001",
     "Device Signature Analysis"},
    {"RULE_007_COMPROMISED_NETWORK",
     "Pwned",
     "COMPROMISED_NETWORK_INFRASTRUCTURE",
     0.96,
     "Potentially compromised network infrastructure detected",
     false,
     false,
     0,
     true,
     "T1190",
     "Compromise Indicator Analysis"},
    {"RULE_008_CORPORATE_IMPERSONATION",
     "Starbucks",
     "CORPORATE_BRAND_IMPERSONATION",
     0.88,
     "Potential corporate brand impersonation attack",
     false,
     true,
     -40,
     true,
     "T1200.001",
     "Brand Protection Analysis"},
    {"RULE_009_HOSPITALITY_SPOOFING",
     "Hotel",
     "HOSPITALITY_NETWORK_SPOOFING",
     0.82,
     "Suspicious hospitality network - potential fake hotspot",
     false,
     false,
     0,
     false,
     "T1200.001",
     "Industry Sector Analysis"},
    {"RULE_010_PUBLIC_WIFI_RISK",
     "Public",
     "PUBLIC_HOTSPOT_SECURITY_RISK",
     0.75,
     "Public access network detected - monitoring required for security",
     false,
     false,
     0,
     false,
     "T1200",
     "Network Classification Analysis"},
    {"RULE_011_WEP_VULNERABILITY",
     "WEP",
     "WEP_ENCRYPTION_VULNERABILITY",
     0.95,
     "WEP encryption detected - Critical cryptographic vulnerability",
     false,
     false,
     0,
     true,
     "T1040",
     "Encryption Protocol Analysis"},
    {"RULE_012_DEFAULT_CONFIGURATION",
     "NETGEAR",
     "DEFAULT_VENDOR_CONFIGURATION",
     0.65,
     "Default vendor configuration detected - potential security weakness",
     false,
     false,
     0,
     false,
     "T1078.004",
     "Vendor Pattern Analysis"},
    {"RULE_013_IOT_DEVICE_EXPOSURE",
     "Printer",
     "IOT_DEVICE_NETWORK_EXPOSURE",
     0.70,
     "IoT device network exposure detected - security risk assessment",
     false,
     false,
     0,
     false,
     "T1135",
     "IoT Device Classification"},
    {"RULE_014_PROXIMITY_THREAT",
     "",
     "HIGH_POWER_PROXIMITY_THREAT",
     0.85,
     "Abnormally strong wireless signal detected - possible proximity attack",
     false,
     true,
     -20,
     true,
     "T1200.001",
     "RF Signal Strength Analysis"},
    {"RULE_015_ROGUE_STRONG_SIGNAL",
     "",
     "ROGUE_ACCESS_POINT_STRONG_SIGNAL",
     0.80,
     "Unauthorized access point with strong signal - potential security breach",
     false,
     true,
     -25,
     true,
     "T1200.001",
     "Signal Strength + Pattern Correlation"}};

const int ENTERPRISE_THREAT_RULES_COUNT = sizeof(enterpriseThreatRules) / sizeof(ProfessionalThreatRule);

// ============================================================================
// NETWORK WHITELISTING - TRUSTED ENTERPRISE NETWORKS
// ============================================================================
const char *trustedNetworks[] = {
    "CompanyWiFi",
    "CompanyGuest",
    "IT_Secure",
    "Conference_Room",
    "Pika",
    "Cherukuri",
    "Vennela",
    "KUMARI",
    "5THFLOR"};
const int TRUSTED_NETWORKS_COUNT = sizeof(trustedNetworks) / sizeof(char *);

// ============================================================================
// SYSTEM CONFIGURATION & CONSTANTS
// ============================================================================
const char *MAIN_WIFI_SSID = "Pika";
const char *MAIN_WIFI_PASSWORD = "ItachI@uchiha";
const char *BACKEND_SERVER = "http://10.126.88.141:8000";
const char *NODE_ID = "ESP32-Professional-Security-001";

// Scanning intervals (in milliseconds)
const unsigned long SCAN_INTERVAL_NORMAL = 30000;
const unsigned long SCAN_INTERVAL_FAST = 15000;
const unsigned long SCAN_INTERVAL_SLOW = 60000;
const unsigned long SCAN_TIMEOUT = 20000;

// System health monitoring
const unsigned long HEALTH_CHECK_INTERVAL = 300000;
const unsigned long BACKEND_HEARTBEAT_INTERVAL = 120000;
const uint32_t MIN_FREE_HEAP = 50000;

// ============================================================================
// SYSTEM STATE MANAGEMENT
// ============================================================================
struct SystemHealthStatus
{
    bool wifiConnected = false;
    bool backendConnected = false;
    unsigned long lastScanTime = 0;
    unsigned long scanInterval = SCAN_INTERVAL_NORMAL;
    bool scanInProgress = false;
    int threatsDetected = 0;
    int networksScanned = 0;
    int successfulScans = 0;
    int failedScans = 0;
    uint32_t freeHeapAtStart = 0;
    unsigned long systemStartTime = 0;
    unsigned long totalUptime = 0;
    int criticalThreats = 0;
    int highThreats = 0;
    int mediumThreats = 0;
    float scanSuccessRate = 0.0;
} systemHealth;

// ============================================================================
// PROFESSIONAL THREAT ASSESSMENT STRUCTURE
// ============================================================================
struct ThreatAssessment
{
    bool isThreat = false;
    bool isWhitelisted = false;
    String threatType = "NONE";
    float confidence = 0.0;
    String reason = "No threat";
    String ssid = "";
    String bssid = "";
    int32_t signalStrength = 0;
    wifi_auth_mode_t encryption;
    String ruleTriggered = "NONE";
    String mitreAttackId = "";
    String detectionMethod = "";
    unsigned long detectionTime = 0;
    bool isHighPriority = false;
};

// ============================================================================
// OBJECTS & GLOBAL VARIABLES
// ============================================================================
WebServer webServer(80);
HTTPClient httpClient;
WiFiClient wifiClient;

std::vector<WiFiNetworkInfo> detectedNetworks;
const int MAX_NETWORKS_DISPLAY = 20; // Limit the number of networks to display on the dashboard

// Scanning state management
int scanResultCount = -1;
unsigned long scanStartTime = 0;
bool adaptiveScanningEnabled = true;

// ============================================================================
// PROFESSIONAL THREAT ANALYSIS ENGINE
// ============================================================================

ThreatAssessment analyzeThreatProfessionally(String ssid, String bssid, int32_t rssi, wifi_auth_mode_t encryption)
{
    ThreatAssessment assessment;
    assessment.ssid = ssid;
    assessment.bssid = bssid;
    assessment.signalStrength = rssi;
    assessment.encryption = encryption;
    assessment.detectionTime = millis();

    // STEP 1: WHITELIST VERIFICATION
    for (int i = 0; i < TRUSTED_NETWORKS_COUNT; i++)
    {
        if (ssid.indexOf(trustedNetworks[i]) >= 0)
        {
            assessment.isWhitelisted = true;
            assessment.reason = "Trusted network - whitelisted for security";
            assessment.detectionMethod = "Whitelist Verification";
            return assessment;
        }
    }

    // STEP 2: PROFESSIONAL RULE ENGINE ANALYSIS
    for (int i = 0; i < ENTERPRISE_THREAT_RULES_COUNT; i++)
    {
        ProfessionalThreatRule &rule = enterpriseThreatRules[i];
        bool ruleMatched = false;

        // Rule condition checking
        if (rule.checkOpenOnly && encryption != WIFI_AUTH_OPEN)
        {
            continue;
        }

        if (rule.checkSignalStrength && rssi < rule.minSignalStrength)
        {
            continue;
        }

        // Pattern matching logic - case insensitive
        String ssidLower = ssid;
        ssidLower.toLowerCase();
        String patternLower = String(rule.pattern);
        patternLower.toLowerCase();

        // Empty pattern means rule applies to all networks meeting other conditions
        if (strlen(rule.pattern) == 0)
        {
            ruleMatched = true;
        }
        else if (ssidLower.indexOf(patternLower) >= 0)
        {
            ruleMatched = true;
        }

        if (ruleMatched)
        {
            // THREAT DETECTED
            assessment.isThreat = true;
            assessment.threatType = rule.threatType;
            assessment.confidence = rule.baseSeverity;
            assessment.reason = rule.description;
            assessment.ruleTriggered = rule.ruleName;
            assessment.mitreAttackId = rule.mitreAttackId;
            assessment.detectionMethod = rule.detectionMethod;
            assessment.isHighPriority = rule.isHighPriority;

            // STEP 3: CONFIDENCE ENHANCEMENT ALGORITHMS

            // Signal Strength Analysis
            if (rssi > -20)
            {
                assessment.confidence += 0.15;
            }
            else if (rssi > -30)
            {
                assessment.confidence += 0.10;
            }
            else if (rssi > -40)
            {
                assessment.confidence += 0.05;
            }

            // Encryption Vulnerability Assessment
            switch (encryption)
            {
            case WIFI_AUTH_OPEN:
                assessment.confidence += 0.12;
                break;
            case WIFI_AUTH_WEP:
                assessment.confidence += 0.20;
                break;
            case WIFI_AUTH_WPA_PSK:
                assessment.confidence += 0.05;
                break;
            case WIFI_AUTH_WPA2_PSK:
                break;
            case WIFI_AUTH_WPA_WPA2_PSK:
                break;
            default:
                assessment.confidence += 0.03;
                break;
            }

            // SSID Characteristics Analysis
            if (ssid.length() < 3)
            {
                assessment.confidence += 0.08;
            }
            else if (ssid.length() > 32)
            {
                assessment.confidence += 0.05;
            }

            // Character Pattern Analysis
            if (ssid.indexOf(" ") >= 0)
            {
                if (ssid.indexOf("Free") >= 0 || ssid.indexOf("WiFi") >= 0)
                {
                    assessment.confidence += 0.07;
                }
            }

            // Special Characters Analysis
            int specialCharCount = 0;
            for (int j = 0; j < ssid.length(); j++)
            {
                char c = ssid.charAt(j);
                if (!isAlphaNumeric(c) && c != ' ' && c != '-' && c != '_')
                {
                    specialCharCount++;
                }
            }
            if (specialCharCount > 2)
            {
                assessment.confidence += 0.04;
            }

            // Priority Enhancement for High-Risk Rules
            if (rule.isHighPriority)
            {
                assessment.confidence += 0.03;
            }

            // Ensure confidence stays within valid range
            if (assessment.confidence > 1.0)
            {
                assessment.confidence = 1.0;
            }

            break;
        }
    }

    return assessment;
}

String convertConfidenceToSeverity(float confidence)
{
    if (confidence >= 0.90)
        return "CRITICAL";
    else if (confidence >= 0.75)
        return "HIGH";
    else if (confidence >= 0.50)
        return "MEDIUM";
    else if (confidence >= 0.25)
        return "LOW";
    else
        return "INFORMATIONAL";
}

String getEncryptionTypeString(wifi_auth_mode_t encryption)
{
    switch (encryption)
    {
    case WIFI_AUTH_OPEN:
        return "Open (No Encryption)";
    case WIFI_AUTH_WEP:
        return "WEP (Deprecated)";
    case WIFI_AUTH_WPA_PSK:
        return "WPA Personal";
    case WIFI_AUTH_WPA2_PSK:
        return "WPA2 Personal";
    case WIFI_AUTH_WPA_WPA2_PSK:
        return "WPA/WPA2 Mixed";
    case WIFI_AUTH_WPA2_ENTERPRISE:
        return "WPA2 Enterprise";
    case WIFI_AUTH_WPA3_PSK:
        return "WPA3 Personal";
    case WIFI_AUTH_WPA2_WPA3_PSK:
        return "WPA2/WPA3 Mixed";
    default:
        return "Unknown Encryption";
    }
}

String evaluateSignalQuality(int32_t rssi)
{
    if (rssi > -50)
        return "Excellent";
    else if (rssi > -60)
        return "Very Good";
    else if (rssi > -70)
        return "Good";
    else if (rssi > -80)
        return "Fair";
    else if (rssi > -90)
        return "Poor";
    else
        return "Very Poor";
}

String getSignalQualityColor(String quality)
{
    if (quality == "Excellent" || quality == "Very Good")
        return "status-good";
    else if (quality == "Good" || quality == "Fair")
        return "status-warning";
    else
        return "status-error";
}

String getSecurityStandardFromEncryption(wifi_auth_mode_t encryption)
{
    switch (encryption)
    {
    case WIFI_AUTH_OPEN:
        return "None (Open)";
    case WIFI_AUTH_WEP:
        return "WEP";
    case WIFI_AUTH_WPA_PSK:
        return "WPA";
    case WIFI_AUTH_WPA2_PSK:
        return "WPA2";
    case WIFI_AUTH_WPA_WPA2_PSK:
        return "WPA/WPA2";
    case WIFI_AUTH_WPA2_ENTERPRISE:
        return "WPA2-Enterprise";
    case WIFI_AUTH_WPA3_PSK:
        return "WPA3";
    case WIFI_AUTH_WPA2_WPA3_PSK:
        return "WPA2/WPA3";
    default:
        return "Unknown";
    }
}

// ============================================================================
// WIFI MANAGEMENT & CONNECTIVITY FUNCTIONS
// ============================================================================

void initializeWiFi()
{
    Serial.println("Initializing WiFi connection...");

    WiFi.mode(WIFI_STA);
    WiFi.begin(MAIN_WIFI_SSID, MAIN_WIFI_PASSWORD);

    int connectionAttempts = 0;
    while (WiFi.status() != WL_CONNECTED && connectionAttempts < 30)
    {
        delay(1000);
        connectionAttempts++;
        Serial.print(".");
    }

    if (WiFi.status() == WL_CONNECTED)
    {
        systemHealth.wifiConnected = true;
        Serial.println();
        Serial.println("WiFi Connected Successfully!");
        Serial.println("IP Address: " + WiFi.localIP().toString());
        Serial.println("Network: " + String(MAIN_WIFI_SSID));
    }
    else
    {
        Serial.println();
        Serial.println("WiFi Connection Failed!");
        systemHealth.wifiConnected = false;
    }
}

void maintainWiFiConnection()
{
    if (WiFi.status() != WL_CONNECTED)
    {
        systemHealth.wifiConnected = false;
        Serial.println("WiFi connection lost - attempting reconnection...");

        WiFi.reconnect();

        int reconnectAttempts = 0;
        while (WiFi.status() != WL_CONNECTED && reconnectAttempts < 10)
        {
            delay(1000);
            reconnectAttempts++;
        }

        if (WiFi.status() == WL_CONNECTED)
        {
            systemHealth.wifiConnected = true;
            Serial.println("WiFi reconnected successfully!");
        }
        else
        {
            Serial.println("WiFi reconnection failed");
        }
    }
    else
    {
        systemHealth.wifiConnected = true;
    }
}

// ============================================================================
// WIRELESS SCANNING & ANALYSIS FUNCTIONS
// ============================================================================

void startAsyncScan()
{
    if (systemHealth.scanInProgress)
    {
        Serial.println("Scan already in progress - skipping...");
        return;
    }

    Serial.println("Starting professional wireless threat scan...");
    systemHealth.scanInProgress = true;
    scanStartTime = millis();

    // Use WiFi.scanNetworks() instead of WiFi.scanStart() for better compatibility
    scanResultCount = WiFi.scanNetworks(true); // true = async scan

    if (scanResultCount == WIFI_SCAN_RUNNING)
    {
        systemHealth.lastScanTime = millis();
        Serial.println("Wireless scan initiated successfully");
    }
    else
    {
        Serial.println("Failed to start wireless scan");
        systemHealth.scanInProgress = false;
        systemHealth.failedScans++;
    }
}

void checkAsyncScanResult()
{
    scanResultCount = WiFi.scanComplete();

    if (scanResultCount == WIFI_SCAN_RUNNING)
    {
        // Scan still running - check for timeout
        if (millis() - scanStartTime > SCAN_TIMEOUT)
        {
            Serial.println("Scan timeout - canceling operation");
            WiFi.scanDelete();
            systemHealth.scanInProgress = false;
            systemHealth.failedScans++;
        }
        return;
    }

    if (scanResultCount == WIFI_SCAN_FAILED)
    {
        Serial.println("WiFi scan failed");
        systemHealth.scanInProgress = false;
        systemHealth.failedScans++;
        return;
    }

    if (scanResultCount >= 0)
    {
        Serial.println("Scan completed! Found " + String(scanResultCount) + " networks");
        systemHealth.scanInProgress = false;
        systemHealth.successfulScans++;
        systemHealth.networksScanned += scanResultCount;

        // Calculate scan success rate
        int totalScans = systemHealth.successfulScans + systemHealth.failedScans;
        if (totalScans > 0)
        {
            systemHealth.scanSuccessRate = (float)systemHealth.successfulScans / totalScans;
        }

        // Process scan results for threat analysis
        processScanResults();

        // Clean up scan results
        WiFi.scanDelete();

        // Implement adaptive scanning interval
        updateAdaptiveScanInterval();
    }
}

void processScanResults()
{
    Serial.println("Analyzing networks for security threats...");

    // ============================================================================
    // NEW FEATURE: STORE ALL DETECTED NETWORKS FOR DASHBOARD DISPLAY
    // ============================================================================
    detectedNetworks.clear(); // Clear previous scan results

    // First pass: Store all network information for dashboard
    for (int i = 0; i < scanResultCount; i++)
    {
        String ssid = WiFi.SSID(i);
        String bssid = WiFi.BSSIDstr(i);
        int32_t rssi = WiFi.RSSI(i);
        wifi_auth_mode_t encryption = WiFi.encryptionType(i);
        int channel = WiFi.channel(i);

        // Skip completely empty SSIDs but show hidden networks as "[Hidden Network]"
        if (ssid.length() == 0)
        {
            ssid = "[Hidden Network]";
        }

        WiFiNetworkInfo networkInfo;
        networkInfo.ssid = ssid;
        networkInfo.bssid = bssid;
        networkInfo.rssi = rssi;
        networkInfo.encryption = encryption;
        networkInfo.signalQuality = evaluateSignalQuality(rssi);
        networkInfo.securityStandard = getSecurityStandardFromEncryption(encryption);
        networkInfo.channel = channel;
        networkInfo.isVisible = (ssid != "[Hidden Network]");

        detectedNetworks.push_back(networkInfo);

        // Limit storage to prevent memory issues
        if (detectedNetworks.size() >= MAX_NETWORKS_DISPLAY)
        {
            break;
        }
    }

    Serial.println("Stored " + String(detectedNetworks.size()) + " networks for dashboard display");

    int threatsInThisScan = 0;

    for (int i = 0; i < scanResultCount; i++)
    {
        // Extract network information
        String ssid = WiFi.SSID(i);
        String bssid = WiFi.BSSIDstr(i);
        int32_t rssi = WiFi.RSSI(i);
        wifi_auth_mode_t encryption = WiFi.encryptionType(i);

        // Skip empty SSIDs (hidden networks)
        if (ssid.length() == 0)
        {
            continue;
        }

        // Perform professional threat analysis
        ThreatAssessment threat = analyzeThreatProfessionally(ssid, bssid, rssi, encryption);

        // Log network information
        Serial.println("Network: " + ssid + " | Signal: " + String(rssi) + "dBm | " +
                       getEncryptionTypeString(encryption));

        if (threat.isWhitelisted)
        {
            Serial.println("Trusted network - whitelisted");
            continue;
        }

        if (threat.isThreat)
        {
            threatsInThisScan++;
            systemHealth.threatsDetected++;

            // Classify threat severity
            String severity = convertConfidenceToSeverity(threat.confidence);

            // Update threat counters by severity
            if (severity == "CRITICAL")
            {
                systemHealth.criticalThreats++;
            }
            else if (severity == "HIGH")
            {
                systemHealth.highThreats++;
            }
            else if (severity == "MEDIUM")
            {
                systemHealth.mediumThreats++;
            }

            // Log threat detection
            Serial.println("THREAT DETECTED!");
            Serial.println("   Type: " + threat.threatType);
            Serial.println("   Severity: " + severity);
            Serial.println("   Confidence: " + String(threat.confidence * 100, 1) + "%");
            Serial.println("   Rule: " + threat.ruleTriggered);
            Serial.println("   MITRE: " + threat.mitreAttackId);
            Serial.println("   Method: " + threat.detectionMethod);
            Serial.println("   Reason: " + threat.reason);

            // Send threat to backend
            if (systemHealth.wifiConnected)
            {
                sendThreatToBackend(threat);
            }
            else
            {
                Serial.println("Cannot send threat - WiFi disconnected");
            }
        }
        else
        {
            Serial.println("No threat detected - network appears legitimate");
        }
    }

    Serial.println("Scan Summary: " + String(threatsInThisScan) + " threats detected in " +
                   String(scanResultCount) + " networks");
}

void updateAdaptiveScanInterval()
{
    if (!adaptiveScanningEnabled)
    {
        return;
    }

    // Increase scan frequency if threats detected recently
    if (systemHealth.threatsDetected > 0)
    {
        systemHealth.scanInterval = SCAN_INTERVAL_FAST;
        Serial.println("Adaptive mode: Fast scanning (threats detected)");
    }
    // Use normal interval if scan success rate is good
    else if (systemHealth.scanSuccessRate > 0.8)
    {
        systemHealth.scanInterval = SCAN_INTERVAL_NORMAL;
        Serial.println("Adaptive mode: Normal scanning");
    }
    // Slow down if scan success rate is poor
    else
    {
        systemHealth.scanInterval = SCAN_INTERVAL_SLOW;
        Serial.println("Adaptive mode: Slow scanning (poor success rate)");
    }
}

// ============================================================================
// BACKEND COMMUNICATION FUNCTIONS
// ============================================================================

void sendThreatToBackend(ThreatAssessment& threat) {
    if (!systemHealth.wifiConnected) {
        Serial.println("Cannot send threat - WiFi not connected");
        return;
    }
    
    Serial.println("Sending ESP32 threat data to backend...");
    
    // Create comprehensive JSON payload for ESP32 threats
    StaticJsonDocument<2048> doc;
    
    // Core threat information
    doc["node_id"] = NODE_ID;
    doc["event_type"] = "ESP32_PROFESSIONAL_THREAT_DETECTION";
    doc["threat_type"] = threat.threatType;
    doc["severity"] = convertConfidenceToSeverity(threat.confidence);
    doc["confidence_score"] = threat.confidence;
    doc["description"] = threat.reason;
    
    // ESP32 Wireless-specific fields
    doc["target_ssid"] = threat.ssid;
    doc["target_bssid"] = threat.bssid;
    doc["signal_strength"] = threat.signalStrength;
    doc["encryption_type"] = getEncryptionTypeString(threat.encryption);
    
    // Detection metadata
    doc["rule_triggered"] = threat.ruleTriggered;
    doc["mitre_attack_id"] = threat.mitreAttackId;
    doc["detection_method"] = threat.detectionMethod;
    doc["is_high_priority"] = threat.isHighPriority;
    
    // ESP32 system information
    doc["detection_timestamp"] = threat.detectionTime;
    doc["system_uptime"] = millis();
    doc["free_heap"] = ESP.getFreeHeap();
    doc["scan_interval"] = systemHealth.scanInterval;
    doc["wifi_rssi"] = WiFi.RSSI();
    doc["esp32_ip"] = WiFi.localIP().toString();
    doc["mac_address"] = WiFi.macAddress();
    
    // Device identification
    doc["source_type"] = "esp32_professional";
    doc["source_name"] = NODE_ID;
    doc["source_address"] = WiFi.localIP().toString();
    
    // Convert to JSON string
    String jsonString;
    serializeJson(doc, jsonString);
    
    Serial.println("ESP32 Threat JSON Payload:");
    Serial.println(jsonString);
    
    // Send to ESP32-specific endpoint with retry logic
    bool requestSuccessful = false;
    
    for (int retry = 0; retry < 3; retry++) {
        httpClient.begin(wifiClient, String(BACKEND_SERVER) + "/api/esp32/threats");
        httpClient.addHeader("Content-Type", "application/json");
        httpClient.addHeader("User-Agent", "ESP32-Professional-Security-Monitor/3.0");
        httpClient.addHeader("X-Device-Type", "ESP32-WROOM-32");
        httpClient.addHeader("X-Node-ID", NODE_ID);
        httpClient.setTimeout(15000); // Increased timeout for ESP32
        
        int httpResponseCode = httpClient.POST(jsonString);
        
        if (httpResponseCode > 0) {
            String response = httpClient.getString();
            Serial.println("Backend response code: " + String(httpResponseCode));
            Serial.println("Backend response: " + response);
            
            if (httpResponseCode >= 200 && httpResponseCode < 300) {
                Serial.println("✅ ESP32 threat sent successfully to backend!");
                systemHealth.backendConnected = true;
                requestSuccessful = true;
                break;
            } else {
                Serial.println("❌ Backend returned error: " + response);
                systemHealth.backendConnected = false;
            }
        } else {
            Serial.println("❌ HTTP request failed with code: " + String(httpResponseCode));
            systemHealth.backendConnected = false;
        }
        
        httpClient.end();
        
        if (!requestSuccessful && retry < 2) {
            Serial.println("🔄 Retrying ESP32 threat request in 2 seconds...");
            delay(2000);
        }
    }
    
    if (!requestSuccessful) {
        Serial.println("❌ Failed to send ESP32 threat after 3 attempts");
        systemHealth.backendConnected = false;
    }
}


void sendSystemHeartbeat() {
    if (!systemHealth.wifiConnected) {
        return;
    }
    
    Serial.println("Sending ESP32 system heartbeat to backend...");
    
    // Create comprehensive ESP32 system status payload
    StaticJsonDocument<1536> doc;
    
    doc["node_id"] = NODE_ID;
    doc["event_type"] = "ESP32_SYSTEM_HEARTBEAT";
    doc["system_status"] = "OPERATIONAL";
    doc["device_type"] = "ESP32-WROOM-32";
    
    // ESP32 system metrics
    doc["uptime_ms"] = millis();
    doc["free_heap"] = ESP.getFreeHeap();
    doc["wifi_connected"] = systemHealth.wifiConnected;
    doc["backend_connected"] = systemHealth.backendConnected;
    doc["wifi_rssi"] = WiFi.RSSI();
    doc["wifi_ssid"] = MAIN_WIFI_SSID;
    doc["esp32_ip"] = WiFi.localIP().toString();
    doc["mac_address"] = WiFi.macAddress();
    
    // ESP32 scanning statistics
    doc["total_scans"] = systemHealth.successfulScans + systemHealth.failedScans;
    doc["successful_scans"] = systemHealth.successfulScans;
    doc["failed_scans"] = systemHealth.failedScans;
    doc["scan_success_rate"] = systemHealth.scanSuccessRate;
    doc["networks_scanned"] = systemHealth.networksScanned;
    doc["current_scan_interval"] = systemHealth.scanInterval;
    
    // ESP32 threat detection statistics
    doc["total_threats"] = systemHealth.threatsDetected;
    doc["critical_threats"] = systemHealth.criticalThreats;
    doc["high_threats"] = systemHealth.highThreats;
    doc["medium_threats"] = systemHealth.mediumThreats;
    
    // ESP32 configuration
    doc["adaptive_scanning"] = adaptiveScanningEnabled;
    doc["firmware_version"] = "3.0.1";
    doc["detection_rules_count"] = ENTERPRISE_THREAT_RULES_COUNT;
    doc["trusted_networks_count"] = TRUSTED_NETWORKS_COUNT;
    
    String jsonString;
    serializeJson(doc, jsonString);
    
    // Send heartbeat to ESP32-specific endpoint
    httpClient.begin(wifiClient, String(BACKEND_SERVER) + "/api/esp32/heartbeat");
    httpClient.addHeader("Content-Type", "application/json");
    httpClient.addHeader("X-Device-Type", "ESP32");
    httpClient.addHeader("X-Node-ID", NODE_ID);
    httpClient.setTimeout(10000);
    
    int httpResponseCode = httpClient.POST(jsonString);
    
    if (httpResponseCode >= 200 && httpResponseCode < 300) {
        systemHealth.backendConnected = true;
        Serial.println("✅ ESP32 heartbeat sent successfully");
    } else {
        systemHealth.backendConnected = false;
        Serial.println("❌ ESP32 heartbeat failed: " + String(httpResponseCode));
    }
    
    httpClient.end();
}


// ============================================================================
// WEB SERVER INTERFACE FUNCTIONS
// ============================================================================

void setupWebServer()
{
    Serial.println("Setting up web server interface...");

    webServer.on("/", handleRoot);
    webServer.on("/status", handleStatus);
    webServer.on("/scan", handleManualScan);
    webServer.on("/stats", handleStats);
    webServer.on("/config", handleConfig);
    webServer.on("/health", handleHealth);
    webServer.on("/networks", handleWiFiNetworks); // NEW ENDPOINT
    webServer.onNotFound(handleNotFound);

    webServer.begin();
    Serial.println("Web server started on port 80");
    Serial.println("Access dashboard at: http://" + WiFi.localIP().toString());
}

void handleRoot()
{
    String html = generateDashboardHTML();
    webServer.send(200, "text/html", html);
    Serial.println("Dashboard accessed from: " + webServer.client().remoteIP().toString());
}

// ============================================================================
// FIXED HTML GENERATION - ALL STRING ISSUES RESOLVED
// ============================================================================
String generateDashboardHTML()
{
    String html = "";

    // HTML Header
    html += "<!DOCTYPE html><html lang=\"en\"><head>";
    html += "<meta charset=\"UTF-8\">";
    html += "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">";
    html += "<title>Enterprise WLAN Security Monitor</title>";

    // CSS Styles
    html += "<style>";
    html += "* { margin: 0; padding: 0; box-sizing: border-box; }";
    html += "body { font-family: Arial, sans-serif; background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); color: white; min-height: 100vh; padding: 20px; }";
    html += ".container { max-width: 1200px; margin: 0 auto; }";
    html += ".header { text-align: center; margin-bottom: 30px; }";
    html += ".header h1 { font-size: 2.5em; margin-bottom: 10px; }";
    html += ".subtitle { opacity: 0.8; font-size: 1.1em; }";
    html += ".grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }";
    html += ".card { background: rgba(255,255,255,0.1); border-radius: 15px; padding: 25px; backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.2); }";
    html += ".card h3 { margin-bottom: 15px; color: #4fc3f7; }";
    html += ".stat { display: flex; justify-content: space-between; margin-bottom: 10px; }";
    html += ".stat-value { font-weight: bold; }";
    html += ".status-good { color: #4caf50; }";
    html += ".status-warning { color: #ff9800; }";
    html += ".status-error { color: #f44336; }";
    html += ".threat-critical { color: #f44336; }";
    html += ".threat-high { color: #ff9800; }";
    html += ".threat-medium { color: #ffeb3b; }";
    html += ".button { background: linear-gradient(45deg, #4fc3f7, #29b6f6); color: white; border: none; padding: 12px 25px; border-radius: 25px; cursor: pointer; font-size: 16px; width: 100%; margin-top: 15px; }";
    html += ".footer { text-align: center; margin-top: 40px; opacity: 0.7; }";
    html += "table { border-collapse: collapse; margin-top: 10px; }";
    html += "th, td { border: 1px solid rgba(255,255,255,0.3); padding: 8px; text-align: left; }";
    html += "th { background-color: rgba(255,255,255,0.1); font-weight: bold; }";
    html += "tr:nth-child(even) { background-color: rgba(255,255,255,0.05); }";

    html += "</style>";

    // JavaScript (update the existing script section)
    html += "<script>";
    html += "function refreshPage() { location.reload(); }";
    html += "function manualScan() { fetch('/scan').then(() => { alert('Manual scan initiated!'); setTimeout(refreshNetworks, 3000); }); }";

    // NEW JAVASCRIPT FUNCTIONS
    html += "function refreshNetworks() { ";
    html += "  fetch('/networks').then(response => response.json()).then(data => { ";
    html += "    let html = '<div style=\"max-height: 400px; overflow-y: auto;\">'; ";
    html += "    if(data.networks && data.networks.length > 0) { ";
    html += "      html += '<table style=\"width: 100%; font-size: 12px;\">'; ";
    html += "      html += '<tr><th>SSID</th><th>Signal</th><th>Quality</th><th>Security</th></tr>'; ";
    html += "      data.networks.forEach(network => { ";
    html += "        let qualityClass = network.signal_quality.includes('Excellent') || network.signal_quality.includes('Very Good') ? 'status-good' : ";
    html += "                          network.signal_quality.includes('Good') || network.signal_quality.includes('Fair') ? 'status-warning' : 'status-error'; ";
    html += "        html += '<tr>'; ";
    html += "        html += '<td>' + (network.ssid.length > 20 ? network.ssid.substring(0,17) + '...' : network.ssid) + '</td>'; ";
    html += "        html += '<td>' + network.rssi + ' dBm</td>'; ";
    html += "        html += '<td class=\"' + qualityClass + '\">' + network.signal_quality + '</td>'; ";
    html += "        html += '<td>' + network.security_standard + '</td>'; ";
    html += "        html += '</tr>'; ";
    html += "      }); ";
    html += "      html += '</table>'; ";
    html += "    } else { ";
    html += "      html += '<p>No networks detected in last scan.</p>'; ";
    html += "    } ";
    html += "    html += '</div>'; ";
    html += "    document.getElementById('networks-list').innerHTML = html; ";
    html += "    document.getElementById('network-count').textContent = data.total_networks || 0; ";
    html += "  }).catch(e => { ";
    html += "    document.getElementById('networks-list').innerHTML = '<p>Error loading networks: ' + e.message + '</p>'; ";
    html += "  }); ";
    html += "}";

    html += "setTimeout(() => location.reload(), 30000);";
    html += "window.onload = function() { refreshNetworks(); };"; // Load networks on page load
    html += "</script>";

    // Body Content
    html += "<div class=\"container\">";
    html += "<div class=\"header\">";
    html += "<h1>Enterprise WLAN Security Monitor</h1>";

    html += "</div>";

    html += "<div class=\"grid\">";

    // System Status Card
    html += "<div class=\"card\">";
    html += "<h3>System Status</h3>";
    html += "<div class=\"stat\">";
    html += "<span>WiFi Connection:</span>";
    html += "<span class=\"" + String(systemHealth.wifiConnected ? "status-good\">Connected" : "status-error\">Disconnected") + "</span>";
    html += "</div>";
    html += "<div class=\"stat\">";
    html += "<span>Backend Connection:</span>";
    html += "<span class=\"" + String(systemHealth.backendConnected ? "status-good\">Connected" : "status-warning\">Disconnected") + "</span>";
    html += "</div>";
    html += "<div class=\"stat\">";
    html += "<span>System Uptime:</span>";
    html += "<span class=\"stat-value\">" + String((millis() / 1000 / 60)) + " minutes</span>";
    html += "</div>";
    html += "<div class=\"stat\">";
    html += "<span>Free Memory:</span>";
    html += "<span class=\"stat-value\">" + String(ESP.getFreeHeap() / 1024) + " KB</span>";
    html += "</div>";
    html += "</div>";

    // Scanning Statistics Card
    html += "<div class=\"card\">";
    html += "<h3>Scanning Statistics</h3>";
    html += "<div class=\"stat\">";
    html += "<span>Total Scans:</span>";
    html += "<span class=\"stat-value\">" + String(systemHealth.successfulScans + systemHealth.failedScans) + "</span>";
    html += "</div>";
    html += "<div class=\"stat\">";
    html += "<span>Success Rate:</span>";
    html += "<span class=\"stat-value\">" + String(systemHealth.scanSuccessRate * 100, 1) + "%</span>";
    html += "</div>";
    html += "<div class=\"stat\">";
    html += "<span>Networks Scanned:</span>";
    html += "<span class=\"stat-value\">" + String(systemHealth.networksScanned) + "</span>";
    html += "</div>";
    html += "<div class=\"stat\">";
    html += "<span>Scan Interval:</span>";
    html += "<span class=\"stat-value\">" + String(systemHealth.scanInterval / 1000) + "s</span>";
    html += "</div>";
    html += "</div>";

    // Threat Detection Card
    html += "<div class=\"card\">";
    html += "<h3>Threat Detection</h3>";
    html += "<div class=\"stat\">";
    html += "<span>Total Threats:</span>";
    html += "<span class=\"stat-value threat-high\">" + String(systemHealth.threatsDetected) + "</span>";
    html += "</div>";
    html += "<div class=\"stat\">";
    html += "<span>Critical Threats:</span>";
    html += "<span class=\"stat-value threat-critical\">" + String(systemHealth.criticalThreats) + "</span>";
    html += "</div>";
    html += "<div class=\"stat\">";
    html += "<span>High Threats:</span>";
    html += "<span class=\"stat-value threat-high\">" + String(systemHealth.highThreats) + "</span>";
    html += "</div>";
    html += "<div class=\"stat\">";
    html += "<span>Medium Threats:</span>";
    html += "<span class=\"stat-value threat-medium\">" + String(systemHealth.mediumThreats) + "</span>";
    html += "</div>";
    html += "</div>";

    html += "<div class=\"card\">";
    html += "<h3>WiFi Networks Detected</h3>";
    html += "<div id=\"networks-list\">";
    html += "<p>Loading network scan results...</p>";
    html += "</div>";
    html += "<div class=\"stat\">";
    html += "<span>Total Networks:</span>";
    html += "<span class=\"stat-value\" id=\"network-count\">" + String(detectedNetworks.size()) + "</span>";
    html += "</div>";
    html += "<button class=\"button\" onclick=\"refreshNetworks()\">Refresh Networks</button>";
    html += "</div>";

    // System Controls Card
    html += "<div class=\"card\">";
    html += "<h3>System Controls</h3>";
    html += "<p style=\"margin-bottom: 15px; opacity: 0.9;\">Manage scanning and system operations</p>";
    html += "<button class=\"button\" onclick=\"manualScan()\">Manual Scan</button>";
    html += "<button class=\"button\" onclick=\"refreshPage()\">Refresh Dashboard</button>";
    html += "</div>";

    html += "</div>";

    // Footer
    html += "<div class=\"footer\">";
    html += "<p>Dashboard auto-refreshes every 30 seconds</p>";
    html += "<p>Node ID: " + String(NODE_ID) + "</p>";

    html += "</div></body></html>";

    return html;
}

void handleStatus()
{
    StaticJsonDocument<512> doc;

    doc["status"] = "operational";
    doc["wifi_connected"] = systemHealth.wifiConnected;
    doc["backend_connected"] = systemHealth.backendConnected;
    doc["uptime_ms"] = millis();
    doc["free_heap"] = ESP.getFreeHeap();
    doc["threats_detected"] = systemHealth.threatsDetected;
    doc["scan_success_rate"] = systemHealth.scanSuccessRate;

    String response;
    serializeJson(doc, response);

    webServer.send(200, "application/json", response);
}

void handleManualScan()
{
    Serial.println("Manual scan triggered via web interface");

    if (!systemHealth.scanInProgress)
    {
        startAsyncScan();
        webServer.send(200, "application/json", "{\"status\":\"scan_initiated\",\"message\":\"Manual scan started\"}");
    }
    else
    {
        webServer.send(409, "application/json", "{\"status\":\"scan_in_progress\",\"message\":\"Scan already in progress\"}");
    }
}

void handleStats()
{
    StaticJsonDocument<1024> doc;

    // System metrics
    doc["system"]["uptime_ms"] = millis();
    doc["system"]["free_heap"] = ESP.getFreeHeap();
    doc["system"]["wifi_connected"] = systemHealth.wifiConnected;
    doc["system"]["backend_connected"] = systemHealth.backendConnected;

    // Scanning metrics
    doc["scanning"]["total_scans"] = systemHealth.successfulScans + systemHealth.failedScans;
    doc["scanning"]["successful_scans"] = systemHealth.successfulScans;
    doc["scanning"]["failed_scans"] = systemHealth.failedScans;
    doc["scanning"]["success_rate"] = systemHealth.scanSuccessRate;
    doc["scanning"]["networks_scanned"] = systemHealth.networksScanned;
    doc["scanning"]["current_interval"] = systemHealth.scanInterval;

    // Threat metrics
    doc["threats"]["total"] = systemHealth.threatsDetected;
    doc["threats"]["critical"] = systemHealth.criticalThreats;
    doc["threats"]["high"] = systemHealth.highThreats;
    doc["threats"]["medium"] = systemHealth.mediumThreats;

    String response;
    serializeJson(doc, response);

    webServer.send(200, "application/json", response);
}

void handleConfig()
{
    StaticJsonDocument<512> doc;

    doc["node_id"] = NODE_ID;
    doc["firmware_version"] = "3.0.1";
    doc["backend_server"] = BACKEND_SERVER;
    doc["adaptive_scanning"] = adaptiveScanningEnabled;
    doc["scan_intervals"]["normal"] = SCAN_INTERVAL_NORMAL;
    doc["scan_intervals"]["fast"] = SCAN_INTERVAL_FAST;
    doc["scan_intervals"]["slow"] = SCAN_INTERVAL_SLOW;
    doc["trusted_networks_count"] = TRUSTED_NETWORKS_COUNT;
    doc["detection_rules_count"] = ENTERPRISE_THREAT_RULES_COUNT;

    String response;
    serializeJson(doc, response);

    webServer.send(200, "application/json", response);
}

void handleHealth()
{
    webServer.send(200, "application/json", "{\"status\":\"healthy\",\"timestamp\":" + String(millis()) + "}");
}

void handleWiFiNetworks()
{
    Serial.println("WiFi networks list requested from: " + webServer.client().remoteIP().toString());

    StaticJsonDocument<4096> doc;
    JsonArray networks = doc.createNestedArray("networks");

    for (size_t i = 0; i < detectedNetworks.size(); i++)
    {
        JsonObject network = networks.createNestedObject();

        network["ssid"] = detectedNetworks[i].ssid;
        network["bssid"] = detectedNetworks[i].bssid;
        network["rssi"] = detectedNetworks[i].rssi;
        network["signal_quality"] = detectedNetworks[i].signalQuality;
        network["security_standard"] = detectedNetworks[i].securityStandard;
        network["channel"] = detectedNetworks[i].channel;
        network["is_visible"] = detectedNetworks[i].isVisible;
        network["encryption_full"] = getEncryptionTypeString(detectedNetworks[i].encryption);
    }

    doc["total_networks"] = detectedNetworks.size();
    doc["scan_time"] = systemHealth.lastScanTime;
    doc["node_id"] = NODE_ID;

    String response;
    serializeJson(doc, response);

    webServer.send(200, "application/json", response);
}

void handleNotFound()
{
    String message = "Professional Security Monitor - Endpoint not found\n";
    message += "Available endpoints:\n";
    message += "/ - Dashboard\n";
    message += "/status - System status\n";
    message += "/scan - Manual scan\n";
    message += "/stats - Statistics\n";
    message += "/config - Configuration\n";
    message += "/health - Health check\n";

    webServer.send(404, "text/plain", message);
}
// ============================================================================
// SYSTEM HEALTH & MONITORING FUNCTIONS
// ============================================================================

void performSystemHealthCheck()
{
    Serial.println("Performing system health check...");

    // Check memory usage
    uint32_t freeHeap = ESP.getFreeHeap();
    if (freeHeap < MIN_FREE_HEAP)
    {
        Serial.println("LOW MEMORY WARNING: " + String(freeHeap) + " bytes free");

        if (freeHeap < (MIN_FREE_HEAP / 2))
        {
            Serial.println("CRITICAL MEMORY SHORTAGE - Restarting system...");
            delay(1000);
            ESP.restart();
        }
    }

    // Check WiFi connectivity
    maintainWiFiConnection();

    // Update system uptime
    systemHealth.totalUptime = millis();

    // Log health status
    Serial.println("Health Check Results:");
    Serial.println("   Memory: " + String(freeHeap) + " bytes free");
    Serial.println("   Uptime: " + String(systemHealth.totalUptime / 1000 / 60) + " minutes");
    Serial.println("   WiFi: " + String(systemHealth.wifiConnected ? "Connected" : "Disconnected"));
    Serial.println("   Backend: " + String(systemHealth.backendConnected ? "Connected" : "Disconnected"));
    Serial.println("   Threats: " + String(systemHealth.threatsDetected) + " total detected");
    Serial.println("   Scan Rate: " + String(systemHealth.scanSuccessRate * 100, 1) + "% success");
}

void enableWatchdog()
{
    Serial.println("Enabling watchdog timer for system protection...");

    // Configure watchdog timeout (30 seconds)
    esp_task_wdt_init(30, true);
    esp_task_wdt_add(NULL);

    Serial.println("Watchdog timer enabled - 30 second timeout");
}

void feedWatchdog()
{
    esp_task_wdt_reset();
}

void registerWithBackend()
{
    if (WiFi.status() != WL_CONNECTED)
    {
        Serial.println("WiFi not connected - cannot register");
        return;
    }

    StaticJsonDocument<512> registrationDoc;

    // Device registration data
    registrationDoc["nodeId"] = NODE_ID;
    registrationDoc["macAddress"] = WiFi.macAddress();
    registrationDoc["deviceType"] = "ESP32";
    registrationDoc["firmwareVersion"] = "3.1";
    registrationDoc["ipAddress"] = WiFi.localIP().toString();
    registrationDoc["connectionType"] = "http";
    registrationDoc["capabilities"] = "wifi_scanning,threat_detection,web_interface";
    registrationDoc["status"] = "online";

    String jsonString;
    serializeJson(registrationDoc, jsonString);

    // Register with backend
    httpClient.begin(wifiClient, String(BACKEND_SERVER) + "/api/esp32/register");
    httpClient.addHeader("Content-Type", "application/json");
    httpClient.setTimeout(10000);

    int responseCode = httpClient.POST(jsonString);
    httpClient.end();

    if (responseCode > 0 && responseCode < 400)
    {
        Serial.printf("✅ Successfully registered with backend (HTTP %d)\n", responseCode);
        systemHealth.backendConnected = true;
    }
    else
    {
        Serial.printf("❌ Failed to register with backend (HTTP %d)\n", responseCode);
    }
}

// ============================================================================
// MAIN SETUP AND LOOP FUNCTIONS
// ============================================================================

void setup()
{
    // Initialize serial communication
    Serial.begin(115200);
    delay(1000);

    Serial.println("===============================================================================");
    Serial.println("ENTERPRISE WIRELESS LAN HEALTH MONITOR - PROFESSIONAL EDITION");
    Serial.println("===============================================================================");
    Serial.println("System: Hybrid Threat Detection System v3.0.1");
    Serial.println("Hardware: ESP32-WROOM-32 Microcontroller");
    Serial.println("Developer: Dangeti Sai Gayatri Vishwesh");
    Serial.println("Target: FURUNO SYSTEMS Professional Interview");
    Serial.println("===============================================================================");

    // Record system startup information
    systemHealth.systemStartTime = millis();
    systemHealth.freeHeapAtStart = ESP.getFreeHeap();

    Serial.println("Starting system initialization...");
    Serial.println("Initial free memory: " + String(systemHealth.freeHeapAtStart) + " bytes");

    // Enable watchdog protection
    enableWatchdog();

    // Initialize WiFi connection
    initializeWiFi();

    // Setup web server interface
    if (systemHealth.wifiConnected)
    {
        setupWebServer();
    }
    else
    {
        Serial.println("Web server disabled - WiFi not connected");
    }

    // Display threat detection rules information
    Serial.println("Threat detection rules loaded: " + String(ENTERPRISE_THREAT_RULES_COUNT) + " professional rules");
    Serial.println("Trusted networks configured: " + String(TRUSTED_NETWORKS_COUNT) + " whitelisted networks");
    Serial.println("Backend endpoint: " + String(BACKEND_SERVER));

    // Test backend connectivity
    if (systemHealth.wifiConnected)
    {
        Serial.println("Testing backend connectivity...");
        sendSystemHeartbeat();
    }

    Serial.println("System initialization completed successfully!");
    Serial.println("Starting continuous threat monitoring...");
    Serial.println("===============================================================================");

    initializeWiFi();

    // Register device with backend after WiFi connection
    if (WiFi.status() == WL_CONNECTED)
    {
        registerWithBackend();
    }

    setupWebServer();

    // Start initial scan
    delay(2000);
    startAsyncScan();
}

void loop()
{
    // Feed watchdog timer to prevent reset
    feedWatchdog();

    // Handle web server requests
    webServer.handleClient();

    // Check for completed scan results
    if (systemHealth.scanInProgress)
    {
        checkAsyncScanResult();
    }
    else
    {
        // Start new scan if interval has elapsed
        if (millis() - systemHealth.lastScanTime > systemHealth.scanInterval)
        {
            startAsyncScan();
        }
    }

    // Perform periodic system health check
    static unsigned long lastHealthCheck = 0;
    if (millis() - lastHealthCheck > HEALTH_CHECK_INTERVAL)
    {
        performSystemHealthCheck();
        lastHealthCheck = millis();
    }

    // Send periodic heartbeat to backend
    static unsigned long lastHeartbeat = 0;
    if (millis() - lastHeartbeat > BACKEND_HEARTBEAT_INTERVAL)
    {
        if (systemHealth.wifiConnected)
        {
            sendSystemHeartbeat();
        }
        lastHeartbeat = millis();
    }

    // Maintain WiFi connectivity
    static unsigned long lastWiFiCheck = 0;
    if (millis() - lastWiFiCheck > 10000)
    { // Check every 10 seconds
        maintainWiFiConnection();
        lastWiFiCheck = millis();
    }

    static unsigned long lastRegistration = 0;
    if (millis() - lastRegistration > 300000)
    { // 5 minutes
        if (WiFi.status() == WL_CONNECTED && systemHealth.backendConnected)
        {
            registerWithBackend();
        }
        lastRegistration = millis();
    }

    // Small delay to prevent excessive CPU usage
    delay(100);
}

// ============================================================================
// END OF PROFESSIONAL ENTERPRISE WIRELESS LAN HEALTH MONITOR
// ============================================================================
