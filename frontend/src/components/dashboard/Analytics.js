import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  BarChart3, 
  TrendingUp, 
  Calendar,
  RefreshCw,
  Activity,
  Shield
} from 'lucide-react';
import { useApi } from '../../hooks/useApi';
import ThreatChart from '../charts/ThreatChart';
import StatsCard from './StatsCard';
import toast from 'react-hot-toast';

const Analytics = () => {
  const [trends, setTrends] = useState(null);
  const [sources, setSources] = useState(null);
  const [loading, setLoading] = useState(true);
  const [timeRange, setTimeRange] = useState(7);
  
  const { get } = useApi();

  useEffect(() => {
    loadAnalyticsData();
  }, [timeRange]);

  const loadAnalyticsData = async () => {
    try {
      setLoading(true);
      
      const [trendsResponse, sourcesResponse] = await Promise.all([
        get(`/api/analytics/trends?days=${timeRange}`),
        get('/api/analytics/sources')
      ]);
      
      setTrends(trendsResponse.data);
      setSources(sourcesResponse.data);
      
    } catch (error) {
      console.error('Error loading analytics:', error);
      toast.error('Failed to load analytics data');
    } finally {
      setLoading(false);
    }
  };

  const handleTimeRangeChange = (days) => {
    setTimeRange(days);
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  const totalThreats = trends?.threat_types ? 
    Object.values(trends.threat_types).reduce((sum, count) => sum + count, 0) : 0;
    
  const mostCommonThreat = trends?.threat_types ? 
    Object.entries(trends.threat_types).sort(([,a], [,b]) => b - a)[0] : null;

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
            <BarChart3 className="mr-3 h-8 w-8 text-blue-600" />
            Security Analytics
          </h1>
          <p className="text-gray-600 mt-1">
            Threat patterns and security insights
          </p>
        </div>
        
        <div className="flex items-center space-x-3">
          <select
            value={timeRange}
            onChange={(e) => handleTimeRangeChange(parseInt(e.target.value))}
            className="border border-gray-300 rounded-lg px-3 py-2 text-sm"
          >
            <option value={7}>Last 7 days</option>
            <option value={14}>Last 14 days</option>
            <option value={30}>Last 30 days</option>
          </select>
          
          <button
            onClick={loadAnalyticsData}
            className="btn-primary flex items-center"
          >
            <RefreshCw className="w-4 h-4 mr-2" />
            Refresh
          </button>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <StatsCard
          title="Total Threats"
          value={totalThreats}
          icon={Shield}
          trend={`Last ${timeRange} days`}
          className="bg-red-600 text-white"
        />
        
        <StatsCard
          title="Most Common"
          value={mostCommonThreat?.[0] || 'N/A'}
          icon={TrendingUp}
          trend={mostCommonThreat?.[1] ? `${mostCommonThreat[1]} events` : ''}
          className="bg-orange-600 text-white"
        />
        
        <StatsCard
          title="ESP32 Sources"
          value={sources?.esp32 || 0}
          icon={Activity}
          trend="Network monitoring"
          className="bg-blue-600 text-white"
        />
        
        <StatsCard
          title="Legacy Sources"
          value={sources?.legacy || 0}
          icon={Calendar}
          trend="System monitoring"
          className="bg-green-600 text-white"
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Threat Types Distribution */}
        <ThreatChart
          data={trends?.threat_types || {}}
          type="doughnut"
          title="Threat Types Distribution"
        />
        
        {/* Source Types Distribution */}
        <ThreatChart
          data={sources || {}}
          type="bar"
          title="Detection Sources"
        />
      </div>

      {/* Daily Trends Chart */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">
          Daily Threat Trends ({timeRange} days)
        </h3>
        
        {trends?.daily_counts && Object.keys(trends.daily_counts).length > 0 ? (
          <ThreatChart
            data={trends.daily_counts}
            type="bar"
            title=""
          />
        ) : (
          <div className="text-center py-8">
            <BarChart3 className="mx-auto h-12 w-12 text-gray-400 mb-4" />
            <p className="text-gray-500">No trend data available for selected period</p>
          </div>
        )}
      </div>

      {/* Summary Table */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">
            Threat Summary
          </h3>
        </div>
        
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Threat Type
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Count
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Percentage
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {trends?.threat_types && Object.entries(trends.threat_types)
                .sort(([,a], [,b]) => b - a)
                .map(([type, count]) => {
                  const percentage = totalThreats > 0 ? 
                    Math.round((count / totalThreats) * 100) : 0;
                    
                  return (
                    <tr key={type}>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                        {type}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {count}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {percentage}%
                      </td>
                    </tr>
                  );
                })}
            </tbody>
          </table>
        </div>
      </div>
    </motion.div>
  );
};

export default Analytics;
