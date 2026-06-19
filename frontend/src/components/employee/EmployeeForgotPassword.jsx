import React, { useState } from 'react';
import { API_URL } from '../../App';

const EmployeeForgotPassword = ({ onNavigateToLogin, onNavigateToOTP }) => {
  const [emailOrId, setEmailOrId] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!emailOrId.trim()) return;

    setLoading(true);
    setError('');

    try {
      const response = await fetch(`${API_URL}/api/employee/forgot-password`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email_or_id: emailOrId.trim() })
      });

      const data = await response.json();

      if (response.ok && data.success) {
        // Send to OTP page, noting user ID, email, purpose, type
        onNavigateToOTP({
          userId: data.employee_id,
          email: data.email,
          purpose: 'Forgot Password',
          userType: 'Employee'
        });
      } else {
        setError(data.message || 'Employee ID or email not found');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container glass-card" style={{ maxWidth: '400px', margin: '100px auto', padding: '40px' }}>
      <h2 style={{ textAlign: 'center', marginBottom: '10px' }}>Forgot Password</h2>
      <p style={{ textAlign: 'center', color: 'var(--text-secondary)', marginBottom: '30px', fontSize: '0.95rem' }}>
        Enter your Employee ID or registered Email Address to receive a verification OTP.
      </p>

      {error && (
        <div className="badge error" style={{ padding: '10px', marginBottom: '20px', textAlign: 'center', width: '100%', display: 'block' }}>
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        <div className="form-group">
          <label className="form-label">Employee ID or Email</label>
          <input
            type="text"
            className="form-input"
            placeholder="e.g. EMP101 or user@company.com"
            value={emailOrId}
            onChange={(e) => setEmailOrId(e.target.value)}
            required
            disabled={loading}
          />
        </div>

        <button type="submit" className="btn btn-primary" disabled={loading}>
          {loading ? 'Sending OTP...' : 'Send Verification OTP'}
        </button>
      </form>

      <div style={{ marginTop: '25px', textAlign: 'center', borderTop: '1px solid var(--border)', paddingTop: '15px' }}>
        <button type="button" style={{ background: 'none', border: 'none', color: 'var(--primary)', cursor: 'pointer', fontSize: '0.9rem', fontWeight: 600, textDecoration: 'underline' }} onClick={onNavigateToLogin}>
          Back to Login
        </button>
      </div>
    </div>
  );
};

export default EmployeeForgotPassword;
