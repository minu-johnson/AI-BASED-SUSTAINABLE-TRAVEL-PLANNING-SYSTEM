import React, { useState } from 'react';
import axios from '../services/api';

const AuthenticityChecker = () => {
    const [hotelOrActivity, setHotelOrActivity] = useState('');
    const [response, setResponse] = useState(null);

    const handleAuthenticityCheck = async () => {
        try {
            const res = await axios.post('/check-authenticity', { hotelOrActivity });
            setResponse(res.data);
        } catch (error) {
            console.error('Error checking authenticity:', error);
        }
    };

    return (
        <div>
            <h2>Hotel & Activity Authenticity Checker</h2>
            <input
                type="text"
                placeholder="Enter hotel or activity name"
                value={hotelOrActivity}
                onChange={(e) => setHotelOrActivity(e.target.value)}
            />
            <button onClick={handleAuthenticityCheck}>Check Authenticity</button>
            {response && <div>{JSON.stringify(response)}</div>}
        </div>
    );
};

export default AuthenticityChecker;