import React, { useState } from 'react';
import axios from '../services/api';

const BudgetOptimization = () => {
    const [budget, setBudget] = useState('');
    const [response, setResponse] = useState(null);

    const handleOptimization = async () => {
        try {
            const res = await axios.post('/optimize-budget', { budget });
            setResponse(res.data);
        } catch (error) {
            console.error('Error optimizing budget:', error);
        }
    };

    return (
        <div>
            <h2>Budget Optimization</h2>
            <input
                type="number"
                placeholder="Enter your budget"
                value={budget}
                onChange={(e) => setBudget(e.target.value)}
            />
            <button onClick={handleOptimization}>Optimize</button>
            {response && <div>{JSON.stringify(response)}</div>}
        </div>
    );
};

export default BudgetOptimization;