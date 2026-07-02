import { BrowserRouter as Router, Routes, Route, Link, Navigate, useNavigate } from 'react-router-dom';
import { useState, useEffect } from 'react';
import { FaLeaf, FaUserCircle, FaSignOutAlt, FaMapMarkedAlt } from 'react-icons/fa';

// Components (will be created in next batch)
import Home from './components/Home';
import Login from './components/Login';
import Signup from './components/Signup';
import UserDashboard from './components/UserDashboard';
import AdminDashboard from './components/AdminDashboard';
import Planner from './components/Planner';
import Itinerary from './components/Itinerary';
import PhoneVerification from "./components/PhoneVerification";
import CrisisReroute from './components/CrisisReroute';
import SafetyLogistics from './components/SafetyLogistics';
import BudgetOptimization from './components/BudgetOptimization';
import Sustainability from './components/Sustainability';
import AuthenticityChecker from './components/AuthenticityChecker';
import { logout, checkStatus } from './services/api';


<Route path="/verify-PhoneVerification" element={<PhoneVerification />} />

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Check login status on load
  useEffect(() => {
    async function init() {
      try {
        const data = await checkStatus();
        if (data.is_authenticated) {
          setUser(data.user);
        }
      } catch (err) {
        console.error("Session check failed", err);
      } finally {
        setLoading(false);
      }
    }
    init();
  }, []);

  const handleLogout = async () => {
    await logout();
    setUser(null);
    window.location.href = '/login';
  };

  if (loading) return <div className="loading-screen">Loading EcoVoyage...</div>;

  return (
    <Router>
      <div className="app-container">
        {/* Navigation Bar */}
        <nav className="navbar">
          <div className="nav-brand">
            <Link to="/">
              <FaLeaf className="brand-icon" /> EcoVoyage
            </Link>
          </div>
          
          <div className="nav-links">
            <Link to="/">Home</Link>
            
            {user ? (
              <>
                {user.role === 'admin' ? (
                  <Link to="/admin">Admin Dashboard</Link>
                ) : (
                  <>
                    <Link to="/dashboard">Dashboard</Link>
                    <Link to="/planner" className="btn-highlight">Plan Trip</Link>
                  </>
                )}
                <div className="user-menu">
                  <span><FaUserCircle /> {user.username}</span>
                  <button onClick={handleLogout} className="btn-logout"><FaSignOutAlt /></button>
                </div>
              </>
            ) : (
              <>
                <Link to="/login">Login</Link>
                <Link to="/signup" className="btn-primary">Sign Up</Link>
              </>
            )}
            <Link to="/crisis-reroute">Crisis Reroute</Link>
          </div>
        </nav>

        {/* Main Content Area */}
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/login" element={!user ? <Login setUser={setUser} /> : <Navigate to="/dashboard" />} />
            <Route path="/signup" element={!user ? <Signup /> : <Navigate to="/dashboard" />} />
            
            {/* Protected User Routes */}
            <Route path="/dashboard" element={user ? <UserDashboard user={user} /> : <Navigate to="/login" />} />
            <Route path="/planner" element={user ? <Planner user={user} /> : <Navigate to="/login" />} />
            <Route path="/itinerary/:id" element={user ? <Itinerary /> : <Navigate to="/login" />} />
            <Route path="/crisis-reroute" element={user ? <CrisisReroute /> : <Navigate to="/login" />} />
            
            {/* Protected Admin Routes */}
            <Route path="/admin" element={user && user.role === 'admin' ? <AdminDashboard /> : <Navigate to="/" />} />
          </Routes>
        </main>

        {/* Footer */}
        <footer className="footer">
          <p>© 2024 EcoVoyage. Sustainable Travel Planning System.</p>
        </footer>
      </div>
    </Router>
  );
}

export default App;