import React, { useState } from 'react';
import { API_URL } from '../../App';

const ResetPassword = ({ resetData, onNavigateToLogin }) => {
  const { userId, otpCode, userType } = resetData;
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');

  // Feedback
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);

  // Password Strength State
  const [passwordStrength, setPasswordStrength] = useState({
    length: false,
    upper: false,
    lower: false,
    number: false,
    special: false
  });

  const checkPasswordStrength = (pass) => {
    setPasswordStrength({
      length: pass.length >= 8,
      upper: /[A-Z]/.test(pass),
      lower: /[a-z]/.test(pass),
      number: /\d/.test(pass),
      special: /[!@#$%^&*(),.?":{}|<>]/.test(pass)
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    if (newPassword !== confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    const { length, upper, lower, number, special } = passwordStrength;
    if (!length || !upper || !lower || !number || !special) {
      setError('Password does not meet safety criteria');
      return;
    }

    setLoading(true);

    const url = userType === 'Admin'
      ? `${API_URL}/api/admin/reset-password`
      : `${API_URL}/api/employee/reset-password`;

    const payload = userType === 'Admin'
      ? { email: userId, otp_code: otpCode, new_password: newPassword, confirm_password: confirmPassword }
      : { user_id: userId, otp_code: otpCode, new_password: newPassword, confirm_password: confirmPassword };

    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const data = await response.json();

      if (response.ok && data.success) {
        setSuccess('Password updated successfully!');
        setTimeout(() => {
          alert('Password reset successfully! Please log in with your new password.');
          onNavigateToLogin();
        }, 1500);
      } else {
        setError(data.message || 'Failed to reset password');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container glass-card" style={{ maxWidth: '400px', margin: '100px auto', padding: '40px' }}>
      <h2 style={{ textAlign: 'center', marginBottom: '10px' }}>Reset Password</h2>
      <p style={{ textAlign: 'center', color: 'var(--text-secondary)', marginBottom: '30px', fontSize: '0.95rem' }}>
        Create a new secure password for your account.
      </p>

      {error && (
        <div className="badge error" style={{ padding: '10px', marginBottom: '20px', textAlign: 'center', width: '100%', display: 'block' }}>
          {error}
        </div>
      )}

      {success && (
        <div className="badge success" style={{ padding: '10px', marginBottom: '20px', textAlign: 'center', width: '100%', display: 'block' }}>
          {success}
        </div>
      )}

      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        <div className="form-group">
          <label className="form-label">New Password</label>
          <input
            type="password"
            className="form-input"
            placeholder="Enter new password"
            value={newPassword}
            onChange={(e) => {
              setNewPassword(e.target.value);
              checkPasswordStrength(e.target.value);
            }}
            required
            disabled={loading}
          />
          {/* Password strength indicators */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', marginTop: '10px', fontSize: '0.8rem' }}>
            <div style={{ color: passwordStrength.length ? 'var(--success)' : 'var(--text-secondary)' }}>
              {passwordStrength.length ? '✔' : '○'} At least 8 characters
            </div>
            <div style={{ color: passwordStrength.upper && passwordStrength.lower ? 'var(--success)' : 'var(--text-secondary)' }}>
              {passwordStrength.upper && passwordStrength.lower ? '✔' : '○'} Uppercase & lowercase letters
            </div>
            <div style={{ color: passwordStrength.number ? 'var(--success)' : 'var(--text-secondary)' }}>
              {passwordStrength.number ? '✔' : '○'} At least one digit
            </div>
            <div style={{ color: passwordStrength.special ? 'var(--success)' : 'var(--text-secondary)' }}>
              {passwordStrength.special ? '✔' : '○'} At least one special symbol
            </div>
          </div>
        </div>

        <div className="form-group">
          <label className="form-label">Confirm New Password</label>
          <input
            type="password"
            className="form-input"
            placeholder="Re-enter new password"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            required
            disabled={loading}
          />
        </div>

        <button type="submit" className="btn btn-primary" disabled={loading}>
          {loading ? 'Updating Password...' : 'Update Password'}
        </button>
      </form>
    </div>
  );
};

export default ResetPassword;
