import React, { useState } from 'react';
import axios from '../services/api';

const Sustainability = () => {
    const [destination, setDestination] = useState('');
    const [response, setResponse] = useState(null);

    const handleSustainabilityCheck = async () => {
        try {
            const res = await axios.get('/sustainability', { params: { destination } });
            setResponse(res.data);
        } catch (error) {
            console.error('Error fetching sustainability score:', error);
        }
    };

    return (
        <div>
            <h2>Sustainability Module</h2>
            <input
                type="text"
                placeholder="Enter destination"
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
            />
            <button onClick={handleSustainabilityCheck}>Check Sustainability</button>
            {response && <div>{JSON.stringify(response)}</div>}
        </div>
    );
};

export default Sustainability;