import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getDestinationDetails, getBudgetBreakdown, createItinerary } from '../services/api';
// Note: We need a direct way to get itinerary details. Assuming logic similar to dashboard or new endpoint.
// For this standalone file, I'll fetch the specific itinerary data via the existing dashboard/list endpoint for simplicity 
// OR assume we added a specific GET endpoint. Let's use the public destination + local logic for budget.
// ACTUALLY, to make it work flawlessly, I'll fetch the dashboard data and filter (robust method without new backend code).
import { getUserDashboard } from '../services/api'; 
import { FaMapMarkerAlt, FaCloudSun, FaWallet, FaExclamationTriangle, FaLeaf } from 'react-icons/fa';

export default function Itinerary() {
  const { id } = useParams();
  const [itinerary, setItinerary] = useState(null);
  const [details, setDetails] = useState(null); // Destination details
  const [budget, setBudget] = useState(null);
  const [alertData, setAlertData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        // 1. Get Itinerary from Dashboard data (Quick fix to avoid new backend route)
        const dashboard = await getUserDashboard();
        const itin = dashboard.itineraries.find(i => i.id === parseInt(id));
        setItinerary(itin);

        // 2. Check for alerts
        const alertInfo = dashboard.alerts.find(a => a.itinerary_id === parseInt(id));
        setAlertData(alertInfo);

        if (itin) {
          // 3. Get Destination Details (Weather, Maps)
          const destData = await getDestinationDetails(itin.destination_id);
          setDetails(destData);

          // 4. Get Budget Breakdown
          const budgetData = await getBudgetBreakdown(itin.id);
          setBudget(budgetData);
        }
      } catch (e) {
        console.error("Load failed", e);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [id]);

  const handleReroute = async (newDestId, newBudget) => {
    // Logic to clone this itinerary to a new destination
    // For the demo, we'll just create a new one
    try {
        await createItinerary({
            destination_id: newDestId,
            start_date: itinerary.start_date,
            end_date: itinerary.end_date,
            total_budget: newBudget,
            activities: itinerary.activities,
            status: 'rerouted'
        });
        alert("Rerouting successful! Check your dashboard.");
        window.location.href = '/dashboard';
    } catch(e) { alert("Reroute failed"); }
  };

  if (loading) return <div>Loading Itinerary...</div>;
  if (!itinerary) return <div>Itinerary not found.</div>;

  return (
    <div>
      {/* CRISIS ALERT BANNER */}
      {alertData && (
        <div style={{ backgroundColor: '#ffebee', border: '2px solid #c0392b', padding: '1.5rem', borderRadius: '8px', marginBottom: '2rem' }}>
          <h2 style={{ color: '#c0392b', display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <FaExclamationTriangle /> SAFETY ALERT: CRITICAL
          </h2>
          <p style={{ fontSize: '1.1rem', margin: '1rem 0' }}>
            <strong>{alertData.alert.message}</strong>. 
            The safety score for {itinerary.destination_name} has dropped to {alertData.alert.current_score}/100.
          </p>
          
          <h3>Recommended Safe Alternatives:</h3>
          <div className="card-grid" style={{ marginTop: '1rem' }}>
            {alertData.alert.alternatives.map(alt => (
              <div key={alt.destination.id} className="card" style={{ border: '2px solid #27ae60' }}>
                <div className="card-body">
                  <h4>{alt.destination.name}</h4>
                  <span className="badge badge-safe">Safety: {alt.destination.safety_score}%</span>
                  <p style={{ fontSize: '0.9rem', margin: '0.5rem 0' }}>{alt.destination.description}</p>
                  <button 
                    onClick={() => handleReroute(alt.destination.id, alt.destination.avg_budget)}
                    className="btn-primary"
                    style={{ width: '100%' }}
                  >
                    Reroute Here (Est. ${alt.destination.avg_budget})
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Header */}
      <div style={{ backgroundImage: `linear-gradient(rgba(0,0,0,0.6), rgba(0,0,0,0.6)), url(https://source.unsplash.com/1200x400/?${itinerary.destination_name},travel)`, backgroundSize: 'cover', padding: '3rem', borderRadius: '8px', color: 'white', marginBottom: '2rem' }}>
        <h1>Trip to {itinerary.destination_name}</h1>
        <p style={{ fontSize: '1.2rem' }}>{itinerary.start_date} to {itinerary.end_date}</p>
        <div style={{ marginTop: '1rem' }}>
             <span className="badge badge-eco"><FaLeaf /> Eco Score: {itinerary.eco_score}</span>
             <span className="badge badge-safe">Safety: {itinerary.safety_score}</span>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '2rem' }}>
        {/* Left Column: Plan & Weather */}
        <div>
           {/* Weather Widget */}
           <div className="card" style={{ marginBottom: '2rem' }}>
             <div className="card-body">
               <h3><FaCloudSun /> Live Weather</h3>
               <div style={{ display: 'flex', alignItems: 'center', gap: '2rem', marginTop: '1rem' }}>
                  <div style={{ fontSize: '3rem', fontWeight: 'bold' }}>{details?.weather.temperature}°C</div>
                  <div>
                    <p style={{ fontSize: '1.2rem' }}>{details?.weather.condition}</p>
                    <p>Humidity: {details?.weather.humidity}%</p>
                  </div>
               </div>
             </div>
           </div>

           {/* Daily Plan (Mocked from JSON) */}
           <div className="card">
             <div className="card-body">
               <h3>Itinerary Breakdown</h3>
               {/* Since we don't have a complex daily plan generator in this snippet, we show a general summary */}
               <p style={{ marginBottom: '1rem' }}><strong>Target Activities:</strong> {itinerary.activities.join(', ')}</p>
               
               <ul style={{ paddingLeft: '1rem' }}>
                 <li><strong>Day 1:</strong> Arrival in {itinerary.destination_name}, check-in and local dinner.</li>
                 <li><strong>Day 2:</strong> {itinerary.activities[0] || 'City Tour'} - Explore the main attractions.</li>
                 <li><strong>Day 3:</strong> {itinerary.activities[1] || 'Free Time'} - Enjoy the local atmosphere.</li>
                 <li><strong>Day 4:</strong> Departure or continued adventure.</li>
               </ul>
             </div>
           </div>
        </div>

        {/* Right Column: Budget & Map */}
        <div>
           {/* Budget Breakdown */}
           <div className="card" style={{ marginBottom: '2rem' }}>
             <div className="card-body">
               <h3><FaWallet /> Budget: ${itinerary.total_budget}</h3>
               {budget && (
                 <div style={{ marginTop: '1rem' }}>
                   {Object.entries(budget.breakdown).map(([key, val]) => (
                     <div key={key} style={{ marginBottom: '0.8rem' }}>
                       <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.9rem' }}>
                         <span style={{ textTransform: 'capitalize' }}>{key}</span>
                         <span>${val.total}</span>
                       </div>
                       <div style={{ width: '100%', height: '8px', backgroundColor: '#eee', borderRadius: '4px' }}>
                         <div style={{ width: `${val.percentage}%`, height: '100%', backgroundColor: 'var(--primary)', borderRadius: '4px' }}></div>
                       </div>
                     </div>
                   ))}
                 </div>
               )}
             </div>
           </div>

           {/* Map Widget */}
           <div className="card">
             <div className="card-body">
               <h3><FaMapMarkerAlt /> Location</h3>
               <p>Coordinates: {details?.latitude}, {details?.longitude}</p>
               {/* Embed Google Map iframe */}
               <iframe 
                 width="100%" 
                 height="250" 
                 frameBorder="0" 
                 style={{ border:0, marginTop: '1rem', borderRadius: '4px' }}
                 src={`https://maps.google.com/maps?q=${itinerary.destination_name}&t=&z=13&ie=UTF8&iwloc=&output=embed`}
                 title="Map"
               ></iframe>
             </div>
           </div>
        </div>
      </div>
    </div>
  );
}