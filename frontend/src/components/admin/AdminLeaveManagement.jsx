import React, { useState, useEffect } from 'react';
import { API_URL } from '../../App';

const AdminLeaveManagement = () => {
  const [leaves, setLeaves] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('All');
  const [remarks, setRemarks] = useState({});

  const fetchLeaves = async () => {
    try {
      const res = await fetch(`${API_URL}/api/admin/leaves`);
      const data = await res.json();
      if (data.success) {
        setLeaves(data.leaves);
      }
    } catch (err) {
      console.error("Failed to fetch leaves", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLeaves();
  }, []);

  const handleUpdateStatus = async (leaveId, status) => {
    try {
      const res = await fetch(`${API_URL}/api/admin/leaves/update`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ leave_id: leaveId, status, remarks: remarks[leaveId] || "" })
      });
      const data = await res.json();
      if (data.success) {
        // Optimistically update UI
        setLeaves(leaves.map(l => l.Leave_ID === leaveId ? { ...l, Status: status, Admin_Remarks: remarks[leaveId] || "" } : l));
      } else {
        alert(data.message || 'Failed to update status');
      }
    } catch (err) {
      alert('Error connecting to server.');
    }
  };

  const filteredLeaves = filter === 'All' ? leaves : leaves.filter(l => l.Status === filter);

  return (
    <div className="dashboard-content">
      <div className="glass-card" style={{ marginBottom: '20px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2 style={{ margin: 0 }}>Leave Requests Management</h2>
          <select 
            value={filter} 
            onChange={(e) => setFilter(e.target.value)}
            style={{ padding: '8px 16px', borderRadius: '8px', border: '1px solid rgba(0,0,0,0.1)' }}
          >
            <option value="All">All Requests</option>
            <option value="Pending">Pending</option>
            <option value="Approved">Approved</option>
            <option value="Rejected">Rejected</option>
          </select>
        </div>
      </div>

      <div className="glass-card">
        {loading ? (
          <p style={{ textAlign: 'center', padding: '20px' }}>Loading requests...</p>
        ) : filteredLeaves.length === 0 ? (
          <p style={{ textAlign: 'center', padding: '20px', color: 'var(--text-secondary)' }}>No leave requests found.</p>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
              <thead>
                <tr style={{ borderBottom: '2px solid rgba(0,0,0,0.1)' }}>
                  <th style={{ padding: '12px', color: 'var(--text-secondary)' }}>Employee</th>
                  <th style={{ padding: '12px', color: 'var(--text-secondary)' }}>Type</th>
                  <th style={{ padding: '12px', color: 'var(--text-secondary)' }}>Dates</th>
                  <th style={{ padding: '12px', color: 'var(--text-secondary)' }}>Reason</th>
                  <th style={{ padding: '12px', color: 'var(--text-secondary)' }}>Status</th>
                  <th style={{ padding: '12px', color: 'var(--text-secondary)' }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredLeaves.map(leave => (
                  <tr key={leave.Leave_ID} style={{ borderBottom: '1px solid rgba(0,0,0,0.05)' }}>
                    <td style={{ padding: '12px' }}>
                      <div style={{ fontWeight: 500 }}>{leave.Employee_Name}</div>
                      <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>{leave.Employee_ID}</div>
                    </td>
                    <td style={{ padding: '12px' }}>{leave.Leave_Type}</td>
                    <td style={{ padding: '12px' }}>
                      {leave.Start_Date} <br/> to <br/> {leave.End_Date}
                    </td>
                    <td style={{ padding: '12px', maxWidth: '200px' }}>
                      <div style={{ overflow: 'hidden', textOverflow: 'ellipsis', display: '-webkit-box', WebkitLineClamp: 3, WebkitBoxOrient: 'vertical' }}>
                        {leave.Reason}
                      </div>
                    </td>
                    <td style={{ padding: '12px' }}>
                      <span style={{
                        padding: '4px 10px',
                        borderRadius: '20px',
                        fontSize: '0.85rem',
                        fontWeight: 500,
                        background: leave.Status === 'Approved' ? 'rgba(16, 185, 129, 0.1)' : 
                                  leave.Status === 'Rejected' ? 'rgba(239, 68, 68, 0.1)' : 'rgba(245, 158, 11, 0.1)',
                        color: leave.Status === 'Approved' ? '#10b981' : 
                               leave.Status === 'Rejected' ? '#ef4444' : '#f59e0b'
                      }}>
                        {leave.Status}
                      </span>
                    </td>
                    <td style={{ padding: '12px' }}>
                      {leave.Status === 'Pending' ? (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                          <input 
                            type="text" 
                            placeholder="Add remarks..." 
                            value={remarks[leave.Leave_ID] || ''} 
                            onChange={(e) => setRemarks({...remarks, [leave.Leave_ID]: e.target.value})}
                            style={{ padding: '6px', borderRadius: '4px', border: '1px solid #ddd', fontSize: '0.85rem' }}
                          />
                          <div style={{ display: 'flex', gap: '8px' }}>
                            <button 
                              onClick={() => handleUpdateStatus(leave.Leave_ID, 'Approved')}
                              style={{ padding: '6px 12px', background: 'var(--success)', color: 'white', border: 'none', borderRadius: '5px', cursor: 'pointer', flex: 1 }}
                            >
                              Approve
                            </button>
                            <button 
                              onClick={() => handleUpdateStatus(leave.Leave_ID, 'Rejected')}
                              style={{ padding: '6px 12px', background: 'var(--error)', color: 'white', border: 'none', borderRadius: '5px', cursor: 'pointer', flex: 1 }}
                            >
                              Reject
                            </button>
                          </div>
                        </div>
                      ) : (
                        <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                          {leave.Admin_Remarks ? `Remarks: ${leave.Admin_Remarks}` : 'No remarks'}
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default AdminLeaveManagement;
