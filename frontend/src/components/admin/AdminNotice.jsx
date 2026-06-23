import React, { useState, useEffect } from 'react';
import { API_URL } from '../../App';

const AdminNotice = () => {
  const [notices, setNotices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [title, setTitle] = useState('');
  const [message, setMessage] = useState('');
  const [publishing, setPublishing] = useState(false);
  const [error, setError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');

  const fetchNotices = async () => {
    try {
      const res = await fetch(`${API_URL}/api/admin/notices`);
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

  const handlePublish = async (e) => {
    e.preventDefault();
    if (!title.trim() || !message.trim()) {
      alert('Please fill out all fields.');
      return;
    }

    setPublishing(true);
    setError('');
    setSuccessMsg('');

    try {
      const res = await fetch(`${API_URL}/api/admin/notices`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title, message })
      });
      const data = await res.json();
      if (data.success) {
        setSuccessMsg('Notice published successfully to all employees!');
        setTitle('');
        setMessage('');
        fetchNotices();
      } else {
        setError(data.message || 'Failed to publish notice');
      }
    } catch (err) {
      setError('Could not connect to server.');
    } finally {
      setPublishing(false);
    }
  };

  const handleDelete = async (noticeId) => {
    if (!confirm('Are you sure you want to delete this notice?')) return;

    try {
      const res = await fetch(`${API_URL}/api/admin/notices/${noticeId}`, {
        method: 'DELETE'
      });
      const data = await res.json();
      if (data.success) {
        setNotices(notices.filter(n => n.Notice_ID !== noticeId));
      } else {
        alert(data.message || 'Failed to delete notice');
      }
    } catch (err) {
      alert('Could not connect to server.');
    }
  };

  return (
    <div className="dashboard-content" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(350px, 1fr))', gap: '24px', alignItems: 'start' }}>
      
      {/* Publish Notice Section */}
      <div className="glass-card" style={{ padding: '30px' }}>
        <h3 style={{ marginBottom: '8px', color: 'var(--primary)', display: 'flex', alignItems: 'center', gap: '10px' }}>
          📢 Broadcast New Notice
        </h3>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '24px', fontSize: '0.9rem' }}>
          Publish an official notice. All employees will receive this instantly on their dashboard.
        </p>

        {error && <div className="badge error" style={{ padding: '10px', marginBottom: '20px', display: 'block' }}>{error}</div>}
        {successMsg && <div className="badge success" style={{ padding: '10px', marginBottom: '20px', display: 'block' }}>{successMsg}</div>}

        <form onSubmit={handlePublish} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div className="form-group">
            <label className="form-label">Notice Title</label>
            <input 
              type="text" 
              className="form-input" 
              placeholder="e.g., Office Holiday Announcement"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Message Details</label>
            <textarea 
              className="form-input" 
              placeholder="Write the details of the announcement here..."
              rows="6"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              style={{ resize: 'vertical', minHeight: '120px' }}
              required
            />
          </div>

          <button 
            type="submit" 
            className="btn btn-primary" 
            disabled={publishing}
            style={{ padding: '10px', marginTop: '10px' }}
          >
            {publishing ? 'Publishing...' : 'Broadcast Notice'}
          </button>
        </form>
      </div>

      {/* Notice Board History Section */}
      <div className="glass-card" style={{ padding: '30px' }}>
        <h3 style={{ marginBottom: '8px', color: 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '10px' }}>
          📋 Notice History
        </h3>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '24px', fontSize: '0.9rem' }}>
          Manage previously broadcasted announcements.
        </p>

        {loading ? (
          <p style={{ textAlign: 'center', padding: '20px' }}>Loading announcements...</p>
        ) : notices.length === 0 ? (
          <p style={{ textAlign: 'center', padding: '20px', color: 'var(--text-secondary)' }}>No notices published yet.</p>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', maxHeight: '500px', overflowY: 'auto', paddingRight: '8px' }}>
            {notices.map((notice) => (
              <div key={notice.Notice_ID} style={{ 
                padding: '16px', 
                background: 'rgba(255,255,255,0.02)', 
                border: '1px solid var(--border)', 
                borderRadius: '12px',
                position: 'relative'
              }}>
                <button 
                  onClick={() => handleDelete(notice.Notice_ID)}
                  style={{ 
                    position: 'absolute', 
                    top: '12px', 
                    right: '12px', 
                    background: 'none', 
                    border: 'none', 
                    color: 'var(--error)', 
                    cursor: 'pointer',
                    fontSize: '1rem' 
                  }}
                  title="Delete Notice"
                >
                  🗑️
                </button>
                <h4 style={{ margin: '0 0 6px 0', paddingRight: '24px', color: 'var(--text-primary)', fontSize: '1.05rem', fontWeight: 600 }}>
                  {notice.Title}
                </h4>
                <p style={{ 
                  margin: '0 0 12px 0', 
                  fontSize: '0.9rem', 
                  color: 'var(--text-secondary)', 
                  lineHeight: '1.4',
                  whiteSpace: 'pre-wrap'
                }}>
                  {notice.Message}
                </p>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'flex', justifyContent: 'space-between' }}>
                  <span>Posted by: <strong>{notice.Created_By}</strong></span>
                  <span>{new Date(notice.Created_Time).toLocaleString()}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

    </div>
  );
};

export default AdminNotice;
