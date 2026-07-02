import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { getPublicDestinations } from '../services/api';
import { FaLeaf, FaStar, FaMapMarkerAlt } from 'react-icons/fa';

export default function Home() {
  const [destinations, setDestinations] = useState([]);
  const [loading, setLoading] = useState(true);

  // Hardcoded images mapping for the demo to ensure they ALWAYS load
  const destinationImages = {
    'Bali, Indonesia': 'https://images.unsplash.com/photo-1537996194471-e657df975ab4?auto=format&fit=crop&w=800&q=80',
    'Reykjavik, Iceland': 'https://images.unsplash.com/photo-1476610182048-b716b8518aae?auto=format&fit=crop&w=800&q=80',
    'Kyoto, Japan': 'https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?auto=format&fit=crop&w=800&q=80',
    'Costa Rica': 'https://images.unsplash.com/photo-1518182170546-0766aa6f7a63?auto=format&fit=crop&w=800&q=80',
    'Swiss Alps, Switzerland': 'https://images.unsplash.com/photo-1531366936337-7c912a4589a7?auto=format&fit=crop&w=800&q=80',
    'Santorini, Greece': 'https://images.unsplash.com/photo-1570077188670-e3a8d69ac5ff?auto=format&fit=crop&w=800&q=80',
    'Maldives': 'https://images.unsplash.com/photo-1514282401047-d79a71a590e8?auto=format&fit=crop&w=800&q=80',
    'New Zealand': 'https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&w=800&q=80',
    'Barcelona, Spain': 'https://images.unsplash.com/photo-1583422409516-2895a77efded?auto=format&fit=crop&w=800&q=80',
    'Norway Fjords': 'https://images.unsplash.com/photo-1520626337972-9efaf06db487?auto=format&fit=crop&w=800&q=80'
  };

  useEffect(() => {
    async function fetchDestinations() {
      try {
        const data = await getPublicDestinations();
        setDestinations(data);
      } catch (error) {
        console.error("Failed to load destinations", error);
      } finally {
        setLoading(false);
      }
    }
    fetchDestinations();
  }, []);

  return (
    <>
      <section className="hero">
        <div className="hero-content">
          <h1>Plan Your Sustainable Adventure</h1>
          <p>AI-powered travel recommendations that prioritize the planet and your safety.</p>
          <Link to="/login" className="btn-highlight" style={{ fontSize: '1.2rem', padding: '0.8rem 2rem', textDecoration: 'none' }}>
            Start Planning
          </Link>
        </div>
      </section>

      <section className="destinations-section">
        <h2 style={{ marginBottom: '1.5rem', borderLeft: '5px solid var(--primary)', paddingLeft: '1rem', color: 'var(--dark)' }}>
          Top Eco-Destinations
        </h2>

        {loading ? (
          <p>Loading sustainable spots...</p>
        ) : (
          <div className="card-grid">
            {destinations.map((dest) => (
              <div key={dest.id} className="card">
                {/* Replaced placeholder with actual Image tag */}
                <div style={{ height: '200px', overflow: 'hidden' }}>
                  <img 
                    src={destinationImages[dest.name] || 'https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?auto=format&fit=crop&w=800&q=80'} 
                    alt={dest.name}
                    style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                    onError={(e) => {e.target.onerror = null; e.target.src="https://via.placeholder.com/400x200?text=EcoVoyage"}}
                  />
                </div>
                
                <div className="card-body">
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <h3 className="card-title">{dest.name}</h3>
                    <span className="badge badge-eco"><FaLeaf /> {dest.eco_score}</span>
                  </div>
                  <p className="card-text">{dest.description ? dest.description.substring(0, 80) + '...' : 'Explore this amazing destination.'}</p>
                  <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
                    <span className="badge badge-safe">Safety: {dest.safety_score}%</span>
                    <span className="badge" style={{ backgroundColor: '#f0f0f0' }}>{dest.climate}</span>
                  </div>
                  <Link to={`/login`} className="btn-primary" style={{ textDecoration: 'none', display: 'inline-block', width: '100%', textAlign: 'center' }}>
                    View Details
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      <section style={{ marginTop: '4rem', padding: '3rem', backgroundColor: 'rgba(255, 255, 255, 0.9)', borderRadius: '8px', boxShadow: 'var(--shadow)', backdropFilter: 'blur(10px)' }}>
        <h2 style={{ textAlign: 'center', marginBottom: '2rem' }}>Why Choose EcoVoyage?</h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '2rem', textAlign: 'center' }}>
          <div>
            <div style={{ color: 'var(--primary)', fontSize: '2.5rem', marginBottom: '1rem' }}><FaLeaf /></div>
            <h3>Sustainable First</h3>
            <p>We rank destinations based on their carbon footprint and renewable energy use.</p>
          </div>
          <div>
            <div style={{ color: 'var(--secondary)', fontSize: '2.5rem', marginBottom: '1rem' }}><FaStar /></div>
            <h3>AI Recommendations</h3>
            <p>Our smart engine matches your budget and interests to the perfect safe haven.</p>
          </div>
          <div>
            <div style={{ color: 'var(--danger)', fontSize: '2.5rem', marginBottom: '1rem' }}><FaMapMarkerAlt /></div>
            <h3>Crisis Rerouting</h3>
            <p>Automatic alerts and alternative suggestions if your destination becomes unsafe.</p>
          </div>
        </div>
      </section>
    </>
  );
}