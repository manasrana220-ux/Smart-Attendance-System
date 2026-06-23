import React, { useState, useEffect } from 'react';
import { API_URL } from '../../App';

const EmployeeNotice = ({ employee }) => {
  const [notices, setNotices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchNotices = async () => {
    try {
      const res = await fetch(`${API_URL}/api/employee/notices`, {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('employeeToken')}` }
      });
      const data = await res.json();
      if (data.success) {
        setNotices(data.notices || []);
      } else {
        setError(data.message || 'Failed to load notices');
      }
    } catch (err) {
      setError('Could not connect to server.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchNotices();
  }, []);

  if (loading) return <div style={{ textAlign: 'center', padding: '40px' }}>Loading notices...</div>;

  return (
    <div className="glass-card" style={{ padding: '30px' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '20px' }}>
        <span style={{ fontSize: '1.8rem' }}>📢</span>
        <div>
          <h2 style={{ margin: 0 }}>Notice Board</h2>
          <p style={{ color: 'var(--text-secondary)', margin: 0, fontSize: '0.9rem' }}>
            Official notices and broadcasts from the administration.
          </p>
        </div>
      </div>

      {error && <div className="badge error" style={{ padding: '10px', marginBottom: '20px', display: 'block' }}>{error}</div>}

      <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', marginTop: '20px' }}>
        {notices.length === 0 ? (
          <div style={{ 
            textAlign: 'center', 
            padding: '40px 20px', 
            background: 'rgba(255,255,255,0.01)', 
            border: '1px dashed var(--border)', 
            borderRadius: '12px',
            color: 'var(--text-secondary)'
          }}>
            No announcements at this time. Check back later for updates!
          </div>
        ) : (
          notices.map((notice) => (
            <div key={notice.Notice_ID} style={{ 
              padding: '20px', 
              background: 'rgba(255,255,255,0.02)', 
              border: '1px solid var(--border)', 
              borderRadius: '12px',
              borderLeft: '5px solid var(--primary)',
              boxShadow: 'var(--shadow-sm)'
            }}>
              <h4 style={{ margin: '0 0 8px 0', color: 'var(--text-primary)', fontSize: '1.1rem', fontWeight: 600 }}>
                {notice.Title}
              </h4>
              <p style={{ 
                margin: '0 0 16px 0', 
                fontSize: '0.95rem', 
                color: 'var(--text-secondary)', 
                lineHeight: '1.5',
                whiteSpace: 'pre-wrap'
              }}>
                {notice.Message}
              </p>
              <div style={{ 
                fontSize: '0.8rem', 
                color: 'var(--text-secondary)', 
                display: 'flex', 
                justifyContent: 'space-between',
                borderTop: '1px solid rgba(255,255,255,0.05)',
                paddingTop: '10px'
              }}>
                <span>Broadcasted by: <strong>{notice.Created_By}</strong></span>
                <span>{new Date(notice.Created_Time).toLocaleString()}</span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default EmployeeNotice;
