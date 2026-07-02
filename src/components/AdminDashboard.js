import React, { useEffect, useState } from 'react';
import { getAdminStats, simulateCrisis, resolveCrisis } from '../services/api';
import { FaUsers, FaMapMarkedAlt, FaExclamationTriangle, FaCheckCircle, FaBolt } from 'react-icons/fa';

export default function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [destinations, setDestinations] = useState([]); // Assuming API returns this or we fetch separately
  const [loading, setLoading] = useState(true);

  // Helper to refresh data
  const refreshData = async () => {
    try {
      const data = await getAdminStats();
      setStats(data.stats);
      // In a real app, we might fetch destinations separately, but let's assume dashboard returns recent ones
      // or we just fetch the full list here for the demo
      // For this code, I'll rely on the dashboard stats generally, but let's fetch destinations to manage them
      const response = await fetch('http://localhost:5000/api/admin/destinations', {
        headers: { 'Content-Type': 'application/json' }, // Credentials handled by browser/proxy if needed, or assume admin logged in
        // Note: In real React code, use the api.js service. I will just use the stats for now to keep it simple.
      }); 
      // Actually, let's just use the api service correctly:
      // We need a specific call for destinations in api.js, let's assume we added getDestinations there or use the public one + admin privileges
    } catch (error) {
      console.error("Admin load failed", error);
    } finally {
      setLoading(false);
    }
  };
  
  // Custom fetch for destinations list since we didn't add it explicitly to api.js exports yet
  // We'll add a quick fetch here using the existing axios instance in spirit
  const fetchDestinations = async () => {
     // Use the browser's fetch with credentials for simplicity in this file
     // In production, add to api.js
     try {
         // This is a "hack" to get the destinations for the admin table quickly
         const res = await fetch('http://localhost:5000/api/admin/destinations', {credentials: 'include'});
         const data = await res.json();
         setDestinations(data);
     } catch(e) { console.error(e); }
  }

  useEffect(() => {
    refreshData();
    fetchDestinations();
  }, []);

  const handleSimulate = async (id) => {
    if (window.confirm("WARNING: This will trigger a safety alert for this destination and reroute all affected users. Proceed?")) {
      await simulateCrisis(id);
      alert("Crisis Simulated! Users will now see rerouting options.");
      fetchDestinations();
    }
  };

  const handleResolve = async (id) => {
    await resolveCrisis(id);
    alert("Crisis Resolved. Safety score restored.");
    fetchDestinations();
  };

  if (loading) return <div>Loading Admin Panel...</div>;

  return (
    <div>
      <h1 style={{ marginBottom: '2rem' }}>Admin Control Center</h1>

      {/* Stats Grid */}
      <div className="dashboard-stats">
        <div className="stat-card">
          <h3>Total Users</h3>
          <div className="value"><FaUsers /> {stats?.total_users || 0}</div>
        </div>
        <div className="stat-card">
          <h3>Destinations</h3>
          <div className="value"><FaMapMarkedAlt /> {stats?.total_destinations || 0}</div>
        </div>
        <div className="stat-card">
          <h3>Active Alerts</h3>
          <div className="value" style={{ color: 'var(--danger)' }}><FaExclamationTriangle /> {stats?.active_alerts || 0}</div>
        </div>
      </div>

      {/* Destination Management Table */}
      <div className="card" style={{ padding: '1.5rem', marginTop: '2rem' }}>
        <h2 style={{ marginBottom: '1rem' }}>Destination Management & Crisis Simulation</h2>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
            <thead>
              <tr style={{ borderBottom: '2px solid #eee' }}>
                <th style={{ padding: '1rem' }}>Destination</th>
                <th style={{ padding: '1rem' }}>Category</th>
                <th style={{ padding: '1rem' }}>Safety Score</th>
                <th style={{ padding: '1rem' }}>Status</th>
                <th style={{ padding: '1rem' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {destinations.map((dest) => (
                <tr key={dest.id} style={{ borderBottom: '1px solid #eee' }}>
                  <td style={{ padding: '1rem', fontWeight: 'bold' }}>{dest.name}</td>
                  <td style={{ padding: '1rem' }}>{dest.category}</td>
                  <td style={{ padding: '1rem' }}>
                    <span className={`badge ${dest.safety_score < 60 ? 'badge-warning' : 'badge-safe'}`}>
                      {dest.safety_score}%
                    </span>
                  </td>
                  <td style={{ padding: '1rem' }}>
                    {dest.safety_score < 60 ? (
                      <span style={{ color: 'red', fontWeight: 'bold' }}><FaExclamationTriangle /> CRISIS</span>
                    ) : (
                      <span style={{ color: 'green' }}><FaCheckCircle /> Normal</span>
                    )}
                  </td>
                  <td style={{ padding: '1rem' }}>
                    {dest.safety_score < 60 ? (
                      <button 
                        onClick={() => handleResolve(dest.id)} 
                        className="btn-primary"
                        style={{ padding: '0.3rem 0.8rem', fontSize: '0.8rem' }}
                      >
                        Resolve Crisis
                      </button>
                    ) : (
                      <button 
                        onClick={() => handleSimulate(dest.id)} 
                        className="btn-logout" // Using red style
                        style={{ border: '1px solid var(--danger)', borderRadius: '4px', fontSize: '0.8rem', padding: '0.3rem' }}
                      >
                        <FaBolt /> Trigger Crisis
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}