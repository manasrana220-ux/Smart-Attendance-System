import React, { useState, useEffect } from 'react';
import { API_URL } from '../../App';
import EmployeeAttendance from './EmployeeAttendance';
import EmployeeMovement from './EmployeeMovement';
import EmployeeLeave from './EmployeeLeave';
import EmployeeDevices from './EmployeeDevices';
import SyncDashboard from './SyncDashboard';
import NotificationBell from './NotificationBell';

const EmployeeDashboard = ({ employee, onLogout }) => {
  const [currentTab, setCurrentTab] = useState('personal_dashboard');
  const [dashboardData, setDashboardData] = useState(null);
  const [analytics, setAnalytics] = useState(null);

  useEffect(() => {
    // Fetch personal dashboard data
    const fetchDashboard = async () => {
      try {
        const [dashRes, aiRes] = await Promise.all([
          fetch(`${API_URL}/api/employee/dashboard`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('employeeToken')}` }
          }),
          fetch(`${API_URL}/api/employee/analytics`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('employeeToken')}` }
          })
        ]);
        const dashData = await dashRes.json();
        const aiData = await aiRes.json();
        
        if (dashData.success) setDashboardData(dashData);
        if (aiData.success) setAnalytics(aiData.analytics);
      } catch (err) {
        console.error(err);
      }
    };
    fetchDashboard();
  }, []);

  return (
    <div className="app-container">
      {/* Sidebar menu */}
      <aside className="sidebar">
        <div className="brand-section">
          <div className="brand-logo">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
          </div>
          <h1 className="brand-name">Employee Portal</h1>
        </div>
        
        <ul className="menu-list">
          <li>
            <div className={`menu-item ${currentTab === 'personal_dashboard' ? 'active' : ''}`} onClick={() => setCurrentTab('personal_dashboard')}>
              <span>📊 Dashboard</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'attendance' ? 'active' : ''}`} onClick={() => setCurrentTab('attendance')}>
              <span>📅 Monthly Report</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'movement' ? 'active' : ''}`} onClick={() => setCurrentTab('movement')}>
              <span>🏢 Office Movement</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'leave' ? 'active' : ''}`} onClick={() => setCurrentTab('leave')}>
              <span>🏖️ Leave Management</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'devices' ? 'active' : ''}`} onClick={() => setCurrentTab('devices')}>
              <span>🔒 Devices & Security</span>
            </div>
          </li>
          <li>
            <div className={`menu-item ${currentTab === 'sync' ? 'active' : ''}`} onClick={() => setCurrentTab('sync')}>
              <span>☁️ Cloud Sync</span>
            </div>
          </li>
        </ul>

        <div className="user-profile" style={{ marginTop: 'auto', padding: '20px', borderTop: '1px solid rgba(255,255,255,0.1)' }}>
          <div className="avatar" style={{ background: 'var(--primary)' }}>{(employee?.Username || employee?.Name || 'E').charAt(0).toUpperCase()}</div>
          <div className="user-info">
            <p className="user-name">{employee?.Username || employee?.Name}</p>
            <p className="user-role">{employee?.Designation || 'Employee'}</p>
          </div>
          <button className="logout-btn" onClick={() => {
            localStorage.removeItem('employeeToken');
            onLogout();
          }} title="Logout">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="main-content">
        <header className="page-header">
          <h2 className="page-title">
            {currentTab === 'personal_dashboard' && 'Personal Dashboard'}
            {currentTab === 'attendance' && 'Monthly Attendance Report'}
            {currentTab === 'movement' && 'Office Movement Tracking'}
            {currentTab === 'leave' && 'Leave Management'}
            {currentTab === 'devices' && 'Devices & Security'}
            {currentTab === 'sync' && 'Cloud Synchronization Status'}
          </h2>
          <div style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: '20px' }}>
            <NotificationBell token={localStorage.getItem('employeeToken')} />
            <div style={{ padding: '8px 16px', background: 'rgba(59, 130, 246, 0.1)', color: '#3b82f6', borderRadius: '20px', fontSize: '0.9rem', fontWeight: 500 }}>
              {new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })}
            </div>
          </div>
        </header>

        {currentTab === 'personal_dashboard' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
            <div className="glass-card" style={{ display: 'flex', gap: '24px', alignItems: 'center' }}>
              <div style={{ width: '80px', height: '80px', borderRadius: '50%', background: 'var(--primary)', color: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '2rem', fontWeight: 'bold' }}>
                {(employee?.Username || employee?.Name || 'E').charAt(0).toUpperCase()}
              </div>
              <div>
                <h3 style={{ fontSize: '1.5rem', marginBottom: '8px' }}>Welcome back, {employee?.Username || employee?.Name}!</h3>
                <p style={{ color: 'var(--text-secondary)' }}>{employee?.Designation || 'Employee'} • {employee?.Department || 'General'}</p>
              </div>
            </div>

            <div className="stats-grid">
              <div className="stat-card">
                <div className="stat-icon" style={{ background: 'rgba(59, 130, 246, 0.1)', color: '#3b82f6' }}>📅</div>
                <div className="stat-info">
                  <span className="stat-label">Today's Status</span>
                  <span className="stat-value">{dashboardData?.today_status || 'Checking...'}</span>
                </div>
              </div>
              <div className="stat-card">
                <div className="stat-icon" style={{ background: 'rgba(16, 185, 129, 0.1)', color: '#10b981' }}>📈</div>
                <div className="stat-info">
                  <span className="stat-label">Attendance Rate</span>
                  <span className="stat-value">{analytics ? `${analytics.Attendance_Score}%` : '...'}</span>
                </div>
              </div>
              <div className="stat-card">
                <div className="stat-icon" style={{ background: 'rgba(245, 158, 11, 0.1)', color: '#f59e0b' }}>🏖️</div>
                <div className="stat-info">
                  <span className="stat-label">Leave Balance</span>
                  <span className="stat-value">{dashboardData ? `${dashboardData.leave_balance} Days` : '...'}</span>
                </div>
              </div>
              <div className="stat-card">
                <div className="stat-icon" style={{ background: 'rgba(139, 92, 246, 0.1)', color: '#8b5cf6' }}>🏢</div>
                <div className="stat-info">
                  <span className="stat-label">Current Location</span>
                  <span className="stat-value">{dashboardData?.movement_status || 'Inside'}</span>
                </div>
              </div>
            </div>

            <div className="glass-card" style={{ background: 'linear-gradient(135deg, rgba(59,130,246,0.05) 0%, rgba(139,92,246,0.05) 100%)', border: '1px solid rgba(59,130,246,0.1)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '16px' }}>
                <span style={{ fontSize: '1.5rem' }}>✨</span>
                <h3 style={{ fontSize: '1.2rem', fontWeight: 600, color: 'var(--primary)' }}>AI Attendance Insights</h3>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '20px', marginBottom: '20px' }}>
                <div>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '4px' }}>Consistency</p>
                  <p style={{ fontSize: '1.1rem', fontWeight: 500 }}>{analytics?.Attendance_Trend || '-'}</p>
                </div>
                <div>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '4px' }}>Punctuality Score</p>
                  <p style={{ fontSize: '1.1rem', fontWeight: 500 }}>{analytics?.Punctuality_Score ? `${analytics.Punctuality_Score}%` : '-'}</p>
                </div>
                <div>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '4px' }}>Productivity Score</p>
                  <p style={{ fontSize: '1.1rem', fontWeight: 500 }}>{analytics?.Productivity_Score ? `${analytics.Productivity_Score}%` : '-'}</p>
                </div>
              </div>
              <div style={{ padding: '16px', background: 'rgba(255,255,255,0.05)', borderRadius: '8px', borderLeft: '4px solid var(--primary)' }}>
                <p style={{ fontWeight: 500, fontStyle: 'italic' }}>
                  " {analytics?.AI_Suggestions || 'Analyzing your attendance patterns...'} "
                </p>
              </div>
            </div>
          </div>
        )}

        {currentTab === 'attendance' && <EmployeeAttendance employee={employee} />}
        {currentTab === 'movement' && <EmployeeMovement employee={employee} />}
        {currentTab === 'leave' && <EmployeeLeave employee={employee} />}
        {currentTab === 'devices' && <EmployeeDevices token={localStorage.getItem('employeeToken')} />}
        {currentTab === 'sync' && <SyncDashboard token={localStorage.getItem('employeeToken')} />}

      </main>
    </div>
  );
};

export default EmployeeDashboard;
