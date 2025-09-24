import logging
import time
import requests
import psutil
import json
from threading import Thread

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('malicious_ip_monitor')

class MaliciousIPMonitor(Thread):
    def __init__(self, backend_url, poll_interval=15):
        super().__init__()
        self.backend_url = backend_url
        self.poll_interval = poll_interval
        self.malicious_ips = []
        self.daemon = True
        self.detected_ips = {}  # Track detections with timestamps
        self.load_malicious_ips()

    def load_malicious_ips(self):
        """Load malicious IPs from file or use defaults"""
        try:
            file_path = 'data/malicious_ips.txt'
            with open(file_path, 'r') as f:
                self.malicious_ips = [line.strip() for line in f if line.strip() and not line.startswith('#')]
            logger.info(f'📋 Loaded {len(self.malicious_ips)} malicious IPs from file')
        except FileNotFoundError:
            # Test IPs - only for actual testing
            self.malicious_ips = [
                '8.8.8.8',        # Google DNS (only if you actually connect)
                '1.1.1.1',        # Cloudflare DNS (only if you actually connect)
                '66.67.43.5',     # Example malicious IP
                '192.168.100.100' # Test internal IP
            ]
            logger.warning(f'⚠️  Malicious IP file not found: data/malicious_ips.txt')
            logger.info(f'📋 Using {len(self.malicious_ips)} default malicious IPs')

    def get_active_connections(self):
        """Get ONLY actual active network connections - NO SIMULATION"""
        active_ips = set()
        try:
            # Get real network connections
            connections = psutil.net_connections(kind='inet')
            for conn in connections:
                # Only check ESTABLISHED connections with remote addresses
                if (conn.status == psutil.CONN_ESTABLISHED and 
                    conn.raddr and 
                    conn.raddr.ip and
                    not conn.raddr.ip.startswith('127.') and  # Skip localhost
                    not conn.raddr.ip.startswith('192.168.') and  # Skip most private IPs
                    not conn.raddr.ip.startswith('10.')):      # Skip private IPs
                    active_ips.add(conn.raddr.ip)
                    
        except Exception as e:
            logger.error(f'❌ Error getting network connections: {str(e)}')
        
        return active_ips

    def check_malicious_ips(self):
        """Check ONLY real network connections for malicious IPs"""
        active_ips = self.get_active_connections()
        
        # Only log if there are active connections (for debugging)
        if active_ips:
            logger.debug(f'🔍 Checking {len(active_ips)} active connections: {list(active_ips)[:5]}...')
        
        # Check each active IP against malicious list
        for ip in active_ips:
            if ip in self.malicious_ips:
                # Only report if we haven't seen this IP recently (prevent spam)
                current_time = time.time()
                if (ip not in self.detected_ips or 
                    current_time - self.detected_ips[ip] > 300):  # 5 minutes cooldown
                    
                    self.detected_ips[ip] = current_time
                    self.report_malicious_ip(ip)

    def report_malicious_ip(self, ip):
        """Report malicious IP to backend"""
        logger.warning(f'🚨 MALICIOUS IP DETECTED: {ip} (REAL CONNECTION)')
        
        try:
            # Correct API endpoint and data format
            url = f'{self.backend_url}/api/threats'
            threat_data = {
                'event_type': 'MALICIOUS_CONNECTION',
                'source_type': 'ip_monitor',
                'source_name': 'MaliciousIPMonitor',
                'source_address': ip,
                'destination_ip': ip,
                'severity': 'Critical',
                'message': f'Active connection to malicious IP: {ip}',
                'confidence_score': 0.95,
                'threat_type': 'MALICIOUS_IP',
                'detection_rule': 'Active Connection Monitor'
            }
            
            # Debug logging
            logger.info(f'📤 Sending POST to {url}')
            logger.debug(f'📋 Data: {json.dumps(threat_data, indent=2)}')
            
            response = requests.post(url, json=threat_data, timeout=10)
            
            if response.status_code == 200:
                logger.info(f'✅ Successfully reported malicious IP {ip} to backend')
            else:
                logger.warning(f'⚠️  API responded with status: {response.status_code}')
                logger.warning(f'📄 Response text: {response.text}')
                
        except requests.exceptions.RequestException as e:
            logger.error(f'❌ Failed to report malicious IP {ip}: {str(e)}')

    def run(self):
        """Main monitoring loop - NO SIMULATION, REAL CONNECTIONS ONLY"""
        logger.info('🔍 Starting malicious IP monitoring... (REAL CONNECTIONS ONLY)')
        logger.info(f'📋 Monitoring {len(self.malicious_ips)} malicious IPs')
        
        while True:
            try:
                self.check_malicious_ips()
                time.sleep(self.poll_interval)
            except Exception as e:
                logger.error(f'❌ Error in malicious IP monitoring: {str(e)}')
                time.sleep(5)

# For backward compatibility
def main():
    monitor = MaliciousIPMonitor('http://localhost:8000')
    monitor.start()
    monitor.join()

if __name__ == '__main__':
    main()
