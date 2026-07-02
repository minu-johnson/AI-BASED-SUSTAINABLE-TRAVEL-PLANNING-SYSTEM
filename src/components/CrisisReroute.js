import React, { useState } from 'react';
import axios from '../services/api';

const CrisisReroute = () => {
    const [itinerary, setItinerary] = useState('');
    const [response, setResponse] = useState(null);

    const handleReroute = async () => {
        try {
            const res = await axios.post('/reroute', { itinerary });
            setResponse(res.data);
        } catch (error) {
            console.error('Error suggesting alternative:', error);
        }
    };

    return (
        <div>
            <h2>Dynamic Crisis Rerouting</h2>
            <input
                type="text"
                placeholder="Enter itinerary ID"
                value={itinerary}
                onChange={(e) => setItinerary(e.target.value)}
            />
            <button onClick={handleReroute}>Suggest Alternative</button>
            {response && <div>{JSON.stringify(response)}</div>}
        </div>
    );
};

export default CrisisReroute;