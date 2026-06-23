import React, { useState, useEffect } from 'react';
import { API_URL } from '../../App';

const EmployeeAttendance = ({ employee }) => {
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAttendance();
  }, []);

  const fetchAttendance = async () => {
    try {
      const res = await fetch(`${API_URL}/api/employee/attendance`, {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('employeeToken')}` }
      });
      const data = await res.json();
      if (data.success) setRecords(data.records);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="glass-card">
      <h3 style={{ marginBottom: '20px' }}>Monthly Attendance Report</h3>
      
      {loading ? <p>Loading records...</p> : (
        <div className="table-container">
          {records.length === 0 ? (
            <p>No attendance records found.</p>
          ) : (
            <table className="custom-table">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Time</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {records.map((rec, i) => (
                  <tr key={i}>
                    <td>{rec.Date}</td>
                    <td>{rec.Time}</td>
                    <td>
                      <span style={{
                        padding: '4px 10px',
                        borderRadius: '20px',
                        fontSize: '0.85rem',
                        fontWeight: 500,
                        background: (rec.Status === 'Present' || rec.Status === 'IN') ? 'rgba(16, 185, 129, 0.1)' : 
                                  rec.Status === 'IN_RETURN' ? 'rgba(59, 130, 246, 0.1)' : 'rgba(239, 68, 68, 0.1)',
                        color: (rec.Status === 'Present' || rec.Status === 'IN') ? '#10b981' : 
                               rec.Status === 'IN_RETURN' ? '#3b82f6' : '#ef4444'
                      }}>
                        {rec.Status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
};

export default EmployeeAttendance;
