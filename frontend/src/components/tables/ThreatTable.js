import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Trash2, 
  Eye, 
  AlertTriangle, 
  Wifi, 
  Smartphone, 
  Monitor,
  
  Clock
} from 'lucide-react';
import { format } from 'date-fns';
import toast from 'react-hot-toast';
import { useApi } from '../../hooks/useApi';

const ThreatTable = ({ threats, onRefresh, showActions = true }) => {
  const [loading, setLoading] = useState(false);
  const [expandedThreat, setExpandedThreat] = useState(null);
  const { delete: deleteApi } = useApi();

  // const getSeverityClass = (severity) => {
  //   const classes = {
  //     'Critical': 'bg-red-100 text-red-800 border-red-200',
  //     'High': 'bg-orange-100 text-orange-800 border-orange-200', 
  //     'Medium': 'bg-yellow-100 text-yellow-800 border-yellow-200',
  //     'Low': 'bg-blue-100 text-blue-800 border-blue-200'
  //   };
  //   return classes[severity] || classes.Medium;
  // };

  const getSourceIcon = (sourceType) => {
    switch (sourceType) {
      case 'esp32':
        return <Wifi className="w-4 h-4 text-blue-600" />;
      case 'smartphone':
        return <Smartphone className="w-4 h-4 text-green-600" />;
      default:
        return <Monitor className="w-4 h-4 text-gray-600" />;
    }
  };

  const deleteThreat = async (threatId) => {
    if (!window.confirm('Are you sure you want to delete this threat?')) {
      return;
    }

    try {
      setLoading(true);
      await deleteApi(`/api/threats/${threatId}`);
      toast.success('Threat deleted successfully');
      if (onRefresh) onRefresh();
    } catch (error) {
      toast.error('Failed to delete threat');
      console.error('Delete error:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatTimestamp = (timestamp) => {
    if (!timestamp) return 'N/A';
    try {
      const date = new Date(timestamp);
      return format(date, 'MMM dd, yyyy HH:mm:ss');
    } catch (error) {
      return 'Invalid date';
    }
  };

  const toggleExpanded = (threatId) => {
    setExpandedThreat(expandedThreat === threatId ? null : threatId);
  };

  if (!threats || threats.length === 0) {
    return (
      <div className="text-center py-12">
        <AlertTriangle className="mx-auto h-12 w-12 text-gray-400" />
        <h3 className="mt-2 text-sm font-medium text-gray-900">No threats detected</h3>
        <p className="mt-1 text-sm text-gray-500">
          System is actively monitoring for security threats...
        </p>
      </div>
    );
  }

  return (
    <div className="overflow-hidden">
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Time
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Source
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Threat Type
              </th>
              {/* <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Severity
              </th> */}
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Details
              </th>
              {showActions && (
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              )}
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            <AnimatePresence>
              {threats.map((threat, index) => (
                <motion.tr
                  key={threat.id || index}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  transition={{ duration: 0.3, delay: index * 0.05 }}
                  className="hover:bg-gray-50 transition-colors duration-150"
                >
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    <div className="flex items-center">
                      <Clock className="w-4 h-4 mr-2 text-gray-400" />
                      <div>
                        <div className="font-medium">
                          {formatTimestamp(threat.timestamp).split(' ')[1]}
                        </div>
                        <div className="text-gray-500 text-xs">
                          {formatTimestamp(threat.timestamp).split(' ')[0]}
                        </div>
                      </div>
                    </div>
                  </td>

                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    <div className="flex items-center">
                      {getSourceIcon(threat.source_type)}
                      <div className="ml-2">
                        <div className="font-medium">
                          {threat.source_type === 'esp32' ? 'ESP32' : 
                           threat.source_type === 'smartphone' ? 'Phone' : 'Legacy'}
                        </div>
                        <div className="text-gray-500 text-xs">
                          {threat.source_name || 'Unknown'}
                        </div>
                      </div>
                    </div>
                  </td>

                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    {threat.threat_type || threat.event_type || 'Unknown'}
                  </td>

                  {/* <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full border ${getSeverityClass(threat.severity)}`}>
                      {threat.severity || 'Medium'}
                    </span>
                    
                  </td> */}

                  <td className="px-6 py-4 text-sm text-gray-900">
                    <div className="max-w-xs">
                      <p className="truncate">{threat.message || 'No details available'}</p>
                      {threat.target_ssid && (
                        <p className="text-xs text-gray-500 mt-1">
                          Network: {threat.target_ssid}
                        </p>
                      )}
                      {threat.signal_strength && (
                        <p className="text-xs text-gray-500">
                          Signal: {threat.signal_strength} dBm
                        </p>
                      )}
                    </div>
                  </td>

                  {showActions && (
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                      <div className="flex items-center space-x-2">
                        <button
                          onClick={() => toggleExpanded(threat.id)}
                          className="text-blue-600 hover:text-blue-900 transition-colors duration-150"
                          title="View Details"
                        >
                          <Eye className="w-4 h-4" />
                        </button>

                        <button
                          onClick={() => deleteThreat(threat.id)}
                          disabled={loading}
                          className="text-red-600 hover:text-red-900 transition-colors duration-150 disabled:opacity-50"
                          title="Delete Threat"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  )}
                </motion.tr>
              ))}
            </AnimatePresence>
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default ThreatTable;