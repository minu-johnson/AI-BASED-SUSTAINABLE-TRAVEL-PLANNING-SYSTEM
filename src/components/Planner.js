import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { getRecommendations, createItinerary, savePreferences } from '../services/api';
import { FaMoneyBillWave, FaSun, FaUmbrellaBeach, FaRobot } from 'react-icons/fa';

export default function Planner({ user }) {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [recommendations, setRecommendations] = useState([]);
  
  const [prefs, setPrefs] = useState({
    budget_min: 500,
    budget_max: 5000,
    preferred_climate: 'Any',
    preferred_activities: [],
    eco_priority: 50,
    safety_level: 70
  });

  const handleActivityChange = (e) => {
    const { value, checked } = e.target;
    let updated = [...prefs.preferred_activities];
    if (checked) {
      updated.push(value);
    } else {
      updated = updated.filter(a => a !== value);
    }
    setPrefs({ ...prefs, preferred_activities: updated });
  };

  const getRecs = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      // 1. Save preferences
      await savePreferences(prefs);
      // 2. Get recommendations
      const data = await getRecommendations();
      setRecommendations(data);
      setStep(2);
    } catch (err) {
      alert("Failed to get recommendations");
    } finally {
      setLoading(false);
    }
  };

  const handleBook = async (destId, totalBudget) => {
    // Simple booking flow - assumes next month, 7 days for demo
    const startDate = new Date();
    startDate.setDate(startDate.getDate() + 30);
    const endDate = new Date(startDate);
    endDate.setDate(endDate.getDate() + 7);

    const payload = {
      destination_id: destId,
      start_date: startDate.toISOString().split('T')[0],
      end_date: endDate.toISOString().split('T')[0],
      total_budget: totalBudget,
      activities: prefs.preferred_activities
    };

    try {
      const res = await createItinerary(payload);
      navigate(`/itinerary/${res.id}`);
    } catch (err) {
      alert(err.response?.data?.error || "Booking failed");
    }
  };

  // --- Step 1: Preferences Form ---
  if (step === 1) {
    return (
      <div className="form-container" style={{ maxWidth: '800px' }}>
        <h2 style={{ textAlign: 'center', marginBottom: '2rem' }}>
          <FaRobot /> AI Trip Planner
        </h2>
        
        <form onSubmit={getRecs}>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
            {/* Budget */}
            <div className="form-group">
              <label><FaMoneyBillWave /> Budget Range ($)</label>
              <div style={{ display: 'flex', gap: '1rem' }}>
                <input type="number" className="form-control" placeholder="Min" 
                  value={prefs.budget_min} onChange={e => setPrefs({...prefs, budget_min: Number(e.target.value)})} />
                <input type="number" className="form-control" placeholder="Max" 
                  value={prefs.budget_max} onChange={e => setPrefs({...prefs, budget_max: Number(e.target.value)})} />
              </div>
            </div>

            {/* Climate */}
            <div className="form-group">
              <label><FaSun /> Preferred Climate</label>
              <select className="form-control" value={prefs.preferred_climate} 
                onChange={e => setPrefs({...prefs, preferred_climate: e.target.value})}>
                <option value="Any">Any</option>
                <option value="Tropical">Tropical</option>
                <option value="Cold">Cold / Snowy</option>
                <option value="Temperate">Temperate</option>
                <option value="Mediterranean">Mediterranean</option>
              </select>
            </div>
          </div>

          {/* Activities */}
          <div className="form-group">
            <label><FaUmbrellaBeach /> Activities (Select at least 1)</label>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.5rem' }}>
              {['Beach', 'Culture', 'Adventure', 'Nature', 'Food', 'City', 'Photography', 'Hiking'].map(act => (
                <label key={act} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', cursor: 'pointer' }}>
                  <input type="checkbox" value={act} onChange={handleActivityChange} 
                    checked={prefs.preferred_activities.includes(act)} />
                  {act}
                </label>
              ))}
            </div>
          </div>

          <button type="submit" className="btn-highlight" disabled={loading} style={{ width: '100%', padding: '1rem', fontSize: '1.2rem', marginTop: '1rem', border: 'none', cursor: 'pointer' }}>
            {loading ? 'Analyzing...' : 'Find My Perfect Trip'}
          </button>
        </form>
      </div>
    );
  }

  // --- Step 2: Recommendations Results ---
  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <h2>We found {recommendations.length} perfect matches for you!</h2>
        <button onClick={() => setStep(1)} className="btn-primary">Modify Search</button>
      </div>

      <div className="card-grid">
        {recommendations.map((rec) => (
          <div key={rec.destination.id} className="card">
            <div className="card-body">
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <h3 className="card-title">{rec.destination.name}</h3>
                <span className="badge badge-eco" style={{ fontSize: '1.1rem' }}>{rec.match_score}% Match</span>
              </div>
              
              <p style={{ color: '#666', fontStyle: 'italic', marginBottom: '1rem' }}>
                "{rec.destination.description}"
              </p>

              <div style={{ backgroundColor: '#f8f9fa', padding: '1rem', borderRadius: '4px', marginBottom: '1rem' }}>
                <strong>Why this matches:</strong>
                <ul style={{ paddingLeft: '1.2rem', marginTop: '0.5rem' }}>
                  {rec.match_reasons.map((reason, i) => (
                    <li key={i} style={{ fontSize: '0.9rem' }}>{reason}</li>
                  ))}
                </ul>
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '1rem' }}>
                <span style={{ fontWeight: 'bold' }}>Est. Cost: ${rec.destination.avg_budget}</span>
                <button 
                  onClick={() => handleBook(rec.destination.id, rec.destination.avg_budget)}
                  className="btn-primary"
                >
                  Create Itinerary
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}