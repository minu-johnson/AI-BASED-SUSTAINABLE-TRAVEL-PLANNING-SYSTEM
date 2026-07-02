import axios from 'axios';

const API_URL = 'http://localhost:5000/api';

// Create axios instance with credentials (cookies) enabled
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});
// --- Auth Services ---
export const login = async (credentials) => {
  const response = await api.post('/auth/login', credentials);
  return response.data;
};

export const signup = async (userData) => {
  const response = await api.post('/auth/signup', userData);
  return response.data;
};

export const logout = async () => {
  const response = await api.post('/auth/logout');
  return response.data;
};

export const checkStatus = async () => {
  const response = await api.get('/auth/status');
  return response.data;
};

// --- Public Services ---
export const getPublicDestinations = async () => {
  const response = await api.get('/user/destinations/public');
  return response.data;
};

export const getDestinationDetails = async (id) => {
  const response = await api.get(`/user/destination/${id}`);
  return response.data;
};

// --- User Services ---
export const getUserDashboard = async () => {
  const response = await api.get('/user/dashboard');
  return response.data;
};

export const getRecommendations = async () => {
  const response = await api.get('/user/recommendations');
  return response.data;
};

export const createItinerary = async (data) => {
  const response = await api.post('/user/itinerary', data);
  return response.data;
};

export const savePreferences = async (data) => {
  const response = await api.post('/user/preferences', data);
  return response.data;
};

export const getBudgetBreakdown = async (id) => {
  const response = await api.get(`/user/itinerary/${id}/budget`);
  return response.data;
};

// --- Admin Services ---
export const getAdminStats = async () => {
  const response = await api.get('/admin/dashboard');
  return response.data;
};

export const simulateCrisis = async (destId) => {
  const response = await api.post('/admin/simulate-crisis', { destination_id: destId });
  return response.data;
};

export const resolveCrisis = async (destId) => {
  const response = await api.post('/admin/resolve-crisis', { destination_id: destId });
  return response.data;
};

export default api;