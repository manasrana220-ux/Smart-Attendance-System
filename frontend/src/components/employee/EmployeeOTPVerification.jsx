import React, { useState, useEffect } from 'react';
import { API_URL } from '../../App';

const EmployeeOTPVerification = ({ otpData, onNavigateToLogin, onNavigateToResetPassword }) => {
  const { userId, email, purpose, userType, registrationData } = otpData;
  const [otpCode, setOtpCode] = useState('');
  
  // Timer & Resend States
  const [timer, setTimer] = useState(60);
  const [resendDisabled, setResendDisabled] = useState(true);
  const [resendCount, setResendCount] = useState(0);

  // Feedback
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    let interval = null;
    if (timer > 0) {
      interval = setInterval(() => {
        setTimer((prev) => prev - 1);
      }, 1000);
    } else {
      setResendDisabled(false);
      clearInterval(interval);
    }
    return () => clearInterval(interval);
  }, [timer]);

  const handleVerifySubmit = async (e) => {
    e.preventDefault();
    if (otpCode.length !== 6) {
      setError('Please enter a 6-digit OTP code');
      return;
    }

    setLoading(true);
    setError('');
    setSuccess('');

    try {
      const response = await fetch(`${API_URL}/api/employee/verify-otp`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          otp_code: otpCode,
          purpose,
          user_type: userType,
          registration_data: registrationData // Sent if registering to create the account
        })
      });

      const data = await response.json();

      if (response.ok && data.success) {
        setSuccess('OTP verified successfully!');
        
        setTimeout(() => {
          if (purpose === 'Registration') {
            // Registration completed, go back to login
            alert('Registration completed successfully! You can now log in.');
            onNavigateToLogin();
          } else {
            // Forgot password, proceed to password reset page
            onNavigateToResetPassword({
              userId,
              otpCode,
              userType
            });
          }
        }, 1500);
      } else {
        setError(data.message || 'OTP verification failed');
      }
    } catch (err) {
      setError('Network error during verification. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleResendOTP = async () => {
    if (resendDisabled) return;
    if (resendCount >= 5) {
      setError('Resend limit reached (max 5 per hour)');
      return;
    }

    setError('');
    setSuccess('');
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/api/employee/send-otp`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          email,
          purpose,
          user_type: userType
        })
      });

      const data = await response.json();

      if (response.ok && data.success) {
        setSuccess('A new OTP has been sent to your email.');
        setResendCount((prev) => prev + 1);
        setTimer(60);
        setResendDisabled(true);
      } else {
        setError(data.message || 'Failed to resend OTP');
      }
    } catch (err) {
      setError('Network error resending OTP. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  // Mask email for privacy (e.g. j***e@domain.com)
  const maskEmail = (emailStr) => {
    if (!emailStr) return '';
    const parts = emailStr.split('@');
    if (parts.length !== 2) return emailStr;
    const name = parts[0];
    const domain = parts[1];
    if (name.length <= 2) return `${name[0]}***@${domain}`;
    return `${name[0]}${'*'.repeat(name.length - 2)}${name[name.length - 1]}@${domain}`;
  };

  return (
    <div className="login-container glass-card" style={{ maxWidth: '400px', margin: '100px auto', padding: '40px' }}>
      <h2 style={{ textAlign: 'center', marginBottom: '10px' }}>OTP Verification</h2>
      <p style={{ textAlign: 'center', color: 'var(--text-secondary)', marginBottom: '25px', fontSize: '0.95rem' }}>
        We sent a 6-digit OTP code to the email address:<br />
        <strong style={{ color: 'var(--text-primary)' }}>{maskEmail(email)}</strong>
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

      <form onSubmit={handleVerifySubmit} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        <div className="form-group">
          <label className="form-label">Enter 6-Digit OTP</label>
          <input
            type="text"
            className="form-input"
            placeholder="e.g. 123456"
            maxLength={6}
            value={otpCode}
            onChange={(e) => setOtpCode(e.target.value.replace(/\D/g, ''))} // Numeric only
            required
            style={{ textAlign: 'center', fontSize: '1.4rem', letterSpacing: '8px', fontWeight: 600 }}
            disabled={loading}
          />
        </div>

        <button type="submit" className="btn btn-primary" disabled={loading || otpCode.length !== 6}>
          {loading ? 'Verifying OTP...' : 'Verify OTP'}
        </button>

        <div style={{ textAlign: 'center', marginTop: '10px', fontSize: '0.9rem' }}>
          {resendDisabled ? (
            <span style={{ color: 'var(--text-secondary)' }}>
              Resend OTP in <strong>{timer}</strong> seconds
            </span>
          ) : (
            <button
              type="button"
              onClick={handleResendOTP}
              style={{
                background: 'none',
                border: 'none',
                color: 'var(--primary)',
                cursor: 'pointer',
                fontWeight: 600,
                textDecoration: 'underline',
                padding: 0
              }}
              disabled={loading}
            >
              Resend OTP Code
            </button>
          )}
        </div>
      </form>

      <div style={{ marginTop: '25px', textAlign: 'center', borderTop: '1px solid var(--border)', paddingTop: '15px' }}>
        <button type="button" style={{ background: 'none', border: 'none', color: 'var(--primary)', cursor: 'pointer', fontSize: '0.9rem', fontWeight: 600, textDecoration: 'underline' }} onClick={onNavigateToLogin}>
          Back to Login
        </button>
      </div>
    </div>
  );
};

export default EmployeeOTPVerification;
