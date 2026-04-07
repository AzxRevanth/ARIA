import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const createSession = async (firebaseToken) => {
  const response = await api.post('/api/session/create', {
    firebase_token: firebaseToken,
  });
  return response.data;
};

export const completeOnboarding = async (sessionId, data) => {
  const response = await api.post('/api/onboarding', {
    session_id: sessionId,
    ...data,
  });
  return response.data;
};

export const getBriefing = async (sessionId, type) => {
  const response = await api.post('/api/briefing', {
    session_id: sessionId,
    type,
  });
  return response.data;
};

export const sendMessage = async (sessionId, message) => {
  const response = await api.post('/api/chat', {
    session_id: sessionId,
    message,
  });
  return response.data;
};

export default api;
