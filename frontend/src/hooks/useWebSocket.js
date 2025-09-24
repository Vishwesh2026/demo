import React, { createContext, useContext, useEffect, useState } from 'react';
import { io } from 'socket.io-client';

const WebSocketContext = createContext();

export const useWebSocket = () => {
  const context = useContext(WebSocketContext);
  if (!context) {
    throw new Error('useWebSocket must be used within a WebSocketProvider');
  }
  return context;
};

export const WebSocketProvider = ({ children }) => {
  const [socket, setSocket] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState(null);
  const [connectionCount, setConnectionCount] = useState(0);

  useEffect(() => {
    // Connect to Socket.IO server
    const newSocket = io('http://localhost:8000', {
      autoConnect: true,
      timeout: 20000,
      transports: ['websocket', 'polling']
    });

    newSocket.on('connect', () => {
      console.log('✅ Socket.IO connected successfully!');
      setIsConnected(true);
      setConnectionCount(prev => prev + 1);
    });

    newSocket.on('disconnect', (reason) => {
      console.log('🔌 Socket.IO disconnected:', reason);
      setIsConnected(false);
    });

    newSocket.on('connect_error', (error) => {
      console.error('❌ Socket.IO connection error:', error);
      setIsConnected(false);
    });

    // Handle status message
    newSocket.on('status', (data) => {
      console.log('📨 Server status:', data);
    });

    // Handle threat events
    newSocket.on('new_threat_event', (data) => {
      console.log('🚨 New threat received:', data);
      setLastMessage({
        type: 'new_threat_event',
        data,
        timestamp: new Date(),
        id: Math.random().toString(36).substr(2, 9)
      });
    });

    // Handle ESP32 events
    newSocket.on('esp32_threat_detected', (data) => {
      console.log('📡 ESP32 threat received:', data);
      setLastMessage({
        type: 'esp32_threat_detected',
        data,
        timestamp: new Date(),
        id: Math.random().toString(36).substr(2, 9)
      });
    });

    // Handle USB events
    newSocket.on('usb_event_detected', (data) => {
      console.log('🔌 USB event received:', data);
      setLastMessage({
        type: 'usb_event_detected',
        data,
        timestamp: new Date(),
        id: Math.random().toString(36).substr(2, 9)
      });
    });

    // Handle login threat events
    newSocket.on('login_threat_detected', (data) => {
      console.log('🔐 Login threat received:', data);
      setLastMessage({
        type: 'login_threat_detected',
        data,
        timestamp: new Date(),
        id: Math.random().toString(36).substr(2, 9)
      });
    });

    // Handle stats updates
    newSocket.on('stats_update', (data) => {
      console.log('📊 Stats update received:', data);
      setLastMessage({
        type: 'stats_update',
        data,
        timestamp: new Date(),
        id: Math.random().toString(36).substr(2, 9)
      });
    });

    // Handle ESP32 status updates
    newSocket.on('esp32_status_update', (data) => {
      console.log('📡 ESP32 status update:', data);
      setLastMessage({
        type: 'esp32_status_update',
        data,
        timestamp: new Date(),
        id: Math.random().toString(36).substr(2, 9)
      });
    });

    // Handle threat deletions
    newSocket.on('threat_deleted', (data) => {
      console.log('🗑️ Threat deleted:', data);
      setLastMessage({
        type: 'threat_deleted',
        data,
        timestamp: new Date(),
        id: Math.random().toString(36).substr(2, 9)
      });
    });

    // Handle generic threat alerts
    newSocket.on('threat_alert', (data) => {
      console.log('⚠️ Threat alert:', data);
      setLastMessage({
        type: 'threat_alert',
        data,
        timestamp: new Date(),
        id: Math.random().toString(36).substr(2, 9)
      });
    });

    // Handle heartbeat
    newSocket.on('heartbeat', (data) => {
      console.log('💓 Heartbeat:', data);
      setLastMessage({
        type: 'heartbeat',
        data,
        timestamp: new Date(),
        id: Math.random().toString(36).substr(2, 9)
      });
    });

    // Generic message handler for any unhandled events
    newSocket.onAny((eventName, data) => {
      const knownEvents = [
        'connect', 'disconnect', 'connect_error', 'status',
        'new_threat_event', 'esp32_threat_detected', 'usb_event_detected',
        'login_threat_detected', 'stats_update', 'esp32_status_update',
        'threat_deleted', 'threat_alert', 'heartbeat'
      ];
      
      if (!knownEvents.includes(eventName)) {
        console.log(`📨 Unknown event ${eventName}:`, data);
        setLastMessage({
          type: eventName,
          data,
          timestamp: new Date(),
          id: Math.random().toString(36).substr(2, 9)
        });
      }
    });

    setSocket(newSocket);

    // Cleanup on unmount
    return () => {
      console.log('🔌 Cleaning up Socket.IO connection');
      newSocket.close();
    };
  }, []);

  // Send message function
  const sendMessage = (type, data) => {
    if (socket && isConnected) {
      console.log(`📤 Sending ${type}:`, data);
      socket.emit(type, data);
    } else {
      console.warn('Cannot send message: Socket.IO not connected');
    }
  };

  // Request stats update
  const requestStats = () => {
    sendMessage('request_stats', {});
  };

  // Ping server
  const ping = () => {
    sendMessage('ping', { timestamp: new Date().toISOString() });
  };

  const value = {
    socket,
    isConnected,
    lastMessage,
    connectionCount,
    sendMessage,
    requestStats,
    ping
  };

  return (
    <WebSocketContext.Provider value={value}>
      {children}
    </WebSocketContext.Provider>
  );
};
