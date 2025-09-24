import { useState, useCallback } from 'react';
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    console.log(`🌐 API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('🌐 API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor
apiClient.interceptors.response.use(
  (response) => {
    console.log(`✅ API Response: ${response.status} ${response.config.url}`);
    return response;
  },
  (error) => {
    console.error(`❌ API Error: ${error.response?.status} ${error.config?.url}`, error.response?.data);
    return Promise.reject(error);
  }
);

export const useApi = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const makeRequest = useCallback(async (requestFn) => {
    try {
      setLoading(true);
      setError(null);
      const response = await requestFn();
      return response;
    } catch (err) {
      setError(err);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const get = useCallback((url, config = {}) => {
    return makeRequest(() => apiClient.get(url, config));
  }, [makeRequest]);

  const post = useCallback((url, data = {}, config = {}) => {
    return makeRequest(() => apiClient.post(url, data, config));
  }, [makeRequest]);

  const put = useCallback((url, data = {}, config = {}) => {
    return makeRequest(() => apiClient.put(url, data, config));
  }, [makeRequest]);

  const patch = useCallback((url, data = {}, config = {}) => {
    return makeRequest(() => apiClient.patch(url, data, config));
  }, [makeRequest]);

  const del = useCallback((url, config = {}) => {
    return makeRequest(() => apiClient.delete(url, config));
  }, [makeRequest]);

  return {
    loading,
    error,
    get,
    post,
    put,
    patch,
    delete: del,
  };
};

// Export axios instance for direct use
export { apiClient };

// Utility functions for common API operations
export const apiUtils = {
  // Threats
  async getThreats(limit = 50, offset = 0) {
    const response = await apiClient.get(`/api/threats?limit=${limit}&offset=${offset}`);
    return response.data;
  },

  async getThreat(id) {
    const response = await apiClient.get(`/api/threats/${id}`);
    return response.data;
  },

  async createThreat(threatData) {
    const response = await apiClient.post('/api/threats', threatData);
    return response.data;
  },

  async deleteThreat(id) {
    const response = await apiClient.delete(`/api/threats/${id}`);
    return response.data;
  },

  // Dashboard
  async getDashboardStats() {
    const response = await apiClient.get('/api/dashboard/stats');
    return response.data;
  },

  // ESP32
  async getESP32Nodes() {
    const response = await apiClient.get('/api/esp32/nodes');
    return response.data;
  },

  async getESP32Status(nodeId) {
    const response = await apiClient.get(`/api/esp32/status/${nodeId}`);
    return response.data;
  },

  // Analytics
  async getThreatTrends(days = 7) {
    const response = await apiClient.get(`/api/analytics/trends?days=${days}`);
    return response.data;
  },

  async getThreatSources() {
    const response = await apiClient.get('/api/analytics/sources');
    return response.data;
  },

  // Health
  async getHealth() {
    const response = await apiClient.get('/api/health');
    return response.data;
  },
};
