import { useState, useEffect, useCallback } from 'react';
import { getSchedule, predictProcrastination } from '../api';

function ScheduleView({ currentMood }) {
  const [schedule, setSchedule] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchSchedule = useCallback(async () => {
    if (!currentMood) return;
    
    setLoading(true);
    setError(null);
    try {
      const moodType = typeof currentMood === 'string' ? currentMood : currentMood.mood;
      const response = await getSchedule(moodType);
      setSchedule(response.data);
    } catch (err) {
      setError('Failed to load schedule');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  }, [currentMood]);

  const fetchPrediction = useCallback(async () => {
    try {
      const response = await predictProcrastination();
      setPrediction(response.data);
    } catch (err) {
      console.error('Error fetching prediction:', err);
    }
  }, []);

  useEffect(() => {
    if (currentMood) {
      fetchSchedule();
      fetchPrediction();
    }
  }, [currentMood, fetchSchedule, fetchPrediction]);

  if (!currentMood) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center', color: '#666' }}>
        Detect your mood first to see personalized task recommendations!
      </div>
    );
  }

  if (loading) {
    return <div>Loading schedule...</div>;
  }

  return (
    <div>
      <h2>Your Personalized Schedule</h2>
      
      {error && <div style={{ color: '#f44336', marginBottom: '1rem' }}>{error}</div>}

      {schedule && (
        <>
          <div style={{
            padding: '1rem',
            marginBottom: '2rem',
            backgroundColor: '#e3f2fd',
            borderRadius: '8px',
            border: '2px solid #2196f3'
          }}>
            <h3 style={{ margin: '0 0 0.5rem 0' }}>💡 Recommendations</h3>
            <p style={{ margin: 0, color: '#555' }}>{schedule.reasoning}</p>
            <p style={{ margin: '0.5rem 0 0 0', fontWeight: 'bold' }}>
              Energy Level: <span style={{ textTransform: 'capitalize' }}>{schedule.energy_level}</span>
            </p>
          </div>

          {schedule.recommended && schedule.recommended.length > 0 && (
            <div style={{ marginBottom: '2rem' }}>
              <h3 style={{ color: '#4caf50' }}>⭐ Recommended Tasks</h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {schedule.recommended.map((task) => (
                  <div
                    key={task.id}
                    style={{
                      padding: '1rem',
                      border: '2px solid #4caf50',
                      borderRadius: '8px',
                      backgroundColor: '#f1f8e9'
                    }}
                  >
                    <div style={{ fontWeight: 'bold', marginBottom: '0.5rem' }}>{task.title}</div>
                    <div style={{ display: 'flex', gap: '1rem', fontSize: '0.9rem', color: '#666', flexWrap: 'wrap' }}>
                      <span>Priority: <strong>{task.priority}</strong></span>
                      {task.estimated_duration && (
                        <span>Duration: <strong>{task.estimated_duration} min</strong></span>
                      )}
                      {task.category && (
                        <span>Category: <strong>{task.category}</strong></span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {schedule.other && schedule.other.length > 0 && (
            <div>
              <h3 style={{ color: '#666' }}>Other Tasks</h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {schedule.other.map((task) => (
                  <div
                    key={task.id}
                    style={{
                      padding: '1rem',
                      border: '1px solid #ddd',
                      borderRadius: '8px',
                      backgroundColor: '#fff'
                    }}
                  >
                    <div style={{ fontWeight: 'bold', marginBottom: '0.5rem' }}>{task.title}</div>
                    <div style={{ display: 'flex', gap: '1rem', fontSize: '0.9rem', color: '#666', flexWrap: 'wrap' }}>
                      <span>Priority: <strong>{task.priority}</strong></span>
                      {task.estimated_duration && (
                        <span>Duration: <strong>{task.estimated_duration} min</strong></span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {schedule.recommended && schedule.recommended.length === 0 && 
           schedule.other && schedule.other.length === 0 && (
            <div style={{ padding: '2rem', textAlign: 'center', color: '#666' }}>
              No pending tasks. Great job! 🎉
            </div>
          )}
        </>
      )}

      {prediction && (
        <div style={{
          marginTop: '2rem',
          padding: '1.5rem',
          backgroundColor: prediction.risk_level === 'high' ? '#ffebee' : 
                          prediction.risk_level === 'medium' ? '#fff3e0' : '#e8f5e9',
          borderRadius: '8px',
          border: `2px solid ${
            prediction.risk_level === 'high' ? '#f44336' : 
            prediction.risk_level === 'medium' ? '#ff9800' : '#4caf50'
          }`
        }}>
          <h3 style={{ margin: '0 0 1rem 0' }}>📊 Procrastination Prediction</h3>
          <div style={{ marginBottom: '1rem' }}>
            <div style={{ fontWeight: 'bold', marginBottom: '0.5rem' }}>
              Risk Level: <span style={{ textTransform: 'capitalize' }}>{prediction.risk_level}</span>
            </div>
            <div style={{ marginBottom: '0.5rem' }}>
              Likelihood: {(prediction.likelihood * 100).toFixed(0)}%
            </div>
            <div style={{ width: '100%', height: '20px', backgroundColor: '#ddd', borderRadius: '10px', overflow: 'hidden' }}>
              <div
                style={{
                  width: `${prediction.likelihood * 100}%`,
                  height: '100%',
                  backgroundColor: prediction.risk_level === 'high' ? '#f44336' : 
                                  prediction.risk_level === 'medium' ? '#ff9800' : '#4caf50',
                  transition: 'width 0.3s ease'
                }}
              />
            </div>
          </div>
          
          {prediction.factors && prediction.factors.length > 0 && (
            <div style={{ marginBottom: '1rem' }}>
              <strong>Key Factors:</strong>
              <ul style={{ margin: '0.5rem 0', paddingLeft: '1.5rem' }}>
                {prediction.factors.map((factor, idx) => (
                  <li key={idx}>{factor}</li>
                ))}
              </ul>
            </div>
          )}
          
          {prediction.suggestions && prediction.suggestions.length > 0 && (
            <div>
              <strong>Suggestions:</strong>
              <ul style={{ margin: '0.5rem 0', paddingLeft: '1.5rem' }}>
                {prediction.suggestions.map((suggestion, idx) => (
                  <li key={idx}>{suggestion}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default ScheduleView;

