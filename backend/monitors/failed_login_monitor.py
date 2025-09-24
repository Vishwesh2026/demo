import logging
import time
import requests
import random
from datetime import datetime
from threading import Thread

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('failed_login_monitor')

# Try to import Windows event log library
try:
    import win32evtlog
    WINDOWS_SUPPORTED = True
except ImportError:
    WINDOWS_SUPPORTED = False
    logger.warning('⚠️  Windows event log monitoring not available - win32evtlog not installed')

class FailedLoginMonitor(Thread):
    def __init__(self, backend_url, poll_interval=30):
        super().__init__()
        self.backend_url = backend_url
        self.poll_interval = poll_interval
        self.daemon = True
        self.seen_events = set()

    def monitor_failed_logins_windows(self):
        """Monitor failed login attempts on Windows systems"""
        if not WINDOWS_SUPPORTED:
            return self.simulate_failed_logins()

        try:
            server = 'localhost'
            log_type = 'Security'
            flags = win32evtlog.EVENTLOG_BACKWARDS_READ | win32evtlog.EVENTLOG_SEQUENTIAL_READ
            
            handle = win32evtlog.OpenEventLog(server, log_type)
            events = win32evtlog.ReadEventLog(handle, flags, 0)
            
            for event in events:
                if event.EventID == 4625:  # Failed login event
                    key = (event.RecordNumber, event.TimeGenerated)
                    if key not in self.seen_events:
                        self.seen_events.add(key)
                        self.report_failed_login(event)
                        
            win32evtlog.CloseEventLog(handle)
            
        except Exception as e:
            logger.error(f'❌ Error reading Windows event log: {str(e)}')

    def simulate_failed_logins(self):
        """Simulate failed login detection for demo purposes"""
        # Simulate occasional failed login attempts
        if random.random() < 0.4:  # 40% chance of simulated failed login
            self.report_simulated_failed_login()

    def report_failed_login(self, event):
        """Report actual Windows failed login event"""
        try:
            username = event.StringInserts[5] if len(event.StringInserts) > 5 else 'Unknown'
            domain = event.StringInserts[6] if len(event.StringInserts) > 6 else 'Unknown'
            
            logger.info(f'🚨 Failed login detected: {domain}\\{username}')
            
            url = f'{self.backend_url}/api/threats'
            threat_data = {
                'event_type': 'FAILED_LOGIN',
                'source_type': 'login_monitor',
                'source_name': 'FailedLoginMonitor',
                'source_address': 'localhost',
                'severity': 'High',
                'message': f'Failed login attempt: {domain}\\{username}',
                'confidence_score': 0.9,
                'connection_status': 'failed',
                'access_outcome': 'denied',
                'EventID': str(event.EventID)
            }
            
            response = requests.post(url, json=threat_data, timeout=10)
            
            if response.status_code == 200:
                logger.info(f'✅ Successfully reported failed login: {username}')
            else:
                logger.warning(f'⚠️  API responded with status: {response.status_code}')
                
        except Exception as e:
            logger.error(f'❌ Failed to report login event: {str(e)}')

    def report_simulated_failed_login(self):
        """Report simulated failed login for demo"""
        usernames = ['administrator', 'admin', 'guest', 'user', 'test', 'root']
        username = random.choice(usernames)
        
        logger.info(f'🚨 Failed login detected: {username}')
        
        try:
            url = f'{self.backend_url}/api/threats'
            threat_data = {
                'event_type': 'FAILED_LOGIN',
                'source_type': 'login_monitor',
                'source_name': 'FailedLoginMonitor',
                'source_address': 'localhost',
                'severity': 'High',
                'message': f'Simulated failed login attempt: {username}',
                'confidence_score': 0.8,
                'connection_status': 'failed',
                'access_outcome': 'denied'
            }
            
            response = requests.post(url, json=threat_data, timeout=10)
            
            if response.status_code == 200:
                logger.info(f'✅ Successfully reported failed login: {username}')
            else:
                logger.warning(f'⚠️  API responded with status: {response.status_code}')
                
        except Exception as e:
            logger.error(f'❌ Failed to report simulated login: {str(e)}')

    def run(self):
        """Main monitoring loop"""
        logger.info('🔐 Starting Windows failed login monitoring...')
        
        while True:
            try:
                if WINDOWS_SUPPORTED:
                    self.monitor_failed_logins_windows()
                else:
                    self.simulate_failed_logins()
                    
                time.sleep(self.poll_interval)
            except Exception as e:
                logger.error(f'❌ Error in failed login monitoring: {str(e)}')
                time.sleep(5)

# For backward compatibility
def main():
    monitor = FailedLoginMonitor('http://localhost:8000')
    monitor.start()
    monitor.join()

if __name__ == '__main__':
    main()
