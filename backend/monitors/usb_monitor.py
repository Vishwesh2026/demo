import logging
import time
import requests
import psutil
import json
from datetime import datetime
from threading import Thread

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('usb_monitor')

class USBMonitor(Thread):
    def __init__(self, backend_url, poll_interval=5):
        super().__init__()
        self.backend_url = backend_url
        self.poll_interval = poll_interval
        self.daemon = True
        self.previous_devices = set()
        self.initialize_baseline()

    def initialize_baseline(self):
        """Initialize baseline of current USB devices"""
        try:
            current_devices = self.get_usb_devices()
            self.previous_devices = set(dev['device'] for dev in current_devices)
            logger.info(f'🔌 USB Monitor initialized with {len(current_devices)} devices')
        except Exception as e:
            logger.error(f'❌ Error initializing USB baseline: {str(e)}')

    def get_usb_devices(self):
        """Get all current USB/removable devices"""
        usb_devices = []
        try:
            for partition in psutil.disk_partitions():
                # Check for removable devices (USB drives typically use these letters)
                if ('removable' in partition.opts.lower() or 
                    partition.device.startswith(('E:', 'F:', 'G:', 'H:', 'I:', 'J:', 'K:', 'L:'))):
                    try:
                        usage = psutil.disk_usage(partition.mountpoint)
                        usb_devices.append({
                            'device': partition.device,
                            'mountpoint': partition.mountpoint,
                            'fstype': partition.fstype,
                            'total': usage.total,
                            'used': usage.used,
                            'free': usage.free
                        })
                    except:
                        # If we can't get usage, still add the device
                        usb_devices.append({
                            'device': partition.device,
                            'mountpoint': partition.mountpoint,
                            'fstype': partition.fstype,
                            'total': 0,
                            'used': 0,
                            'free': 0
                        })
        except Exception as e:
            logger.error(f'❌ Error scanning USB devices: {str(e)}')
        return usb_devices

    def detect_usb_changes(self):
        """Detect new USB device insertions"""
        try:
            current_devices = self.get_usb_devices()
            current_device_paths = set(dev['device'] for dev in current_devices)

            # Detect new devices
            new_devices = current_device_paths - self.previous_devices
            
            for new_device_path in new_devices:
                device_info = next((dev for dev in current_devices if dev['device'] == new_device_path), None)
                if device_info:
                    self.report_usb_insertion(device_info)

            # Update baseline
            self.previous_devices = current_device_paths

        except Exception as e:
            logger.error(f'❌ Error detecting USB changes: {str(e)}')

    def report_usb_insertion(self, device_info):
        """Report USB insertion to backend"""
        logger.info(f'🔌 USB insertion detected: {device_info["device"]}')
        
        try:
            # Correct API endpoint and data format
            url = f'{self.backend_url}/api/threats'
            threat_data = {
                'event_type': 'USB_INSERT',
                'source_type': 'usb_monitor',
                'source_name': 'USBMonitor',
                'source_address': 'localhost',
                'severity': 'Medium',
                'message': f'USB device inserted: {device_info["device"]} mounted at {device_info["mountpoint"]}',
                'confidence_score': 0.8,
                'threat_type': 'USB_INSERTION',
                'detection_rule': 'USB Device Monitor',
                # USB-specific data
                'device_path': device_info['device'],
                'mount_point': device_info['mountpoint'],
                'file_system': device_info['fstype']
            }
            
            # Debug logging
            logger.info(f'📤 Sending POST to {url}')
            logger.debug(f'📋 Data: {json.dumps(threat_data, indent=2)}')
            
            response = requests.post(url, json=threat_data, timeout=10)
            
            if response.status_code == 200:
                logger.info(f'✅ Successfully reported USB insertion: {device_info["device"]}')
            else:
                logger.warning(f'⚠️ API responded with status: {response.status_code}')
                logger.warning(f'📄 Response text: {response.text}')
                
        except requests.exceptions.RequestException as e:
            logger.error(f'❌ Failed to report USB insertion: {str(e)}')

    def run(self):
        """Main USB monitoring loop"""
        logger.info('🚀 Starting USB device monitoring...')
        
        while True:
            try:
                self.detect_usb_changes()
                time.sleep(self.poll_interval)
            except Exception as e:
                logger.error(f'❌ Error in USB monitoring loop: {str(e)}')
                time.sleep(2)

# For backward compatibility
def main():
    monitor = USBMonitor('http://localhost:8000')
    monitor.start()
    monitor.join()

if __name__ == '__main__':
    main()
