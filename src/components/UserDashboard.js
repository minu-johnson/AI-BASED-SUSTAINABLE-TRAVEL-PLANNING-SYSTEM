import React, { useEffect, useState } from 'react';
import { getUserDashboard } from '../services/api';
import { Link } from 'react-router-dom';
import { FaExclamationTriangle, FaPlane, FaCalendarAlt, FaHistory } from 'react-icons/fa';

export default function UserDashboard({ user }) {
  const [data, setData] = useState({ itineraries: [], alerts: [], history: [] });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const dashboardData = await getUserDashboard();
        setData(dashboardData);
      } catch (error) {
        console.error("Dashboard error", error);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  if (loading) return <div>Loading Dashboard...</div>;

  return (
    <div>
      <h1 style={{ marginBottom: '2rem' }}>Hello, {user.username} 👋</h1>

      {/* Safety Alerts Section */}
      {data.alerts.length > 0 && (
        <div className="alert-box" style={{ marginBottom: '2rem', display: 'block' }}>
          <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#c0392b' }}>
            <FaExclamationTriangle /> CRITICAL TRAVEL ALERTS
          </h3>
          {data.alerts.map((alert, idx) => (
            <div key={idx} style={{ marginTop: '0.5rem', padding: '0.5rem', backgroundColor: 'rgba(255,255,255,0.5)', borderRadius: '4px' }}>
              <strong>{alert.destination}:</strong> {alert.alert.message}
              <div style={{ marginTop: '0.5rem' }}>
                <Link to={`/itinerary/${alert.itinerary_id}`} className="btn-highlight" style={{ fontSize: '0.9rem', textDecoration: 'none' }}>
                  View Rerouting Options
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Stats Row */}
      <div className="dashboard-stats">
        <div className="stat-card">
          <h3>Upcoming Trips</h3>
          <div className="value">{data.itineraries.filter(i => i.status === 'planned').length}</div>
        </div>
        <div className="stat-card">
          <h3>Places Visited</h3>
          <div className="value">{data.history.length}</div>
        </div>
        <div className="stat-card">
          <h3>Total Eco Impact</h3>
          <div className="value" style={{ color: 'var(--primary)' }}>Low</div>
        </div>
      </div>

      {/* Active Itineraries */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h2>Your Itineraries</h2>
        <Link to="/planner" className="btn-primary" style={{ textDecoration: 'none' }}>+ Plan New Trip</Link>
      </div>

      {data.itineraries.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '3rem', backgroundColor: 'white', borderRadius: '8px', border: '2px dashed #ddd' }}>
          <p style={{ color: '#888', marginBottom: '1rem' }}>You haven't planned any trips yet.</p>
          <Link to="/planner" className="btn-highlight" style={{ textDecoration: 'none' }}>Start Planning</Link>
        </div>
      ) : (
        <div className="card-grid">
          {data.itineraries.map((itin) => (
            <div key={itin.id} className="card">
              <div className="card-body">
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <h3 className="card-title">{itin.destination_name}</h3>
                  <span className={`badge ${itin.status === 'planned' ? 'badge-safe' : 'badge-warning'}`}>
                    {itin.status}
                  </span>
                </div>
                <div style={{ color: '#666', fontSize: '0.9rem', margin: '0.5rem 0' }}>
                  <p><FaCalendarAlt /> {itin.start_date} to {itin.end_date}</p>
                  <p><FaPlane /> Budget: ${itin.total_budget}</p>
                </div>
                <div style={{ marginTop: '1rem' }}>
                  <Link to={`/itinerary/${itin.id}`} className="btn-primary" style={{ textDecoration: 'none', fontSize: '0.9rem', display: 'block', textAlign: 'center' }}>
                    View Full Itinerary
                  </Link>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* History */}
      {data.history.length > 0 && (
        <div style={{ marginTop: '3rem' }}>
          <h2><FaHistory /> Travel History</h2>
          <ul style={{ listStyle: 'none', backgroundColor: 'white', padding: '1rem', borderRadius: '8px', marginTop: '1rem' }}>
            {data.history.map((h, i) => (
              <li key={i} style={{ borderBottom: '1px solid #eee', padding: '0.5rem 0' }}>
                <strong>{h.destination_name}</strong> - {h.travel_date}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}