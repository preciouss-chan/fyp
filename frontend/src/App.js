import { useEffect, useState } from 'react';
import { logout as apiLogout, getCurrentUser } from './api';
import './App.css';
import Login from './components/Login';
import MoodInput from './components/MoodInput';
import Register from './components/Register';
import ScheduleView from './components/ScheduleView';
import TaskExtractor from './components/TaskExtractor';
import TaskForm from './components/TaskForm';
import TaskList from './components/TaskList';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState(null);
  const [showRegister, setShowRegister] = useState(false);
  const [currentMood, setCurrentMood] = useState(null);
  const [activeTab, setActiveTab] = useState('mood');
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  const [loading, setLoading] = useState(true);

  // Check if user is already logged in
  useEffect(() => {
    const token = localStorage.getItem('token');
    const storedUser = localStorage.getItem('user');
    
    if (token && storedUser) {
      // Verify token is still valid
      getCurrentUser()
        .then(response => {
          setUser(response.data);
          setIsAuthenticated(true);
        })
        .catch(() => {
          // Token invalid, clear storage
          localStorage.removeItem('token');
          localStorage.removeItem('user');
          setIsAuthenticated(false);
        })
        .finally(() => {
          setLoading(false);
        });
    } else {
      setLoading(false);
    }
  }, []);

  const handleLoginSuccess = (userData) => {
    setUser(userData);
    setIsAuthenticated(true);
    setShowRegister(false);
  };

  const handleRegisterSuccess = (userData) => {
    setUser(userData);
    setIsAuthenticated(true);
    setShowRegister(false);
  };

  const handleLogout = async () => {
    try {
      await apiLogout();
    } catch (err) {
      console.error('Logout error:', err);
    } finally {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      setIsAuthenticated(false);
      setUser(null);
      setCurrentMood(null);
      setActiveTab('mood');
    }
  };

  const handleMoodDetected = (mood) => {
    setCurrentMood(mood);
    setActiveTab('schedule');
  };

  const handleTaskCreated = () => {
    setRefreshTrigger(prev => prev + 1);
  };

  if (loading) {
    return (
      <div style={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        height: '100vh',
        fontSize: '1.2rem'
      }}>
        Loading...
      </div>
    );
  }

  // Show login/register if not authenticated
  if (!isAuthenticated) {
    return (
      <div className="App" style={{ minHeight: '100vh', backgroundColor: '#f5f5f5' }}>
        <header style={{
          backgroundColor: '#2196F3',
          color: 'white',
          padding: '2rem',
          textAlign: 'center',
          boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
        }}>
          <h1 style={{ margin: 0, fontSize: '2.5rem' }}>MoodStudy</h1>
          <p style={{ margin: '0.5rem 0 0 0', opacity: 0.9 }}>
            AI-Powered Mood-Adaptive To-Do App
          </p>
        </header>

        <main style={{ padding: '2rem' }}>
          {showRegister ? (
            <>
              <Register onRegisterSuccess={handleRegisterSuccess} />
              <div style={{ textAlign: 'center', marginTop: '1rem' }}>
                <p>Already have an account?{' '}
                  <button
                    onClick={() => setShowRegister(false)}
                    style={{
                      background: 'none',
                      border: 'none',
                      color: '#2196F3',
                      cursor: 'pointer',
                      textDecoration: 'underline',
                      fontSize: '1rem'
                    }}
                  >
                    Login here
                  </button>
                </p>
              </div>
            </>
          ) : (
            <>
              <Login onLoginSuccess={handleLoginSuccess} />
              <div style={{ textAlign: 'center', marginTop: '1rem' }}>
                <p>Don't have an account?{' '}
                  <button
                    onClick={() => setShowRegister(true)}
                    style={{
                      background: 'none',
                      border: 'none',
                      color: '#2196F3',
                      cursor: 'pointer',
                      textDecoration: 'underline',
                      fontSize: '1rem'
                    }}
                  >
                    Register here
                  </button>
                </p>
              </div>
            </>
          )}
        </main>
      </div>
    );
  }

  // Main app (authenticated)
  const tabs = [
    { id: 'mood', label: '😊 Mood', component: <MoodInput onMoodDetected={handleMoodDetected} /> },
    { id: 'tasks', label: '📋 Tasks', component: <TaskList refreshTrigger={refreshTrigger} /> },
    { id: 'create', label: '➕ Create Task', component: <TaskForm onTaskCreated={handleTaskCreated} /> },
    { id: 'extract', label: '✨ Extract Tasks', component: <TaskExtractor onTasksCreated={handleTaskCreated} /> },
    { id: 'schedule', label: '📅 Schedule', component: <ScheduleView currentMood={currentMood} /> }
  ];

  return (
    <div className="App" style={{ minHeight: '100vh', backgroundColor: '#f5f5f5' }}>
      <header style={{
        backgroundColor: '#2196F3',
        color: 'white',
        padding: '2rem',
        textAlign: 'center',
        boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
        position: 'relative'
      }}>
        <h1 style={{ margin: 0, fontSize: '2.5rem' }}>MoodStudy</h1>
        <p style={{ margin: '0.5rem 0 0 0', opacity: 0.9 }}>
          AI-Powered Mood-Adaptive To-Do App
        </p>
        <div style={{
          position: 'absolute',
          top: '1rem',
          right: '1rem',
          display: 'flex',
          alignItems: 'center',
          gap: '1rem'
        }}>
          <span style={{ fontSize: '0.9rem' }}>
            Welcome, <strong>{user?.username}</strong>
          </span>
          <button
            onClick={handleLogout}
            style={{
              padding: '0.5rem 1rem',
              backgroundColor: 'rgba(255,255,255,0.2)',
              color: 'white',
              border: '1px solid rgba(255,255,255,0.3)',
              borderRadius: '6px',
              cursor: 'pointer',
              fontSize: '0.9rem'
            }}
          >
            Logout
          </button>
        </div>
      </header>

      <nav style={{
        backgroundColor: 'white',
        borderBottom: '2px solid #e0e0e0',
        display: 'flex',
        justifyContent: 'center',
        flexWrap: 'wrap',
        gap: '0.5rem',
        padding: '1rem',
        position: 'sticky',
        top: 0,
        zIndex: 100,
        boxShadow: '0 2px 4px rgba(0,0,0,0.05)'
      }}>
        {tabs.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            style={{
              padding: '0.75rem 1.5rem',
              fontSize: '1rem',
              border: 'none',
              borderRadius: '8px',
              cursor: 'pointer',
              backgroundColor: activeTab === tab.id ? '#2196F3' : '#f5f5f5',
              color: activeTab === tab.id ? 'white' : '#333',
              fontWeight: activeTab === tab.id ? 'bold' : 'normal',
              transition: 'all 0.2s ease'
            }}
          >
            {tab.label}
          </button>
        ))}
      </nav>

      <main style={{
        maxWidth: '1200px',
        margin: '0 auto',
        padding: '2rem',
      }}>
        {currentMood && activeTab !== 'mood' && (
          <div style={{
            marginBottom: '2rem',
            padding: '1rem',
            backgroundColor: '#e3f2fd',
            borderRadius: '8px',
            border: '2px solid #2196F3',
            display: 'flex',
            alignItems: 'center',
            gap: '1rem'
          }}>
            <span style={{ fontSize: '2rem' }}>
              {currentMood.mood === 'happy' && '😊'}
              {currentMood.mood === 'sad' && '😢'}
              {currentMood.mood === 'anxious' && '😰'}
              {currentMood.mood === 'stressed' && '😓'}
              {currentMood.mood === 'calm' && '😌'}
              {currentMood.mood === 'excited' && '🤩'}
              {currentMood.mood === 'tired' && '😴'}
              {currentMood.mood === 'motivated' && '💪'}
              {currentMood.mood === 'frustrated' && '😤'}
              {!['happy', 'sad', 'anxious', 'stressed', 'calm', 'excited', 'tired', 'motivated', 'frustrated'].includes(currentMood.mood) && '😐'}
            </span>
            <div>
              <strong>Current Mood:</strong> {currentMood.mood.charAt(0).toUpperCase() + currentMood.mood.slice(1)}
              {' '}({(currentMood.confidence * 100).toFixed(0)}% confidence)
            </div>
          </div>
        )}

        <div style={{
          backgroundColor: 'white',
          padding: '2rem',
          borderRadius: '12px',
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
        }}>
          {tabs.find(tab => tab.id === activeTab)?.component}
        </div>
      </main>
    </div>
  );
}

export default App;
