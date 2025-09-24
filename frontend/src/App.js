import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import './App.css';

// Components - FIXED IMPORTS
import Dashboard from './components/dashboard/Dashboard';
import ThreatDetails from './components/dashboard/ThreatDetails';
import ESP32Status from './components/dashboard/ESP32Status';
import Analytics from './components/dashboard/Analytics';
import Layout from './components/Layout';

// Providers
import { WebSocketProvider } from './hooks/useWebSocket';


function App() {
  return (
    <WebSocketProvider>
      <Router>
        <div className="App min-h-screen bg-gray-50">
          <Layout>
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/threats/:id" element={<ThreatDetails />} />
              <Route path="/esp32" element={<ESP32Status />} />
              <Route path="/analytics" element={<Analytics />} />
            </Routes>
          </Layout>
          <Toaster 
            position="top-right"
            toastOptions={{
              duration: 4000,
              style: {
                background: '#363636',
                color: '#fff',
              },
            }}
          />
        </div>
      </Router>
    </WebSocketProvider>
  );
}

export default App;