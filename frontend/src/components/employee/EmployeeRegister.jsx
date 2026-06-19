import React, { useState } from 'react';
import { API_URL } from '../../App';

const EmployeeRegister = ({ onNavigateToLogin, onNavigateToOTP }) => {
  const [employeeId, setEmployeeId] = useState('');
  const [name, setName] = useState('');
  const [department, setDepartment] = useState('');
  const [designation, setDesignation] = useState('');
  const [isValidated, setIsValidated] = useState(false);
  const [validating, setValidating] = useState(false);

  // Form Fields
  const [email, setEmail] = useState('');
  const [mobileNumber, setMobileNumber] = useState('');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  
  // Feedback
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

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

  const handleValidateId = async (e) => {
    e.preventDefault();
    if (!employeeId.trim()) return;

    setValidating(true);
    setError('');

    try {
      const response = await fetch(`${API_URL}/api/employee/register/validate-id`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ employee_id: employeeId.trim() })
      });

      const data = await response.json();

      if (response.ok && data.success) {
        setName(data.name);
        setDepartment(data.department || 'General');
        setDesignation(data.designation || 'Employee');
        setIsValidated(true);
      } else {
        setError(data.message || 'Invalid Employee ID');
      }
    } catch (err) {
      setError('Network error validating Employee ID. Please try again.');
    } finally {
      setValidating(false);
    }
  };

  const handleRegisterSubmit = async (e) => {
    e.preventDefault();
    setError('');

    // Client-side checks
    if (password !== confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    const { length, upper, lower, number, special } = passwordStrength;
    if (!length || !upper || !lower || !number || !special) {
      setError('Password does not meet the security requirements');
      return;
    }

    setSubmitting(true);

    try {
      const response = await fetch(`${API_URL}/api/employee/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          employee_id: employeeId.trim(),
          email: email.trim(),
          mobile_number: mobileNumber.trim(),
          username: username.trim(),
          password,
          confirm_password: confirmPassword
        })
      });

      const data = await response.json();

      if (response.ok && data.success) {
        // Navigate to OTP verification page, passing registration data so it can be completed on verify
        onNavigateToOTP({
          userId: employeeId.trim(),
          email: email.trim(),
          purpose: 'Registration',
          userType: 'Employee',
          registrationData: {
            employee_id: employeeId.trim(),
            username: username.trim(),
            email: email.trim(),
            mobile_number: mobileNumber.trim(),
            password
          }
        });
      } else {
        setError(data.message || 'Registration failed');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="login-container glass-card" style={{ maxWidth: '480px', margin: '60px auto', padding: '40px' }}>
      <h2 style={{ textAlign: 'center', marginBottom: '10px' }}>Employee Registration</h2>
      <p style={{ textAlign: 'center', color: 'var(--text-secondary)', marginBottom: '30px' }}>
        Create an account to access the employee dashboard.
      </p>

      {error && (
        <div className="badge error" style={{ padding: '10px', marginBottom: '20px', textAlign: 'center', width: '100%', display: 'block' }}>
          {error}
        </div>
      )}

      {!isValidated ? (
        // Step 1: Validate Employee ID
        <form onSubmit={handleValidateId} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          <div className="form-group">
            <label className="form-label">Verify Employee ID</label>
            <input
              type="text"
              className="form-input"
              placeholder="e.g. EMP101"
              value={employeeId}
              onChange={(e) => setEmployeeId(e.target.value)}
              required
              disabled={validating}
            />
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '5px' }}>
              Your Employee ID must already be registered by administration in the base system.
            </p>
          </div>

          <button type="submit" className="btn btn-primary" disabled={validating}>
            {validating ? 'Verifying Employee ID...' : 'Continue'}
          </button>
        </form>
      ) : (
        // Step 2: Complete registration details
        <form onSubmit={handleRegisterSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          <div style={{ padding: '15px', background: 'rgba(255,255,255,0.03)', borderRadius: '10px', border: '1px solid var(--border)', fontSize: '0.9rem' }}>
            <h4 style={{ marginBottom: '8px', color: 'var(--text-secondary)', fontWeight: 600 }}>Retrieved Employee Profile:</h4>
            <div style={{ display: 'grid', gridTemplateColumns: '80px 1fr', gap: '6px' }}>
              <strong>Name:</strong> <span>{name}</span>
              <strong>Dept:</strong> <span>{department}</span>
              <strong>Role:</strong> <span>{designation}</span>
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Email Address</label>
            <input
              type="email"
              className="form-input"
              placeholder="e.g. employee@company.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Mobile Number</label>
            <input
              type="tel"
              className="form-input"
              placeholder="e.g. 9876543210"
              value={mobileNumber}
              onChange={(e) => setMobileNumber(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Choose Username</label>
            <input
              type="text"
              className="form-input"
              placeholder="Enter unique username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Password</label>
            <input
              type="password"
              className="form-input"
              placeholder="Create strong password"
              value={password}
              onChange={(e) => {
                setPassword(e.target.value);
                checkPasswordStrength(e.target.value);
              }}
              required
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
            <label className="form-label">Confirm Password</label>
            <input
              type="password"
              className="form-input"
              placeholder="Re-enter password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              required
            />
          </div>

          <div style={{ display: 'flex', gap: '15px', marginTop: '10px' }}>
            <button type="button" className="btn btn-secondary" style={{ flex: 1 }} onClick={() => setIsValidated(false)} disabled={submitting}>
              Back
            </button>
            <button type="submit" className="btn btn-primary" style={{ flex: 2 }} disabled={submitting}>
              {submitting ? 'Sending OTP...' : 'Register & Verify'}
            </button>
          </div>
        </form>
      )}

      <div style={{ marginTop: '25px', textAlign: 'center', borderTop: '1px solid var(--border)', paddingTop: '15px' }}>
        <button type="button" style={{ background: 'none', border: 'none', color: 'var(--primary)', cursor: 'pointer', fontSize: '0.9rem', fontWeight: 600, textDecoration: 'underline' }} onClick={onNavigateToLogin}>
          Back to Login
        </button>
      </div>
    </div>
  );
};

export default EmployeeRegister;
