import axios from 'axios';

// Use relative URL to leverage proxy in development, or full URL as fallback
const baseURL = process.env.NODE_ENV === 'production' 
  ? '/api'  // In production, use relative URL
  : 'http://localhost:5000/api';  // In development, use full URL

const API = axios.create({
  baseURL: baseURL,
  headers: {
    'Content-Type': 'application/json',
  }
})

// Add token to requests if available
API.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Handle 401 errors (unauthorized)
API.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      // Don't redirect - let App.js handle the auth state
    }
    return Promise.reject(error);
  }
);

// Mood endpoints
export const detectMood = (text) => API.post('/mood/detect', { text });
export const getMoodHistory = (limit = 10) => API.get(`/mood/history?limit=${limit}`);

// Task endpoints
export const getTasks = (status, category) => {
  const params = {};
  if (status) params.status = status;
  if (category) params.category = category;
  return API.get('/tasks', { params });
};

export const createTask = (task) => API.post('/tasks', task);
export const createTasksBatch = (tasks) => API.post('/tasks/batch', { tasks });
export const updateTask = (taskId, updates) => API.put(`/tasks/${taskId}`, updates);
export const deleteTask = (taskId) => API.delete(`/tasks/${taskId}`);
export const getTask = (taskId) => API.get(`/tasks/${taskId}`);

// Task extraction
export const extractTasks = (text) => API.post('/tasks/extract', { text });

// Scheduling
export const getSchedule = (mood) => API.post('/tasks/schedule', { mood });

// Procrastination prediction
export const predictProcrastination = () => API.post('/predict/procrastination');

// Authentication endpoints
export const register = (username, email, password) => 
  API.post('/auth/register', { username, email, password });

export const login = (username, password) => 
  API.post('/auth/login', { username, password });

export const logout = () => API.post('/auth/logout');

export const getCurrentUser = () => API.get('/auth/me');

export default API;
