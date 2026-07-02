import React, { useState } from 'react';
import axios from '../services/api';

const SafetyLogistics = () => {
    const [location, setLocation] = useState('');
    const [response, setResponse] = useState(null);

    const handleSafetyCheck = async () => {
        try {
            const res = await axios.get('/safety', { params: { location } });
            setResponse(res.data);
        } catch (error) {
            console.error('Error fetching safety data:', error);
        }
    };

    return (
        <div>
            <h2>Safety & Logistics</h2>
            <input
                type="text"
                placeholder="Enter location"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
            />
            <button onClick={handleSafetyCheck}>Check Safety</button>
            {response && <div>{JSON.stringify(response)}</div>}
        </div>
    );
};

export default SafetyLogistics;