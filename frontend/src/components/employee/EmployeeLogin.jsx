import React, { useState } from 'react';
import { API_URL } from '../../App'; // Assuming API_URL is exported from App.jsx or defined globally

const EmployeeLogin = ({ onLoginSuccess, onNavigateToAdmin, onNavigateToRegister, onNavigateToForgotPassword }) => {
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    const username = e.target.elements.username.value;
    const password = e.target.elements.password.value;

    try {
      const response = await fetch(`${API_URL}/api/employee/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ username, password }),
      });

      const data = await response.json();

      if (data.success) {
        localStorage.setItem('employeeToken', data.token);
        onLoginSuccess(data.employee);
      } else {
        setError(data.message || 'Login failed');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container glass-card" style={{ maxWidth: '400px', margin: '100px auto', padding: '40px' }}>
      <h2 style={{ textAlign: 'center', marginBottom: '20px' }}>Employee Portal</h2>
      <p style={{ textAlign: 'center', color: 'var(--text-secondary)', marginBottom: '30px' }}>
        Login to manage your attendance, leaves, and office movements.
      </p>

      {error && (
        <div className="badge error" style={{ padding: '10px', marginBottom: '20px', textAlign: 'center', width: '100%' }}>
          {error}
        </div>
      )}

      <form onSubmit={handleLogin} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        <div className="form-group">
          <label className="form-label">Employee ID or Username</label>
          <input
            type="text"
            name="username"
            className="form-input"
            placeholder="Enter your Employee ID"
            required
          />
        </div>

        <div className="form-group">
          <label className="form-label">Password</label>
          <input
            type="password"
            name="password"
            className="form-input"
            placeholder="Enter your password"
            required
          />
        </div>

        <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '5px', marginBottom: '10px' }}>
          <button
            type="button"
            style={{
              background: 'none',
              border: 'none',
              color: 'var(--primary)',
              cursor: 'pointer',
              fontSize: '0.85rem',
              fontWeight: 500,
              textDecoration: 'underline',
              padding: 0
            }}
            onClick={onNavigateToForgotPassword}
          >
            Forgot Password?
          </button>
        </div>

        <button type="submit" className="btn btn-primary" disabled={loading} style={{ marginTop: '10px' }}>
          {loading ? 'Authenticating...' : 'Login'}
        </button>

        <div style={{ textAlign: 'center', marginTop: '5px' }}>
          <span style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>New employee? </span>
          <button
            type="button"
            style={{
              background: 'none',
              border: 'none',
              color: 'var(--primary)',
              cursor: 'pointer',
              fontSize: '0.9rem',
              fontWeight: 600,
              textDecoration: 'underline',
              padding: 0
            }}
            onClick={onNavigateToRegister}
          >
            Register here
          </button>
        </div>
      </form>

      <div style={{ marginTop: '30px', textAlign: 'center', borderTop: '1px solid var(--border)', paddingTop: '20px' }}>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '10px' }}>Are you an administrator?</p>
        <button type="button" className="btn btn-secondary" onClick={onNavigateToAdmin} style={{ width: '100%' }}>
          Admin Login
        </button>
      </div>
    </div>
  );
};

export default EmployeeLogin;
