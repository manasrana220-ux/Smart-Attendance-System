import React, { useState, useEffect } from 'react';
import { API_URL } from '../../App';

const EmployeeLeave = ({ employee }) => {
  const [leaves, setLeaves] = useState([]);
  const [type, setType] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [reason, setReason] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchLeaves();
  }, []);

  const fetchLeaves = async () => {
    try {
      const res = await fetch(`${API_URL}/api/employee/leave`, {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('employeeToken')}` }
      });
      const data = await res.json();
      if (data.success) setLeaves(data.leaves);
    } catch (err) {
      console.error(err);
    }
  };

  const handleApply = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/employee/leave/apply`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('employeeToken')}`
        },
        body: JSON.stringify({ type, startDate, endDate, reason })
      });
      const data = await res.json();
      if (data.success) {
        alert('Leave applied successfully!');
        setType(''); setStartDate(''); setEndDate(''); setReason('');
        fetchLeaves();
      } else {
        alert('Failed: ' + data.message);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="glass-card">
        <h3 style={{ marginBottom: '20px' }}>Apply for Leave</h3>
        <form onSubmit={handleApply} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div className="form-group">
            <label className="form-label">Leave Type</label>
            <select className="form-input" value={type} onChange={e => setType(e.target.value)} required>
              <option value="">Select Type...</option>
              <option value="Casual Leave">Casual Leave</option>
              <option value="Sick Leave">Sick Leave</option>
              <option value="Emergency Leave">Emergency Leave</option>
              <option value="Half Day Leave">Half Day Leave</option>
            </select>
          </div>
          <div className="form-grid">
            <div className="form-group">
              <label className="form-label">Start Date</label>
              <input type="date" className="form-input" value={startDate} onChange={e => setStartDate(e.target.value)} required />
            </div>
            <div className="form-group">
              <label className="form-label">End Date</label>
              <input type="date" className="form-input" value={endDate} onChange={e => setEndDate(e.target.value)} required />
            </div>
          </div>
          <div className="form-group">
            <label className="form-label">Reason</label>
            <textarea className="form-input" value={reason} onChange={e => setReason(e.target.value)} required style={{ minHeight: '80px', resize: 'vertical' }}></textarea>
          </div>
          <button type="submit" className="btn btn-primary" style={{ alignSelf: 'flex-start' }} disabled={loading}>
            {loading ? 'Applying...' : 'Submit Application'}
          </button>
        </form>
      </div>

      <div className="glass-card">
        <h3 style={{ marginBottom: '20px' }}>Leave History</h3>
        <div className="table-container">
          <table className="custom-table">
            <thead>
              <tr>
                <th>Type</th>
                <th>From</th>
                <th>To</th>
                <th>Reason</th>
                <th>Status</th>
                <th>Admin Remarks</th>
              </tr>
            </thead>
            <tbody>
              {leaves.map((lv, i) => (
                <tr key={i}>
                  <td>{lv.Leave_Type}</td>
                  <td>{lv.Start_Date}</td>
                  <td>{lv.End_Date}</td>
                  <td>{lv.Reason}</td>
                  <td>
                    <span className={`badge ${lv.Status === 'Approved' ? 'success' : lv.Status === 'Rejected' ? 'error' : 'warning'}`}>
                      {lv.Status}
                    </span>
                  </td>
                  <td style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', maxWidth: '150px' }}>
                    {lv.Admin_Remarks || '-'}
                  </td>
                </tr>
              ))}
              {leaves.length === 0 && <tr><td colSpan="6" style={{textAlign:'center'}}>No leaves applied yet</td></tr>}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default EmployeeLeave;
