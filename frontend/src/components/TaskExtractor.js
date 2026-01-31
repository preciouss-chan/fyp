import { useState } from 'react';
import { extractTasks, createTasksBatch } from '../api';

function TaskExtractor({ onTasksCreated }) {
  const [text, setText] = useState('');
  const [loading, setLoading] = useState(false);
  const [extractedTasks, setExtractedTasks] = useState([]);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);

  const handleExtract = async (e) => {
    e.preventDefault();
    if (!text.trim()) return;

    setLoading(true);
    setError(null);
    setExtractedTasks([]);
    setSuccess(false);
    
    try {
      const response = await extractTasks(text);
      setExtractedTasks(response.data.tasks || []);
    } catch (err) {
      setError('Failed to extract tasks. Please try again.');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTasks = async () => {
    if (extractedTasks.length === 0) return;

    setLoading(true);
    setError(null);
    try {
      await createTasksBatch(extractedTasks);
      setSuccess(true);
      setText('');
      setExtractedTasks([]);
      if (onTasksCreated) {
        onTasksCreated();
      }
      setTimeout(() => setSuccess(false), 3000);
    } catch (err) {
      setError('Failed to create tasks');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ marginBottom: '2rem' }}>
      <h2>Extract Tasks from Text</h2>
      <p style={{ color: '#666', marginBottom: '1rem' }}>
        Paste unstructured text and let AI extract tasks automatically with priorities and deadlines.
      </p>
      
      <form onSubmit={handleExtract}>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Type your task"
          style={{
            width: '100%',
            minHeight: '120px',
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
            backgroundColor: '#28a745',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            cursor: loading ? 'not-allowed' : 'pointer',
            opacity: loading || !text.trim() ? 0.6 : 1
          }}
        >
          {loading ? 'Extracting...' : 'Extract Tasks'}
        </button>
      </form>

      {error && (
        <div style={{ marginTop: '1rem', color: '#f44336' }}>
          {error}
        </div>
      )}

      {success && (
        <div style={{ marginTop: '1rem', color: '#28a745', padding: '1rem', backgroundColor: '#d4edda', borderRadius: '8px' }}>
          ✓ Tasks created successfully!
        </div>
      )}

      {extractedTasks.length > 0 && (
        <div style={{ marginTop: '2rem' }}>
          <h3>Extracted Tasks ({extractedTasks.length})</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '1rem' }}>
            {extractedTasks.map((task, index) => (
              <div
                key={index}
                style={{
                  padding: '1rem',
                  border: '1px solid #ddd',
                  borderRadius: '8px',
                  backgroundColor: '#f9f9f9'
                }}
              >
                <div style={{ fontWeight: 'bold', marginBottom: '0.5rem' }}>{task.title}</div>
                <div style={{ display: 'flex', gap: '1rem', fontSize: '0.9rem', color: '#666', flexWrap: 'wrap' }}>
                  <span>Priority: <strong>{task.priority}</strong></span>
                  {task.estimated_duration && (
                    <span>Duration: <strong>{task.estimated_duration} min</strong></span>
                  )}
                  {task.deadline && (
                    <span>Deadline: <strong>{task.deadline}</strong></span>
                  )}
                  {task.category && (
                    <span>Category: <strong>{task.category}</strong></span>
                  )}
                </div>
              </div>
            ))}
          </div>
          <button
            onClick={handleCreateTasks}
            disabled={loading}
            style={{
              padding: '0.75rem 2rem',
              fontSize: '1rem',
              backgroundColor: '#007bff',
              color: 'white',
              border: 'none',
              borderRadius: '8px',
              cursor: loading ? 'not-allowed' : 'pointer',
              opacity: loading ? 0.6 : 1
            }}
          >
            {loading ? 'Creating...' : `Create ${extractedTasks.length} Tasks`}
          </button>
        </div>
      )}
    </div>
  );
}

export default TaskExtractor;


