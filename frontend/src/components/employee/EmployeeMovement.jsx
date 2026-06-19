import React, { useState, useEffect } from 'react';
import { API_URL } from '../../App';

const EmployeeMovement = ({ employee }) => {
  const [movements, setMovements] = useState([]);
  const [loading, setLoading] = useState(true);
  const [reason, setReason] = useState('');
  const [expectedReturn, setExpectedReturn] = useState('');
  const [remarks, setRemarks] = useState('');

  useEffect(() => {
    fetchMovements();
  }, []);

  const fetchMovements = async () => {
    try {
      const res = await fetch(`${API_URL}/api/employee/movement`, {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('employeeToken')}` }
      });
      const data = await res.json();
      if (data.success) setMovements(data.movements);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleRequest = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch(`${API_URL}/api/employee/movement/request`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('employeeToken')}`
        },
        body: JSON.stringify({ reason, expectedReturn, remarks })
      });
      const data = await res.json();
      if (data.success) {
        alert('Movement recorded successfully!');
        setReason('');
        setExpectedReturn('');
        setRemarks('');
        fetchMovements();
      } else {
        alert('Failed: ' + data.message);
      }
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="glass-card">
        <h3 style={{ marginBottom: '20px' }}>Request Outside Movement</h3>
        <form onSubmit={handleRequest} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div className="form-group">
            <label className="form-label">Reason for leaving office</label>
            <select className="form-input" value={reason} onChange={e => setReason(e.target.value)} required>
              <option value="">Select Reason...</option>
              <option value="Client Meeting">Client Meeting</option>
              <option value="Official Duty">Official Duty</option>
              <option value="Lunch Break">Lunch Break</option>
              <option value="Personal Work">Personal Work</option>
              <option value="Medical Emergency">Medical Emergency</option>
            </select>
          </div>
          <div className="form-group">
            <label className="form-label">Expected Return Time</label>
            <input type="time" className="form-input" value={expectedReturn} onChange={e => setExpectedReturn(e.target.value)} required />
          </div>
          <div className="form-group">
            <label className="form-label">Remarks (Optional)</label>
            <input type="text" className="form-input" value={remarks} onChange={e => setRemarks(e.target.value)} />
          </div>
          <button type="submit" className="btn btn-primary" style={{ alignSelf: 'flex-start' }}>Submit Request & Exit</button>
        </form>
      </div>

      <div className="glass-card">
        <h3 style={{ marginBottom: '20px' }}>Movement History</h3>
        <div className="table-container">
          <table className="custom-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Exit Time</th>
                <th>Return Time</th>
                <th>Reason</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {movements.map((mov, i) => (
                <tr key={i}>
                  <td>{mov.Date}</td>
                  <td>{mov.Exit_Time}</td>
                  <td>{mov.Return_Time || '-'}</td>
                  <td>{mov.Reason}</td>
                  <td><span className={`badge ${mov.Status === 'Inside' ? 'success' : 'warning'}`}>{mov.Status}</span></td>
                </tr>
              ))}
              {movements.length === 0 && <tr><td colSpan="5" style={{textAlign:'center'}}>No records found</td></tr>}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default EmployeeMovement;
