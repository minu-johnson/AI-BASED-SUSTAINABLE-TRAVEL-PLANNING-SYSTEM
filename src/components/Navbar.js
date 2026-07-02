import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FaLeaf, FaUserCircle, FaSignOutAlt } from 'react-icons/fa';

const Navbar = ({ user, onLogout }) => {
  const navigate = useNavigate();

  const handleLogout = () => {
    onLogout();
    navigate('/');
  };

  return (
    <nav className="navbar navbar-expand-lg navbar-dark navbar-custom px-4 sticky-top">
      <Link className="navbar-brand d-flex align-items-center" to="/">
        <FaLeaf className="me-2 text-success" size={24} />
        <span className="fw-bold">EcoVoyage</span>
      </Link>
      
      <button className="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
        <span className="navbar-toggler-icon"></span>
      </button>

      <div className="collapse navbar-collapse" id="navbarNav">
        <ul className="navbar-nav ms-auto align-items-center">
          {/* Public Links */}
          <li className="nav-item"><Link className="nav-link" to="/">Home</Link></li>
          <li className="nav-item"><Link className="nav-link" to="/about">About</Link></li>
          <li className="nav-item"><Link className="nav-link" to="/contact">Contact</Link></li>

          {!user ? (
            <>
              <li className="nav-item border-start ms-2 ps-2">
                <Link className="nav-link" to="/login">Login</Link>
              </li>
              <li className="nav-item">
                <Link className="btn btn-success btn-sm ms-2 fw-bold px-3 rounded-pill" to="/signup">Sign Up</Link>
              </li>
            </>
          ) : (
            <>
              {/* Logged In Links */}
              <li className="nav-item border-start ms-2 ps-2">
                <Link className="nav-link text-warning" to={user.role === 'admin' ? "/admin/dashboard" : "/user/dashboard"}>
                   Dashboard
                </Link>
              </li>
              
              <li className="nav-item dropdown ms-3">
                <div className="d-flex align-items-center text-light">
                  <FaUserCircle size={24} className="me-2" />
                  <span className="me-3 d-none d-lg-block">{user.username}</span>
                  <button 
                    onClick={handleLogout} 
                    className="btn btn-outline-light btn-sm d-flex align-items-center rounded-pill"
                  >
                    <FaSignOutAlt className="me-1" /> Logout
                  </button>
                </div>
              </li>
            </>
          )}
        </ul>
      </div>
    </nav>
  );
};

export default Navbar;