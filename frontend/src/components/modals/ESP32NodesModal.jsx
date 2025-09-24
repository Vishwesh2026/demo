import React, { useState, useEffect, } from 'react';
import { Modal, Button, Table, Badge, Spin } from 'antd';
import { WifiOutlined, DisconnectOutlined } from '@ant-design/icons';


const ESP32NodesModal = ({ visible, onClose, socket }) => {
  const [nodes, setNodes] = useState([]);
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState({ online: 0, total: 0 });

  const fetchNodes = async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/esp32/nodes');
      const data = await response.json();
      
      if (data.success) {
        setNodes(data.devices || []);
        setStats({
          online: data.online_count || 0,
          total: data.total_count || 0
        });
      } else {
        console.error('Failed to fetch ESP32 nodes:', data.error);
      }
    } catch (error) {
      console.error('Error fetching ESP32 nodes:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (visible) {
      fetchNodes();
    }
  }, [visible]);

  // Listen for real-time ESP32 node updates
  useEffect(() => {
    if (socket && visible) {
      const handleNodesUpdate = (data) => {
        console.log('📡 ESP32 nodes update received:', data);
        setNodes(data.devices || []);
        setStats({
          online: data.online_count || 0,
          total: data.total_count || 0
        });
      };

      socket.on('esp32_nodes_update', handleNodesUpdate);

      return () => {
        socket.off('esp32_nodes_update', handleNodesUpdate);
      };
    }
  }, [socket, visible]);

  const columns = [
    {
      title: 'Node ID',
      dataIndex: 'nodeId',
      key: 'nodeId',
      render: (text) => <strong>{text}</strong>,
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status) => (
        <Badge
          status={status === 'online' ? 'success' : 'error'}
          text={status === 'online' ? 'Online' : 'Offline'}
        />
      ),
    },
    {
      title: 'MAC Address',
      dataIndex: 'macAddress',
      key: 'macAddress',
      render: (text) => text || 'Unknown',
    },
    {
      title: 'IP Address',
      dataIndex: 'ipAddress',
      key: 'ipAddress',
      render: (text) => text || 'Unknown',
    },
    {
      title: 'Connection Type',
      dataIndex: 'connectionType',
      key: 'connectionType',
      render: (type) => (
        <Badge
          icon={type === 'websocket' ? <WifiOutlined /> : <DisconnectOutlined />}
          text={type || 'HTTP'}
        />
      ),
    },
    {
      title: 'Last Seen',
      dataIndex: 'last_seen',
      key: 'last_seen',
      render: (timestamp) => {
        if (!timestamp) return 'Never';
        const date = new Date(timestamp * 1000);
        return date.toLocaleString();
      },
    },
  ];

  return (
    <Modal
      title={
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <WifiOutlined style={{ color: '#1890ff' }} />
          ESP32 Security Nodes
          <Badge count={stats.online} style={{ backgroundColor: '#52c41a' }} />
        </div>
      }
      visible={visible}
      onCancel={onClose}
      footer={[
        <Button key="refresh" onClick={fetchNodes} loading={loading}>
          Refresh
        </Button>,
        <Button key="close" type="primary" onClick={onClose}>
          Close
        </Button>,
      ]}
      width={800}
    >
      <div style={{ marginBottom: '16px' }}>
        <div style={{ display: 'flex', gap: '20px' }}>
          <div>
            <strong>Online Nodes: </strong>
            <Badge count={stats.online} style={{ backgroundColor: '#52c41a' }} />
          </div>
          <div>
            <strong>Total Nodes: </strong>
            <Badge count={stats.total} style={{ backgroundColor: '#1890ff' }} />
          </div>
        </div>
      </div>

      <Spin spinning={loading}>
        <Table
          columns={columns}
          dataSource={nodes}
          rowKey="nodeId"
          size="small"
          pagination={false}
          locale={{
            emptyText: 'No ESP32 nodes detected. Make sure your ESP32 devices are connected and reporting to the backend.',
          }}
        />
      </Spin>
    </Modal>
  );
};

export default ESP32NodesModal;