import React, { useState, useEffect } from 'react';
import { API_URL } from '../../App';

const AdminMovementManagement = () => {
  const [requests, setRequests] = useState([]);
  const [activeMovements, setActiveMovements] = useState([]);
  const [loading, setLoading] = useState(true);
  const [remarks, setRemarks] = useState({});

  const fetchMovements = async () => {
    try {
      const res = await fetch(`${API_URL}/api/admin/movements`);
      const data = await res.json();
      if (data.success) {
        setRequests(data.requests);
        setActiveMovements(data.active);
      }
    } catch (err) {
      console.error("Failed to fetch movements", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMovements();
  }, []);

  const handleUpdateStatus = async (requestId, status) => {
    try {
      const res = await fetch(`${API_URL}/api/admin/movements/update`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ request_id: requestId, status, remarks: remarks[requestId] || "" })
      });
      const data = await res.json();
      if (data.success) {
        setRequests(requests.map(r => r.Request_ID === requestId ? { ...r, Approval_Status: status } : r));
      } else {
        alert(data.message || 'Failed to update status');
      }
    } catch (err) {
      alert('Error connecting to server.');
    }
  };

  const handleMarkReturned = async (movementId) => {
    try {
      const res = await fetch(`${API_URL}/api/admin/movements/return`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ movement_id: movementId })
      });
      const data = await res.json();
      if (data.success) {
        setActiveMovements(activeMovements.map(m => m.Movement_ID === movementId ? { ...m, Status: 'Returned' } : m));
      } else {
        alert(data.message || 'Failed to update status');
      }
    } catch (err) {
      alert('Error connecting to server.');
    }
  };

  return (
    <div className="dashboard-content">
      <div className="glass-card" style={{ marginBottom: '20px' }}>
        <h2 style={{ margin: 0 }}>Office Movement Management</h2>
        <p style={{ color: 'var(--text-secondary)' }}>Track employees who are currently outside and manage pending movement requests.</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '20px' }}>
        
        {/* Pending Requests Section */}
        <div className="glass-card">
          <h3 style={{ marginBottom: '15px', color: 'var(--primary)' }}>Pending Requests</h3>
          {loading ? (
            <p style={{ textAlign: 'center' }}>Loading...</p>
          ) : requests.filter(r => r.Approval_Status === 'Pending').length === 0 ? (
            <p style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>No pending movement requests.</p>
          ) : (
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
                <thead>
                  <tr style={{ borderBottom: '2px solid rgba(0,0,0,0.1)' }}>
                    <th style={{ padding: '12px' }}>Employee</th>
                    <th style={{ padding: '12px' }}>Expected Return</th>
                    <th style={{ padding: '12px' }}>Reason</th>
                    <th style={{ padding: '12px' }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {requests.filter(r => r.Approval_Status === 'Pending').map(req => (
                    <tr key={req.Request_ID} style={{ borderBottom: '1px solid rgba(0,0,0,0.05)' }}>
                      <td style={{ padding: '12px' }}>
                        <div style={{ fontWeight: 500 }}>{req.Employee_Name}</div>
                        <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>{req.Employee_ID}</div>
                      </td>
                      <td style={{ padding: '12px' }}>{req.Expected_Return_Time}</td>
                      <td style={{ padding: '12px' }}>{req.Reason}</td>
                      <td style={{ padding: '12px' }}>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                          <input 
                            type="text" 
                            placeholder="Add remarks..." 
                            value={remarks[req.Request_ID] || ''} 
                            onChange={(e) => setRemarks({...remarks, [req.Request_ID]: e.target.value})}
                            style={{ padding: '6px', borderRadius: '4px', border: '1px solid #ddd', fontSize: '0.85rem' }}
                          />
                          <div style={{ display: 'flex', gap: '8px' }}>
                            <button 
                              onClick={() => handleUpdateStatus(req.Request_ID, 'Approved')}
                              style={{ padding: '6px 12px', background: 'var(--success)', color: 'white', border: 'none', borderRadius: '5px', cursor: 'pointer', flex: 1 }}
                            >
                              Approve
                            </button>
                            <button 
                              onClick={() => handleUpdateStatus(req.Request_ID, 'Rejected')}
                              style={{ padding: '6px 12px', background: 'var(--error)', color: 'white', border: 'none', borderRadius: '5px', cursor: 'pointer', flex: 1 }}
                            >
                              Reject
                            </button>
                          </div>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Active Outside Movements Section */}
        <div className="glass-card">
          <h3 style={{ marginBottom: '15px', color: 'var(--warning)' }}>Currently Outside</h3>
          {loading ? (
            <p style={{ textAlign: 'center' }}>Loading...</p>
          ) : activeMovements.filter(m => m.Status === 'Outside').length === 0 ? (
            <p style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>All employees are currently inside.</p>
          ) : (
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
                <thead>
                  <tr style={{ borderBottom: '2px solid rgba(0,0,0,0.1)' }}>
                    <th style={{ padding: '12px' }}>Employee</th>
                    <th style={{ padding: '12px' }}>Exit Time</th>
                    <th style={{ padding: '12px' }}>Reason</th>
                    <th style={{ padding: '12px' }}>Verification</th>
                  </tr>
                </thead>
                <tbody>
                  {activeMovements.filter(m => m.Status === 'Outside').map(mov => (
                    <tr key={mov.Movement_ID} style={{ borderBottom: '1px solid rgba(0,0,0,0.05)' }}>
                      <td style={{ padding: '12px' }}>
                        <div style={{ fontWeight: 500 }}>{mov.Employee_Name}</div>
                        <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>{mov.Employee_ID}</div>
                      </td>
                      <td style={{ padding: '12px', color: 'var(--error)', fontWeight: 500 }}>{mov.Exit_Time}</td>
                      <td style={{ padding: '12px' }}>{mov.Reason}</td>
                      <td style={{ padding: '12px' }}>
                        <span style={{ fontSize: '0.85rem', padding: '4px 8px', background: 'rgba(0,0,0,0.05)', borderRadius: '4px', display: 'block', marginBottom: '8px' }}>
                          {mov.Verification_Method}
                        </span>
                        <button 
                          onClick={() => handleMarkReturned(mov.Movement_ID)}
                          style={{ padding: '4px 8px', background: 'var(--primary)', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '0.8rem' }}
                        >
                          Mark Returned
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

      </div>
    </div>
  );
};

export default AdminMovementManagement;
