import { useState } from 'react';
import { detectMood } from '../api';

function MoodInput({ onMoodDetected }) {
  const [text, setText] = useState('');
  const [loading, setLoading] = useState(false);
  const [mood, setMood] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!text.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const response = await detectMood(text);
      const detectedMood = response.data;
      setMood(detectedMood);
      if (onMoodDetected) {
        onMoodDetected(detectedMood);
      }
    } catch (err) {
      setError('Failed to detect mood. Please try again.');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const getMoodEmoji = (moodType) => {
    const emojis = {
      happy: '😊',
      sad: '😢',
      anxious: '😰',
      stressed: '😓',
      calm: '😌',
      excited: '🤩',
      tired: '😴',
      motivated: '💪',
      frustrated: '😤',
      neutral: '😐'
    };
    return emojis[moodType] || '😐';
  };

  const getMoodColor = (moodType) => {
    const colors = {
      happy: '#4CAF50',
      sad: '#2196F3',
      anxious: '#FF9800',
      stressed: '#F44336',
      calm: '#9C27B0',
      excited: '#FF5722',
      tired: '#607D8B',
      motivated: '#00BCD4',
      frustrated: '#E91E63',
      neutral: '#9E9E9E'
    };
    return colors[moodType] || '#9E9E9E';
  };

  return (
    <div style={{ marginBottom: '2rem' }}>
      <h2>How are you feeling?</h2>
      <form onSubmit={handleSubmit}>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Tell me how you're feeling today"
          style={{
            width: '100%',
            minHeight: '100px',
            padding: '1rem',
            fontSize: '1rem',
            border: '2px solid #ddd',
            borderRadius: '8px',
            fontFamily: 'inherit',
            resize: 'vertical'
          }}
          disabled={loading}
        />
        <button
          type="submit"
          disabled={loading || !text.trim()}
          style={{
            marginTop: '1rem',
            padding: '0.75rem 2rem',
            fontSize: '1rem',
            backgroundColor: '#007bff',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            cursor: loading ? 'not-allowed' : 'pointer',
            opacity: loading || !text.trim() ? 0.6 : 1
          }}
        >
          {loading ? 'Detecting...' : 'Detect Mood'}
        </button>
      </form>

      {error && (
        <div style={{ marginTop: '1rem', color: '#f44336' }}>
          {error}
        </div>
      )}

      {mood && (
        <div
          style={{
            marginTop: '1.5rem',
            padding: '1.5rem',
            borderRadius: '12px',
            backgroundColor: '#f5f5f5',
            border: `3px solid ${getMoodColor(mood.mood)}`
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <span style={{ fontSize: '3rem' }}>{getMoodEmoji(mood.mood)}</span>
            <div>
              <h3 style={{ margin: 0, textTransform: 'capitalize', color: getMoodColor(mood.mood) }}>
                {mood.mood}
              </h3>
              <p style={{ margin: '0.5rem 0 0 0', color: '#666' }}>
                Confidence: {(mood.confidence * 100).toFixed(0)}%
              </p>
            </div>
          </div>
          {mood.reasoning && (
            <p style={{ marginTop: '1rem', color: '#555' }}>
              {mood.reasoning}
            </p>
          )}
        </div>
      )}
    </div>
  );
}

export default MoodInput;


