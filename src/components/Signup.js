import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { signup } from '../services/api';

export default function Signup() {
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    phone: '',
    otp: ''   // ✅ Added OTP
  });

  const [error, setError] = useState('');
  const [otpSent, setOtpSent] = useState(false); // ✅ controls OTP field
  const navigate = useNavigate();

  // ✅ Send OTP
  const handleSendOtp = async () => {
    setError('');

    
    // ✅ Send OTP


  try {
    const response = await fetch('http://127.0.0.1:5000/api/auth/send-otp', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: formData.email })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.message || "Failed to send OTP");
    }

    alert('OTP sent to your email');
    setOtpSent(true);

  } catch (err) {
    setError(err.message || 'Failed to send OTP');
  }
};

  // ✅ Final Signup (with OTP verification)
  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    try {
      await signup(formData);  // backend should verify OTP
      alert('Registration successful! Please login.');
      navigate('/login');
    } catch (err) {
      setError(err.response?.data?.error || 'Registration failed');
    }
  };

  return (
    <div className="form-container">
      <h2 style={{ textAlign: 'center', marginBottom: '2rem' }}>
        Join EcoVoyage
      </h2>

      {error && (
        <div className="alert-box" style={{ backgroundColor: '#fee' }}>
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit}>

        {/* Username */}
        <div className="form-group">
          <label>Username</label>
          <input
            type="text"
            required
            value={formData.username}
            onChange={(e) =>
              setFormData({ ...formData, username: e.target.value })
            }
          />
        </div>

        {/* Email */}
        <div className="form-group">
          <label>Email</label>
          <input
            type="email"
            required
            value={formData.email}
            onChange={(e) =>
              setFormData({ ...formData, email: e.target.value })
            }
          />
        </div>

        {/* Password */}
        <div className="form-group">
          <label>Password</label>
          <input
            type="password"
            required
            minLength="6"
            value={formData.password}
            onChange={(e) =>
              setFormData({ ...formData, password: e.target.value })
            }
          />
        </div>

        {/* Phone */}
        <div className="form-group">
          <label>Phone Number</label>
          <input
            type="tel"
            placeholder="Enter phone number"
            value={formData.phone}
            onChange={(e) =>
              setFormData({ ...formData, phone: e.target.value })
            }
          />
        </div>

        {/* ✅ Send OTP Button */}
        {!otpSent && (
          <button
            type="button"
            onClick={handleSendOtp}
            className="btn-primary"
            style={{ width: '100%', marginBottom: '10px' }}
          >
            Send OTP
          </button>
        )}

        {/* ✅ OTP Input Field (shows after sending) */}
        {otpSent && (
          <div className="form-group">
            <label>Enter OTP</label>
            <input
              type="text"
              required
              value={formData.otp}
              onChange={(e) =>
                setFormData({ ...formData, otp: e.target.value })
              }
            />
          </div>
        )}

        {/* Final Submit */}
        {otpSent && (
          <button
            type="submit"
            className="btn-primary"
            style={{
              width: '100%',
              padding: '10px',
              fontSize: '1rem',
              border: 'none',
              cursor: 'pointer'
            }}
          >
            Verify & Create Account
          </button>
        )}

      </form>

      <p style={{ textAlign: 'center', marginTop: '1rem' }}>
        Already have an account? <Link to="/login">Login</Link>
      </p>
    </div>
  );
}
