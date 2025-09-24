import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';

import { 
  Shield, 
  Wifi, 
  Activity,
  Users,
  RefreshCw,
  AlertTriangle
} from 'lucide-react';

// Custom hooks and components
import { useWebSocket } from '../../hooks/useWebSocket';
import { useApi } from '../../hooks/useApi';
import StatsCard from './StatsCard';
import ThreatTable from '../tables/ThreatTable';
import ThreatChart from '../charts/ThreatChart';
import ESP32StatusCard from './ESP32StatusCard';
import RealTimeIndicator from './RealTimeIndicator';
import ESP32NodesModal from '../modals/ESP32NodesModal';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [threats, setThreats] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const [esp32NodesVisible, setESP32NodesVisible] = useState(false); // ✅ NEW state

  const { isConnected, lastMessage, socket } = useWebSocket(); // ✅ include socket
  const { get, post } = useApi();

  // Load initial data
  useEffect(() => {
    loadDashboardData();
  }, []);

  // Handle real-time updates
  useEffect(() => {
    if (lastMessage) {
      handleRealtimeUpdate(lastMessage);
    }
  }, [lastMessage]);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      const [statsResponse, threatsResponse] = await Promise.all([
        get('/api/dashboard/stats'),
        get('/api/threats?limit=20')
      ]);
      setStats(statsResponse.data);
      setThreats(threatsResponse.data);
    } catch (error) {
      console.error('Error loading dashboard data:', error);
      toast.error('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const handleRealtimeUpdate = (message) => {
    const { type, data } = message;
    switch (type) {
      case 'new_threat':
      case 'threat_alert':
        setThreats(prev => [data, ...prev.slice(0, 19)]);
        const severity = data.severity || 'Medium';
        const notificationStyle = {
          Critical: () => toast.error(`🚨 Critical Threat: ${data.message}`),
          High: () => toast.error(`⚠️ High Severity: ${data.message}`),
          Medium: () => toast(`📊 New Threat: ${data.message}`),
          Low: () => toast.success(`ℹ️ Low Priority: ${data.message}`)
        };
        (notificationStyle[severity] || notificationStyle.Medium)();
        refreshStats();
        break;
      case 'threat_deleted':
        setThreats(prev => prev.filter(threat => threat.id !== data.threat_id));
        refreshStats();
        break;
      case 'stats_update':
        setStats(data);
        break;
      case 'esp32_status_update':
        refreshStats();
        break;
      default:
        console.log('Unknown message type:', type);
    }
  };

  const refreshStats = async () => {
    try {
      const response = await get('/api/dashboard/stats');
      setStats(response.data);
    } catch (error) {
      console.error('Error refreshing stats:', error);
    }
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    await loadDashboardData();
    setRefreshing(false);
    toast.success('Dashboard refreshed');
  };

  const createTestThreat = async () => {
    try {
      await post('/api/create-test-threat');
      toast.success('Test threat created');
    } catch (error) {
      toast.error('Failed to create test threat');
    }
  };

  const handleScanNodes = () => {
    setESP32NodesVisible(true);
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="space-y-6"
    >
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center space-y-4 sm:space-y-0">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 flex items-center">
            <Shield className="mr-3 h-8 w-8 text-blue-600" />
            Enterprise WLAN Health Monitor
          </h1>
          <p className="text-gray-600 mt-1 flex items-center">
            <RealTimeIndicator connected={isConnected} />
            Real-time enterprise security monitoring
          </p>
        </div>

        <div className="flex space-x-3">
          <button
            onClick={createTestThreat}
            className="btn-secondary flex items-center"
          >
            <AlertTriangle className="w-4 h-4 mr-2" />
            Test Alert
          </button>

          <button
            onClick={handleRefresh}
            disabled={refreshing}
            className="btn-primary flex items-center"
          >
            <RefreshCw className={`w-4 h-4 mr-2 ${refreshing ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <StatsCard
          title="Total Events Today"
          value={stats?.total_events_today || 0}
          icon={Activity}
          trend="+12%"
          trendUp={true}
          className="gradient-primary text-white"
        />
        <StatsCard
          title="ESP32 Threats"
          value={stats?.esp32_events || 0}
          icon={Wifi}
          trend="+5%"
          trendUp={true}
          className="bg-blue-600 text-white"
        />
        <StatsCard
          title="Failed Logins"
          value={stats?.failed_logins_today || 0}
          icon={Users}
          trend="-8%"
          trendUp={false}
          className="bg-red-600 text-white"
        />
      </div>

      {/* ESP32 Status Section - ✅ Updated */}
      {stats?.esp32_nodes && Object.keys(stats.esp32_nodes).length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <ESP32StatusCard nodes={stats.esp32_nodes} />

            <div className="mt-4 flex justify-end">
              <button
                onClick={handleScanNodes}
                className="btn-primary flex items-center"
              >
                <Wifi className="w-4 h-4 mr-2" />
                Scan for Nodes
              </button>
            </div>
          </div>
          <div>
            <ThreatChart data={stats?.events_by_type || {}} />
          </div>
        </div>
      )}

      {/* ESP32 Nodes Modal */}
      <ESP32NodesModal
        visible={esp32NodesVisible}
        onClose={() => setESP32NodesVisible(false)}
        socket={socket}
      />

      {/* Threat Table */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900 flex items-center">
            <AlertTriangle className="mr-2 h-5 w-5 text-orange-500" />
            Recent Security Events
            <span className="ml-2 bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded-full">
              {threats.length}
            </span>
          </h2>
        </div>
        <ThreatTable 
          threats={threats} 
          onRefresh={refreshStats}
          showActions={true}
        />
      </div>

      {/* Footer Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 text-sm text-gray-600">
        <div className="flex items-center">
          <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
          USB Events: {stats?.usb_events_today || 0}
        </div>
        <div className="flex items-center">
          <div className="w-2 h-2 bg-red-500 rounded-full mr-2"></div>
          Malicious IPs: {stats?.malicious_connections_today || 0}
        </div>
        <div className="flex items-center">
          <div className="w-2 h-2 bg-blue-500 rounded-full mr-2"></div>
          Active Nodes: {Object.keys(stats?.esp32_nodes || {}).length}
        </div>
        <div className="flex items-center">
          <div className="w-2 h-2 bg-purple-500 rounded-full mr-2"></div>
          Failed Logins: {stats?.failed_logins_today || 0}
        </div>
      </div>
    </motion.div>
  );
};

export default Dashboard;
