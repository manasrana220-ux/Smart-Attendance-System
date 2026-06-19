import React, { useState, useEffect } from 'react';
import { API_URL } from '../../App';

const EmployeeDevices = ({ token }) => {
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchDevices();
  }, []);

  const fetchDevices = async () => {
    try {
      // Mocking cloud request since the local DB handles offline storage
      const res = await fetch(`${API_URL}/api/employee/devices`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await res.json();
      if (data.success) {
        setDevices(data.devices || []);
      } else {
        setError(data.message || 'Failed to fetch devices');
      }
    } catch (err) {
      setError('Could not connect to server.');
    } finally {
      setLoading(false);
    }
  };

  const handleRenameDevice = async (sessionId, newName) => {
    try {
      const res = await fetch(`${API_URL}/api/employee/devices/rename`, {
        method: 'POST',
        headers: { 
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ session_id: sessionId, new_name: newName })
      });
      const data = await res.json();
      if (data.success) {
        setDevices(devices.map(d => d.Session_ID === sessionId ? { ...d, Device_Name: newName } : d));
      } else {
        alert(data.message || 'Failed to rename device');
      }
    } catch (err) {
      alert('Could not connect to server.');
    }
  };

  const handleLogoutDevice = async (sessionId) => {
    try {
      const res = await fetch(`${API_URL}/api/employee/devices/logout`, {
        method: 'POST',
        headers: { 
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ session_id: sessionId })
      });
      const data = await res.json();
      if (data.success) {
        setDevices(devices.map(d => d.Session_ID === sessionId ? { ...d, Status: 'Logged Out' } : d));
      } else {
        alert(data.message || 'Failed to logout device');
      }
    } catch (err) {
      alert('Could not connect to server.');
    }
  };

  if (loading) return <div style={{ textAlign: 'center', padding: '40px' }}>Loading devices...</div>;

  return (
    <div className="glass-card" style={{ padding: '30px' }}>
      <h2 style={{ marginBottom: '10px' }}>Devices & Security</h2>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '30px' }}>
        Manage all devices that are currently logged into your Cloud Account.
      </p>

      {error && <div className="badge error" style={{ padding: '10px', marginBottom: '20px' }}>{error}</div>}

      <div style={{ display: 'grid', gap: '15px' }}>
        {devices.length === 0 ? (
          <p>No active sessions found.</p>
        ) : (
          devices.map((device, index) => (
            <div key={index} style={{ 
              display: 'flex', 
              justifyContent: 'space-between', 
              alignItems: 'center',
              padding: '15px', 
              background: 'rgba(255,255,255,0.03)', 
              border: '1px solid var(--border)',
              borderRadius: '10px'
            }}>
              <div>
                <h4 style={{ margin: '0 0 5px 0', display: 'flex', alignItems: 'center', gap: '10px' }}>
                  {device.Device_Name || device.Device || 'Unknown Device'}
                  <button 
                    onClick={() => {
                      const newName = prompt('Enter new device name:', device.Device_Name || device.Device);
                      if (newName) handleRenameDevice(device.Session_ID, newName);
                    }}
                    style={{ background: 'none', border: 'none', cursor: 'pointer', fontSize: '0.8rem', color: 'var(--primary)' }}
                  >
                    ✏️ Rename
                  </button>
                </h4>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', display: 'flex', gap: '15px' }}>
                  <span><strong style={{ color: 'var(--text-primary)' }}>IP:</strong> {device.IP_Address || 'N/A'}</span>
                  <span><strong style={{ color: 'var(--text-primary)' }}>Last Active:</strong> {device.Last_Active || device.Login_Time}</span>
                </div>
                <div style={{ marginTop: '8px' }}>
                  <span className={`badge ${device.Status === 'Active' ? 'success' : 'error'}`} style={{ padding: '4px 8px', fontSize: '0.75rem' }}>
                    {device.Status || 'Active'}
                  </span>
                </div>
              </div>
              
              {device.Status === 'Active' && (
                <button 
                  className="btn btn-secondary" 
                  onClick={() => handleLogoutDevice(device.Session_ID)}
                  style={{ borderColor: 'var(--error)', color: 'var(--error)' }}
                >
                  Logout
                </button>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default EmployeeDevices;
