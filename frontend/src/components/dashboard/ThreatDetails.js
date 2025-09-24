import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { 
  ArrowLeft, 
  Shield, 
  Clock, 
  AlertTriangle, 
  Trash2,
  Wifi,
  Monitor,
  Smartphone
} from 'lucide-react';
import { useApi } from '../../hooks/useApi';
import toast from 'react-hot-toast';

const ThreatDetails = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [threat, setThreat] = useState(null);
  const [loading, setLoading] = useState(true);
  const { get, delete: deleteApi } = useApi();

  useEffect(() => {
    loadThreatDetails();
  }, [id]);

  const loadThreatDetails = async () => {
    try {
      setLoading(true);
      const response = await get(`/api/threats/${id}`);
      setThreat(response.data);
    } catch (error) {
      console.error('Error loading threat details:', error);
      toast.error('Failed to load threat details');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm('Are you sure you want to delete this threat?')) {
      return;
    }

    try {
      await deleteApi(`/api/threats/${id}`);
      toast.success('Threat deleted successfully');
      navigate('/');
    } catch (error) {
      toast.error('Failed to delete threat');
    }
  };

  const getSeverityClass = (severity) => {
    const classes = {
      'Critical': 'bg-red-100 text-red-800 border-red-200',
      'High': 'bg-orange-100 text-orange-800 border-orange-200',
      'Medium': 'bg-yellow-100 text-yellow-800 border-yellow-200',
      'Low': 'bg-blue-100 text-blue-800 border-blue-200'
    };
    return classes[severity] || classes.Medium;
  };

  const getSourceIcon = (sourceType) => {
    switch (sourceType) {
      case 'esp32':
        return <Wifi className="w-5 h-5 text-blue-600" />;
      case 'smartphone':
        return <Smartphone className="w-5 h-5 text-green-600" />;
      default:
        return <Monitor className="w-5 h-5 text-gray-600" />;
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (!threat) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <AlertTriangle className="mx-auto h-16 w-16 text-gray-400 mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Threat Not Found
          </h3>
          <p className="text-gray-500 mb-4">
            The requested threat could not be found.
          </p>
          <button
            onClick={() => navigate('/')}
            className="btn-primary"
          >
            Back to Dashboard
          </button>
        </div>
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
      <div className="flex items-center justify-between">
        <div className="flex items-center">
          <button
            onClick={() => navigate('/')}
            className="mr-4 p-2 text-gray-500 hover:text-gray-700 rounded-lg hover:bg-gray-100"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div>
            <h1 className="text-3xl font-bold text-gray-900 flex items-center">
              <Shield className="mr-3 h-8 w-8 text-blue-600" />
              Threat Details
            </h1>
            <p className="text-gray-600 mt-1">
              Detailed analysis of security event #{threat.id}
            </p>
          </div>
        </div>
        
        <button
          onClick={handleDelete}
          className="btn-danger flex items-center"
        >
          <Trash2 className="w-4 h-4 mr-2" />
          Delete
        </button>
      </div>

      {/* Threat Overview Card */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-start justify-between mb-6">
          <div className="flex items-center">
            {getSourceIcon(threat.source_type)}
            <div className="ml-3">
              <h2 className="text-xl font-semibold text-gray-900">
                {threat.threat_type || threat.event_type || 'Unknown Threat'}
              </h2>
              <p className="text-gray-500">
                {threat.source_type === 'esp32' ? 'ESP32 Device' : 
                 threat.source_type === 'smartphone' ? 'Mobile Device' : 'Legacy System'}
              </p>
            </div>
          </div>
          
          <span className={`inline-flex px-3 py-1 text-sm font-semibold rounded-full border ${getSeverityClass(threat.severity)}`}>
            {threat.severity || 'Medium'}
          </span>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div>
            <div className="text-sm text-gray-500 mb-1">Detection Time</div>
            <div className="flex items-center text-gray-900">
              <Clock className="w-4 h-4 mr-2" />
              {threat.timestamp ? new Date(threat.timestamp).toLocaleString() : 'Unknown'}
            </div>
          </div>
          
          {/* <div>
            <div className="text-sm text-gray-500 mb-1">Confidence Score</div>
            <div className="text-gray-900">
              {threat.confidence_score ? 
                `${Math.round(threat.confidence_score * 100)}%` : 'N/A'}
            </div>
          </div> */}
          
          <div>
            <div className="text-sm text-gray-500 mb-1">Source</div>
            <div className="text-gray-900">
              {threat.source_name || 'Unknown'}
            </div>
          </div>
        </div>
      </div>

      {/* Threat Message */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-3">
          Threat Description
        </h3>
        <p className="text-gray-700 leading-relaxed">
          {threat.message || 'No description available'}
        </p>
      </div>

      {/* Technical Details */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">
          Technical Details
        </h3>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h4 className="font-medium text-gray-900 mb-3">Network Information</h4>
            <div className="space-y-2 text-sm">
              {threat.source_address && (
                <div>
                  <span className="text-gray-500">Source Address:</span>
                  <span className="ml-2 font-mono">{threat.source_address}</span>
                </div>
              )}
              {threat.destination_ip && (
                <div>
                  <span className="text-gray-500">Destination IP:</span>
                  <span className="ml-2 font-mono">{threat.destination_ip}</span>
                </div>
              )}
              {threat.target_ssid && (
                <div>
                  <span className="text-gray-500">Target Network:</span>
                  <span className="ml-2">{threat.target_ssid}</span>
                </div>
              )}
              {threat.signal_strength && (
                <div>
                  <span className="text-gray-500">Signal Strength:</span>
                  <span className="ml-2">{threat.signal_strength} dBm</span>
                </div>
              )}
            </div>
          </div>
          
          <div>
            <h4 className="font-medium text-gray-900 mb-3">System Information</h4>
            <div className="space-y-2 text-sm">
              {threat.node_id && (
                <div>
                  <span className="text-gray-500">Node ID:</span>
                  <span className="ml-2 font-mono">{threat.node_id}</span>
                </div>
              )}
              {threat.mac_address && (
                <div>
                  <span className="text-gray-500">MAC Address:</span>
                  <span className="ml-2 font-mono">{threat.mac_address}</span>
                </div>
              )}
              {threat.detection_rule && (
                <div>
                  <span className="text-gray-500">Detection Rule:</span>
                  <span className="ml-2">{threat.detection_rule}</span>
                </div>
              )}
              {threat.connection_status && (
                <div>
                  <span className="text-gray-500">Connection Status:</span>
                  <span className="ml-2">{threat.connection_status}</span>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </motion.div>
  );
};

export default ThreatDetails;
