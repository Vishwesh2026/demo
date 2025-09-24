import React from 'react';
import { motion } from 'framer-motion';
import { Wifi, WifiOff, Shield, Activity, Clock } from 'lucide-react';
import { format } from 'date-fns';

const ESP32StatusCard = ({ nodes }) => {
  if (!nodes || Object.keys(nodes).length === 0) {
    return (
      <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <Wifi className="mr-2 h-5 w-5 text-blue-500" />
          ESP32 Nodes
        </h3>
        <div className="text-center py-8">
          <WifiOff className="mx-auto h-12 w-12 text-gray-400 mb-4" />
          <p className="text-gray-500">No ESP32 nodes detected</p>
          <p className="text-sm text-gray-400 mt-2">
            Ensure ESP32 devices are connected and sending data
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
      <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
        <Wifi className="mr-2 h-5 w-5 text-blue-500" />
        ESP32 Nodes
        <span className="ml-2 bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded-full">
          {Object.keys(nodes).length}
        </span>
      </h3>

      <div className="space-y-4">
        {Object.entries(nodes).map(([nodeId, node]) => (
          <ESP32NodeItem key={nodeId} node={node} />
        ))}
      </div>
    </div>
  );
};

const ESP32NodeItem = ({ node }) => {
  const getStatusColor = (status) => {
    switch (status) {
      case 'active':
        return 'text-green-600 bg-green-100';
      case 'inactive':
        return 'text-red-600 bg-red-100';
      case 'warning':
        return 'text-yellow-600 bg-yellow-100';
      default:
        return 'text-gray-600 bg-gray-100';
    }
  };

  const formatLastHeartbeat = (timestamp) => {
    if (!timestamp) return 'Never';
    try {
      const date = new Date(timestamp);
      return format(date, 'MMM dd, HH:mm:ss');
    } catch {
      return 'Invalid date';
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow duration-200"
    >
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center">
          <Shield className="h-5 w-5 text-blue-600 mr-2" />
          <h4 className="font-medium text-gray-900">{node.node_id}</h4>
        </div>
        <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(node.status)}`}>
          {node.status || 'unknown'}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-4 text-sm">
        <div>
          <div className="text-gray-500">MAC Address</div>
          <div className="font-mono text-xs text-gray-900">
            {node.mac_address || 'Unknown'}
          </div>
        </div>

        <div>
          <div className="text-gray-500">Threats Detected</div>
          <div className="font-semibold text-gray-900 flex items-center">
            <Activity className="h-4 w-4 mr-1 text-red-500" />
            {node.threats_detected || 0}
          </div>
        </div>

        <div className="col-span-2">
          <div className="text-gray-500 flex items-center">
            <Clock className="h-4 w-4 mr-1" />
            Last Heartbeat
          </div>
          <div className="text-xs text-gray-900">
            {formatLastHeartbeat(node.last_heartbeat)}
          </div>
        </div>
      </div>

      {node.status === 'active' && (
        <div className="mt-3 flex items-center text-xs text-green-600">
          <div className="w-2 h-2 bg-green-500 rounded-full mr-2 animate-pulse"></div>
          Real-time monitoring active
        </div>
      )}
    </motion.div>
  );
};

export default ESP32StatusCard;