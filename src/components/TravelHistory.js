import React, { useState, useEffect } from 'react';
import { userService } from '../services/api';

const TravelHistory = () => {
  const [history, setHistory] = useState([]);

  useEffect(() => {
    userService.getHistory().then(res => setHistory(res.data)).catch(console.error);
  }, []);

  return (
    <div className="container py-4">
      <h2 className="mb-4 fw-bold">My Travel History</h2>
      {history.length === 0 ? (
        <p className="text-muted">No past trips recorded.</p>
      ) : (
        <div className="list-group">
          {history.map(trip => (
            <div key={trip.id} className="list-group-item list-group-item-action flex-column align-items-start p-4 mb-2 border rounded shadow-sm">
              <div className="d-flex w-100 justify-content-between">
                <h5 className="mb-1 fw-bold text-primary">{trip.destination_name}</h5>
                <small className="text-muted">{new Date(trip.travel_date).toLocaleDateString()}</small>
              </div>
              <p className="mb-1">{trip.review || "No review provided."}</p>
              <small>Rating: {"⭐".repeat(trip.rating || 0)}</small>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default TravelHistory;