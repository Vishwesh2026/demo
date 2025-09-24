"""
Enhanced IoT Security Mesh Guardian - Monitor Orchestrator
Centralized management of all security monitoring processes
"""

import logging
import time
import requests
import sys
from datetime import datetime

# Import all monitors
from monitors.usb_monitor import USBMonitor
from monitors.malicious_ip_monitor import MaliciousIPMonitor
from monitors.failed_login_monitor import FailedLoginMonitor

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('security_monitoring.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger('MonitoringOrchestrator')

class MonitoringOrchestrator:
    def __init__(self, backend_url='http://localhost:8000'):
        self.backend_url = backend_url
        self.monitors = []
        self.running = True

    def print_banner(self):
        """Print system startup banner"""
        print("=" * 80)
        print("🛡️  ENHANCED IOT SECURITY MESH GUARDIAN")
        print("    Enterprise-Grade Security Monitoring Platform")
        print("    FastAPI + React.js + Firebase Integration")
        print("    Version 3.0 - FURUNO SYSTEMS Interview Project")
        print("=" * 80)

    def check_backend_health(self):
        """Check if FastAPI backend is running"""
        try:
            response = requests.get(f'{self.backend_url}/api/health', timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f'❌ Backend health check failed: {str(e)}')
            return False

    def start_monitors(self):
        """Start all monitoring processes"""
        logger.info('=' * 80)
        logger.info('🛡️   ENHANCED IOT SECURITY MONITORING SYSTEM STARTING')
        logger.info('=' * 80)
        logger.info(f'⏰ Start time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
        logger.info(f'🌐 FastAPI Backend: {self.backend_url}')

        # Check backend health before starting monitors
        if self.check_backend_health():
            logger.info('✅ FastAPI backend is healthy')
        else:
            logger.warning('⚠️  FastAPI backend is not responding, but starting monitors anyway')

        # Start USB Monitor
        logger.info('🔄 Starting USB device insertion monitoring...')
        usb_monitor = USBMonitor(self.backend_url, poll_interval=3)
        usb_monitor.start()
        self.monitors.append(('USB_Monitor', usb_monitor))
        logger.info(f'🚀 Started USB_Monitor monitor (PID: {usb_monitor.ident})')
        time.sleep(2)

        # Start Malicious IP Monitor
        logger.info('🔄 Starting Malicious IP connection monitoring...')
        ip_monitor = MaliciousIPMonitor(self.backend_url, poll_interval=10)
        ip_monitor.start()
        self.monitors.append(('MaliciousIP_Monitor', ip_monitor))
        logger.info(f'🚀 Started MaliciousIP_Monitor monitor (PID: {ip_monitor.ident})')
        time.sleep(2)

        # Start Failed Login Monitor
        logger.info('🔄 Starting Failed login attempt monitoring...')
        login_monitor = FailedLoginMonitor(self.backend_url, poll_interval=20)
        login_monitor.start()
        self.monitors.append(('FailedLogin_Monitor', login_monitor))
        logger.info(f'🚀 Started FailedLogin_Monitor monitor (PID: {login_monitor.ident})')
        time.sleep(2)

        logger.info(f'✅ All monitors started successfully. Total processes: {len(self.monitors)}')
        logger.info('🔍 System is now monitoring for security threats...')
        logger.info('📊 Real-time updates will be sent to FastAPI backend')
        logger.info(f'🌐 View dashboard at: {self.backend_url}')

    def monitor_system_health(self):
        """Monitor system and backend health"""
        while self.running:
            try:
                # Check backend health
                backend_healthy = self.check_backend_health()
                if backend_healthy:
                    logger.info('✅ FastAPI backend is healthy')
                else:
                    logger.warning('❌ FastAPI backend is unreachable')

                # Check monitor health
                active_monitors = sum(1 for name, monitor in self.monitors if monitor.is_alive())
                logger.info(f'📊 System Status: {active_monitors}/{len(self.monitors)} monitors active')

                # Restart dead monitors
                for i, (name, monitor) in enumerate(self.monitors):
                    if not monitor.is_alive():
                        logger.warning(f'⚠️  Monitor {name} has stopped. Restarting...')
                        # Restart the specific monitor
                        if name == 'USB_Monitor':
                            new_monitor = USBMonitor(self.backend_url, poll_interval=3)
                        elif name == 'MaliciousIP_Monitor':
                            new_monitor = MaliciousIPMonitor(self.backend_url, poll_interval=10)
                        elif name == 'FailedLogin_Monitor':
                            new_monitor = FailedLoginMonitor(self.backend_url, poll_interval=20)
                        else:
                            continue

                        new_monitor.start()
                        self.monitors[i] = (name, new_monitor)
                        logger.info(f'🔄 Restarted {name} monitor')

                time.sleep(60)  # Health check every minute

            except KeyboardInterrupt:
                logger.info('🛑 Shutdown signal received')
                self.running = False
                break
            except Exception as e:
                logger.error(f'❌ Error in system health monitoring: {str(e)}')
                time.sleep(10)

    def run(self):
        """Main orchestrator execution"""
        try:
            self.print_banner()
            self.start_monitors()
            self.monitor_system_health()
        except KeyboardInterrupt:
            logger.info('🛑 Manual shutdown initiated')
        except Exception as e:
            logger.error(f'❌ Critical error in orchestrator: {str(e)}')
        finally:
            self.shutdown()

    def shutdown(self):
        """Gracefully shutdown all monitors"""
        logger.info('🔄 Shutting down all monitors...')
        self.running = False
        
        for name, monitor in self.monitors:
            try:
                if monitor.is_alive():
                    logger.info(f'🛑 Stopping {name}...')
                    # Monitors are daemon threads, they'll stop when main exits
            except Exception as e:
                logger.error(f'❌ Error stopping {name}: {str(e)}')
        
        logger.info('✅ All monitors stopped. System shutdown complete.')

def main():
    """Main entry point"""
    orchestrator = MonitoringOrchestrator('http://localhost:8000')
    orchestrator.run()

if __name__ == '__main__':
    main()
