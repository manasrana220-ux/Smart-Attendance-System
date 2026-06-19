import React, { useState, useEffect } from 'react';
import { API_URL } from '../../App';

const SyncDashboard = ({ token }) => {
  const [syncStatus, setSyncStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [error, setError] = useState('');

  const fetchSyncStatus = async () => {
    try {
      const res = await fetch(`${API_URL}/api/employee/sync/status`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await res.json();
      if (data.success) {
        setSyncStatus(data.status);
      } else {
        setError(data.message || 'Failed to fetch sync status');
      }
    } catch (err) {
      setError('Could not connect to local sync daemon.');
      // Fallback offline mock state for UI purposes
      setSyncStatus({
        internet_connected: navigator.onLine,
        last_synced: 'Unknown',
        pending_uploads: 0,
        pending_downloads: 0,
        failed_records: 0,
        conflict_records: 0,
        daemon_status: 'Offline'
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSyncStatus();
    const interval = setInterval(fetchSyncStatus, 5000); // Live poll every 5s
    return () => clearInterval(interval);
  }, [token]);

  const handleSyncNow = async () => {
    setSyncing(true);
    try {
      await fetch(`${API_URL}/api/employee/sync/trigger`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      // Give it a second to process
      setTimeout(fetchSyncStatus, 1500);
    } catch (err) {
      alert('Failed to trigger sync');
    } finally {
      setTimeout(() => setSyncing(false), 1500);
    }
  };

  if (loading) return <div style={{ textAlign: 'center', padding: '40px' }}>Loading synchronization data...</div>;

  return (
    <div className="glass-card" style={{ padding: '30px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '30px' }}>
        <div>
          <h2 style={{ marginBottom: '5px' }}>Data Synchronization</h2>
          <p style={{ color: 'var(--text-secondary)' }}>Monitor and manage your offline-first cloud backups.</p>
        </div>
        <div style={{ display: 'flex', gap: '10px' }}>
          <button 
            className="btn btn-primary" 
            onClick={handleSyncNow}
            disabled={syncing || !syncStatus?.internet_connected}
            style={{ display: 'flex', alignItems: 'center', gap: '8px' }}
          >
            {syncing ? 'Syncing...' : 'Sync Now'}
          </button>
          {syncStatus?.failed_records > 0 && (
            <button className="btn btn-secondary" style={{ borderColor: 'var(--error)', color: 'var(--error)' }}>
              Retry Failed
            </button>
          )}
        </div>
      </div>

      {error && !syncStatus && <div className="badge error" style={{ padding: '10px', marginBottom: '20px' }}>{error}</div>}

      {syncStatus && (
        <>
          {/* Status Overview Grid */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '20px', marginBottom: '30px' }}>
            <div style={{ padding: '20px', background: 'rgba(255,255,255,0.03)', borderRadius: '10px', border: '1px solid var(--border)' }}>
              <div style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '10px' }}>Internet Status</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '1.2rem', fontWeight: 'bold' }}>
                <span style={{ width: '12px', height: '12px', borderRadius: '50%', background: syncStatus.internet_connected ? 'var(--success)' : 'var(--error)' }}></span>
                {syncStatus.internet_connected ? 'Online' : 'Offline'}
              </div>
            </div>
            
            <div style={{ padding: '20px', background: 'rgba(255,255,255,0.03)', borderRadius: '10px', border: '1px solid var(--border)' }}>
              <div style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '10px' }}>Sync Daemon</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '1.2rem', fontWeight: 'bold' }}>
                <span style={{ width: '12px', height: '12px', borderRadius: '50%', background: syncStatus.daemon_status === 'Active' ? 'var(--success)' : 'var(--warning)' }}></span>
                {syncStatus.daemon_status}
              </div>
            </div>

            <div style={{ padding: '20px', background: 'rgba(255,255,255,0.03)', borderRadius: '10px', border: '1px solid var(--border)' }}>
              <div style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '10px' }}>Last Successful Sync</div>
              <div style={{ fontSize: '1.1rem', fontWeight: 'bold' }}>{syncStatus.last_synced}</div>
            </div>
          </div>

          {/* Queues Section */}
          <h3 style={{ marginBottom: '15px' }}>Queue Status</h3>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '15px' }}>
            <div style={{ padding: '15px', background: 'rgba(59,130,246,0.05)', borderRadius: '8px', borderLeft: '4px solid #3b82f6', display: 'flex', justifyContent: 'space-between' }}>
              <span>Pending Uploads</span>
              <span style={{ fontWeight: 'bold' }}>{syncStatus.pending_uploads}</span>
            </div>
            <div style={{ padding: '15px', background: 'rgba(16,185,129,0.05)', borderRadius: '8px', borderLeft: '4px solid #10b981', display: 'flex', justifyContent: 'space-between' }}>
              <span>Pending Downloads</span>
              <span style={{ fontWeight: 'bold' }}>{syncStatus.pending_downloads}</span>
            </div>
            <div style={{ padding: '15px', background: 'rgba(239,68,68,0.05)', borderRadius: '8px', borderLeft: '4px solid var(--error)', display: 'flex', justifyContent: 'space-between' }}>
              <span>Failed Records</span>
              <span style={{ fontWeight: 'bold', color: 'var(--error)' }}>{syncStatus.failed_records}</span>
            </div>
            <div style={{ padding: '15px', background: 'rgba(245,158,11,0.05)', borderRadius: '8px', borderLeft: '4px solid #f59e0b', display: 'flex', justifyContent: 'space-between' }}>
              <span>Conflict Records</span>
              <span style={{ fontWeight: 'bold', color: '#f59e0b' }}>{syncStatus.conflict_records}</span>
            </div>
          </div>
        </>
      )}
    </div>
  );
};

export default SyncDashboard;
