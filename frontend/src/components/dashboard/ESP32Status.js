import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  Wifi, 
  WifiOff, 
  Shield, 
  Activity, 
  RefreshCw,
  AlertTriangle,
  CheckCircle,
  XCircle
} from 'lucide-react';
import toast from 'react-hot-toast';
import { useApi } from '../../hooks/useApi';
import { useWebSocket } from '../../hooks/useWebSocket';
import ESP32StatusCard from './ESP32StatusCard';

const ESP32Status = () => {
  const [nodes, setNodes] = useState({});
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  
  const { get } = useApi();
  const { isConnected, lastMessage } = useWebSocket();

  useEffect(() => {
    loadESP32Nodes();
  }, []);

  useEffect(() => {
    if (lastMessage?.type === 'esp32_status_update') {
      handleNodeUpdate(lastMessage.data);
    }
  }, [lastMessage]);

  const loadESP32Nodes = async () => {
    try {
      setLoading(true);
      const response = await get('/api/esp32/nodes');
      
      const nodesMap = {};
      response.data.forEach(node => {
        nodesMap[node.node_id] = node;
      });
      
      setNodes(nodesMap);
    } catch (error) {
      console.error('Error loading ESP32 nodes:', error);
      toast.error('Failed to load ESP32 nodes');
    } finally {
      setLoading(false);
    }
  };

  const handleNodeUpdate = (nodeData) => {
    setNodes(prev => ({
      ...prev,
      [nodeData.node_id]: nodeData
    }));
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    await loadESP32Nodes();
    setRefreshing(false);
    toast.success('ESP32 status refreshed');
  };

  const getOverallStatus = () => {
    const nodeList = Object.values(nodes);
    if (nodeList.length === 0) return 'no-nodes';
    
    const activeNodes = nodeList.filter(node => node.status === 'active');
    if (activeNodes.length === nodeList.length) return 'all-active';
    if (activeNodes.length > 0) return 'some-active';
    return 'none-active';
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'all-active':
        return <CheckCircle className="w-8 h-8 text-green-600" />;
      case 'some-active':
        return <AlertTriangle className="w-8 h-8 text-yellow-600" />;
      case 'none-active':
        return <XCircle className="w-8 h-8 text-red-600" />;
      default:
        return <WifiOff className="w-8 h-8 text-gray-400" />;
    }
  };

  const getStatusMessage = (status) => {
    const nodeCount = Object.keys(nodes).length;
    switch (status) {
      case 'all-active':
        return `All ${nodeCount} ESP32 nodes are active and monitoring`;
      case 'some-active':
        const activeCount = Object.values(nodes).filter(n => n.status === 'active').length;
        return `${activeCount} of ${nodeCount} ESP32 nodes are active`;
      case 'none-active':
        return `${nodeCount} ESP32 nodes detected but none are active`;
      default:
        return 'No ESP32 nodes detected';
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  const overallStatus = getOverallStatus();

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
            <Wifi className="mr-3 h-8 w-8 text-blue-600" />
            ESP32 Network Monitors
          </h1>
          <p className="text-gray-600 mt-1">
            Real-time status of ESP32 security monitoring devices
          </p>
        </div>
        
        <button
          onClick={handleRefresh}
          disabled={refreshing}
          className="btn-primary flex items-center"
        >
          <RefreshCw className={`w-4 h-4 mr-2 ${refreshing ? 'animate-spin' : ''}`} />
          Refresh Status
        </button>
      </div>

      {/* Overall Status Card */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center">
            {getStatusIcon(overallStatus)}
            <div className="ml-4">
              <h2 className="text-xl font-semibold text-gray-900">
                Network Status Overview
              </h2>
              <p className="text-gray-600">
                {getStatusMessage(overallStatus)}
              </p>
            </div>
          </div>
          
          <div className="text-right">
            <div className="text-2xl font-bold text-gray-900">
              {Object.keys(nodes).length}
            </div>
            <div className="text-sm text-gray-500">Total Nodes</div>
          </div>
        </div>
        
        {/* Connection Status */}
        <div className="mt-4 flex items-center text-sm">
          <div className={`w-2 h-2 rounded-full mr-2 ${isConnected ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`}></div>
          <span className={isConnected ? 'text-green-600' : 'text-red-600'}>
            WebSocket {isConnected ? 'Connected' : 'Disconnected'}
          </span>
        </div>
      </div>

      {/* ESP32 Nodes Grid */}
      {Object.keys(nodes).length > 0 ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
          {Object.entries(nodes).map(([nodeId, node]) => (
            <ESP32NodeCard key={nodeId} node={node} />
          ))}
        </div>
      ) : (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-12 text-center">
          <WifiOff className="mx-auto h-16 w-16 text-gray-400 mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            No ESP32 Nodes Detected
          </h3>
          <p className="text-gray-500 mb-4">
            Make sure your ESP32 devices are connected and sending data to the system.
          </p>
          <button
            onClick={handleRefresh}
            className="btn-primary"
          >
            Scan for Nodes
          </button>
        </div>
      )}
    </motion.div>
  );
};

const ESP32NodeCard = ({ node }) => {
  const getStatusColor = (status) => {
    switch (status) {
      case 'active':
        return 'border-green-500 bg-green-50';
      case 'inactive':
        return 'border-red-500 bg-red-50';
      case 'warning':
        return 'border-yellow-500 bg-yellow-50';
      default:
        return 'border-gray-300 bg-gray-50';
    }
  };

  const getStatusBadgeColor = (status) => {
    switch (status) {
      case 'active':
        return 'bg-green-100 text-green-800';
      case 'inactive':
        return 'bg-red-100 text-red-800';
      case 'warning':
        return 'bg-yellow-100 text-yellow-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const formatTimestamp = (timestamp) => {
    if (!timestamp) return 'Never';
    try {
      return new Date(timestamp).toLocaleString();
    } catch {
      return 'Invalid date';
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      className={`bg-white rounded-lg shadow-sm border-2 p-6 ${getStatusColor(node.status)}`}
    >
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center">
          <Shield className="h-6 w-6 text-blue-600 mr-2" />
          <h3 className="font-semibold text-gray-900">{node.node_id}</h3>
        </div>
        <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusBadgeColor(node.status)}`}>
          {node.status || 'unknown'}
        </span>
      </div>
      
      <div className="space-y-3">
        <div>
          <div className="text-sm text-gray-500">MAC Address</div>
          <div className="font-mono text-sm text-gray-900">
            {node.mac_address || 'Unknown'}
          </div>
        </div>
        
        <div className="grid grid-cols-2 gap-4">
          <div>
            <div className="text-sm text-gray-500">Threats</div>
            <div className="font-semibold text-lg text-red-600">
              {node.threats_detected || 0}
            </div>
          </div>
          
          <div>
            <div className="text-sm text-gray-500">Uptime</div>
            <div className="font-semibold text-lg text-green-600">
              {node.uptime_seconds ? Math.floor(node.uptime_seconds / 3600) + 'h' : 'N/A'}
            </div>
          </div>
        </div>
        
        <div>
          <div className="text-sm text-gray-500">Last Seen</div>
          <div className="text-sm text-gray-900">
            {formatTimestamp(node.last_heartbeat)}
          </div>
        </div>
      </div>
      
      {node.status === 'active' && (
        <div className="mt-4 flex items-center text-sm text-green-600">
          <Activity className="w-4 h-4 mr-1" />
          <span>Monitoring active</span>
        </div>
      )}
    </motion.div>
  );
};

export default ESP32Status;
