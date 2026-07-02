import React, { useState } from "react";
import axios from "axios";

function PhoneVerification() {
  const [phone, setPhone] = useState("");
  const [otp, setOtp] = useState("");
  const [step, setStep] = useState(1);
  const [message, setMessage] = useState("");

  const sendOtp = async () => {
    try {
      await axios.post("http://localhost:5000/auth/send-otp", { phone });
      setStep(2);
      setMessage("OTP sent successfully");
    } catch (err) {
      setMessage("Error sending OTP");
    }
  };

  const verifyOtp = async () => {
    try {
      await axios.post("http://localhost:5000/auth/verify-otp", {
        phone,
        otp,
      });
      setMessage("Phone verified successfully!");
    } catch (err) {
      setMessage("Invalid OTP");
    }
  };

  return (
    <div style={{ padding: "20px" }}>
      <h2>Phone Verification</h2>

      {step === 1 && (
        <>
          <input
            type="text"
            placeholder="Enter phone number (+91XXXXXXXXXX)"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
          />
          <button onClick={sendOtp}>Send OTP</button>
        </>
      )}

      {step === 2 && (
        <>
          <input
            type="text"
            placeholder="Enter OTP"
            value={otp}
            onChange={(e) => setOtp(e.target.value)}
          />
          <button onClick={verifyOtp}>Verify OTP</button>
        </>
      )}

      <p>{message}</p>
    </div>
  );
}

export default PhoneVerification;
