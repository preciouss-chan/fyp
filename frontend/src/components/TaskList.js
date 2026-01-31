import { useState, useEffect, useCallback } from 'react';
import { getTasks, updateTask, deleteTask } from '../api';

function TaskList({ refreshTrigger }) {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState({ status: 'in_progress', category: '' }); // Default to in_progress
  const [error, setError] = useState(null);
  const [completedTasks, setCompletedTasks] = useState(new Set()); // Track completed tasks to hide

  const fetchTasks = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await getTasks(filter.status || undefined, filter.category || undefined);
      setTasks(response.data);
    } catch (err) {
      setError('Failed to load tasks');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  }, [filter.status, filter.category]);

  useEffect(() => {
    fetchTasks();
  }, [filter.status, filter.category, refreshTrigger, fetchTasks]);

  const handleCheckboxChange = async (taskId, isChecked) => {
    try {
      await updateTask(taskId, { status: isChecked ? 'completed' : 'in_progress' });
      
      if (isChecked) {
        // Mark as completed and hide after a short delay for smooth UX (only if not viewing completed)
        if (filter.status !== 'completed') {
          setCompletedTasks(prev => new Set([...prev, taskId]));
          setTimeout(() => {
            fetchTasks(); // Refresh to remove from list
          }, 300);
        } else {
          // If viewing completed tasks, just refresh
          fetchTasks();
        }
      } else {
        setCompletedTasks(prev => {
          const newSet = new Set(prev);
          newSet.delete(taskId);
          return newSet;
        });
        fetchTasks();
      }
    } catch (err) {
      console.error('Error updating task:', err);
    }
  };

  const handleDelete = async (taskId) => {
    if (window.confirm('Are you sure you want to delete this task?')) {
      try {
        await deleteTask(taskId);
        fetchTasks();
      } catch (err) {
        console.error('Error deleting task:', err);
      }
    }
  };

  const getPriorityColor = (priority) => {
    const colors = {
      high: '#f44336',
      medium: '#ff9800',
      low: '#4caf50'
    };
    return colors[priority] || '#9e9e9e';
  };

  const isOverdue = (deadline) => {
    if (!deadline) return false;
    const deadlineDate = new Date(deadline);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    deadlineDate.setHours(0, 0, 0, 0);
    return deadlineDate < today;
  };

  const getDaysUntilDue = (deadline) => {
    if (!deadline) return null;
    const deadlineDate = new Date(deadline);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    deadlineDate.setHours(0, 0, 0, 0);
    const diffTime = deadlineDate - today;
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    return diffDays;
  };

  // Filter tasks based on status filter
  const visibleTasks = tasks.filter(task => {
    // Hide if marked as completed in UI (for smooth animation)
    if (completedTasks.has(task.id)) return false;
    
    // Apply status filter
    if (filter.status === 'in_progress') {
      // Show pending and in_progress tasks, hide completed and overdue
      if (task.status === 'completed') return false;
      if (isOverdue(task.deadline)) return false; // Hide overdue tasks
      return task.status === 'pending' || task.status === 'in_progress';
    } else if (filter.status === 'completed') {
      // Show only completed tasks
      return task.status === 'completed';
    } else if (filter.status === '') {
      // All statuses: show all except overdue pending tasks, but show completed with strikethrough
      if (isOverdue(task.deadline) && task.status === 'pending') return false;
      return true; // Show all including completed
    }
    
    return true;
  });

  if (loading) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center', color: '#666' }}>
        Loading tasks...
      </div>
    );
  }

  return (
    <div>
      {/* Compact filter bar */}
      <div style={{ 
        marginBottom: '1rem', 
        display: 'flex', 
        gap: '0.75rem', 
        flexWrap: 'wrap',
        alignItems: 'center'
      }}>
        <select
          value={filter.status}
          onChange={(e) => setFilter({ ...filter, status: e.target.value })}
          style={{ 
            padding: '0.5rem 0.75rem', 
            borderRadius: '6px', 
            border: '1px solid #ddd',
            fontSize: '0.9rem',
            backgroundColor: 'white',
            cursor: 'pointer'
          }}
        >
          <option value="in_progress">In Progress</option>
          <option value="">All Statuses</option>
          <option value="completed">Completed</option>
        </select>
        <select
          value={filter.category}
          onChange={(e) => setFilter({ ...filter, category: e.target.value })}
          style={{ 
            padding: '0.5rem 0.75rem', 
            borderRadius: '6px', 
            border: '1px solid #ddd',
            fontSize: '0.9rem',
            backgroundColor: 'white',
            cursor: 'pointer'
          }}
        >
          <option value="">All Categories</option>
          <option value="work">Work</option>
          <option value="personal">Personal</option>
          <option value="health">Health</option>
          <option value="other">Other</option>
        </select>
        {tasks.length > 0 && filter.status !== '' && (
          <span style={{ 
            fontSize: '0.85rem', 
            color: '#666',
            marginLeft: 'auto'
          }}>
            {visibleTasks.length} of {tasks.length} tasks
          </span>
        )}
      </div>

      {error && (
        <div style={{ 
          color: '#f44336', 
          marginBottom: '1rem',
          padding: '0.75rem',
          backgroundColor: '#ffebee',
          borderRadius: '6px',
          fontSize: '0.9rem'
        }}>
          {error}
        </div>
      )}

      {visibleTasks.length === 0 ? (
        <div style={{ 
          padding: '3rem 2rem', 
          textAlign: 'center', 
          color: '#666',
          backgroundColor: '#fafafa',
          borderRadius: '8px',
          border: '1px dashed #ddd'
        }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>✓</div>
          <div style={{ fontSize: '1.1rem', fontWeight: '500', marginBottom: '0.5rem' }}>
            All caught up!
          </div>
          <div style={{ fontSize: '0.9rem' }}>
            {tasks.length === 0 
              ? 'Create your first task to get started' 
              : 'No active tasks. Completed and overdue tasks are hidden.'}
          </div>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          {visibleTasks.map((task) => {
            const daysUntilDue = getDaysUntilDue(task.deadline);
            const overdue = isOverdue(task.deadline);
            const isChecked = task.status === 'completed';
            const showStrikethrough = filter.status === '' && isChecked; // Show strikethrough only in "All Statuses"

            return (
              <div
                key={task.id}
                style={{
                  padding: '0.75rem 1rem',
                  border: '1px solid #e0e0e0',
                  borderRadius: '6px',
                  backgroundColor: '#fff',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.75rem',
                  transition: 'all 0.2s ease',
                  opacity: completedTasks.has(task.id) ? 0 : (isChecked && filter.status === '' ? 0.6 : 1),
                  transform: completedTasks.has(task.id) ? 'translateX(-10px)' : 'translateX(0)'
                }}
              >
                {/* Checkbox */}
                <input
                  type="checkbox"
                  checked={isChecked}
                  onChange={(e) => handleCheckboxChange(task.id, e.target.checked)}
                  style={{
                    width: '20px',
                    height: '20px',
                    cursor: 'pointer',
                    accentColor: '#4caf50',
                    flexShrink: 0
                  }}
                />

                {/* Task content */}
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ 
                    display: 'flex', 
                    alignItems: 'center', 
                    gap: '0.75rem',
                    flexWrap: 'wrap'
                  }}>
                    <h3 style={{ 
                      margin: 0, 
                      fontSize: '1rem',
                      fontWeight: '500',
                      color: isChecked ? '#999' : '#333',
                      textDecoration: showStrikethrough ? 'line-through' : 'none',
                      flex: '1 1 auto',
                      minWidth: '150px'
                    }}>
                      {task.title}
                    </h3>
                    
                    {/* Priority badge */}
                    <span
                      style={{
                        padding: '0.2rem 0.6rem',
                        borderRadius: '12px',
                        backgroundColor: getPriorityColor(task.priority),
                        color: 'white',
                        fontSize: '0.75rem',
                        fontWeight: '500',
                        textTransform: 'uppercase',
                        flexShrink: 0
                      }}
                    >
                      {task.priority}
                    </span>

                    {/* Due date indicator */}
                    {task.deadline && (
                      <span
                        style={{
                          fontSize: '0.8rem',
                          color: overdue ? '#f44336' : daysUntilDue <= 3 ? '#ff9800' : '#666',
                          fontWeight: overdue || daysUntilDue <= 3 ? '500' : 'normal',
                          flexShrink: 0
                        }}
                      >
                        {overdue 
                          ? `⚠️ Overdue ${Math.abs(daysUntilDue)}d`
                          : daysUntilDue === 0 
                            ? '📅 Due today'
                            : daysUntilDue === 1
                              ? '📅 Due tomorrow'
                              : daysUntilDue <= 7
                                ? `📅 ${daysUntilDue}d left`
                                : `📅 ${new Date(task.deadline).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}`
                        }
                      </span>
                    )}

                    {/* Category */}
                    <span style={{ 
                      fontSize: '0.8rem', 
                      color: '#999',
                      flexShrink: 0
                    }}>
                      {task.category}
                    </span>
                  </div>
                  
                  {/* Description (if exists) */}
                  {task.description && (
                    <p style={{ 
                      margin: '0.25rem 0 0 0', 
                      color: '#666', 
                      fontSize: '0.85rem',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      whiteSpace: 'nowrap'
                    }}>
                      {task.description}
                    </p>
                  )}
                </div>

                {/* Delete button */}
                <button
                  onClick={() => handleDelete(task.id)}
                  style={{
                    padding: '0.4rem 0.8rem',
                    backgroundColor: 'transparent',
                    color: '#f44336',
                    border: '1px solid #f44336',
                    borderRadius: '4px',
                    cursor: 'pointer',
                    fontSize: '0.85rem',
                    fontWeight: '500',
                    flexShrink: 0,
                    transition: 'all 0.2s ease'
                  }}
                  onMouseEnter={(e) => {
                    e.target.style.backgroundColor = '#f44336';
                    e.target.style.color = 'white';
                  }}
                  onMouseLeave={(e) => {
                    e.target.style.backgroundColor = 'transparent';
                    e.target.style.color = '#f44336';
                  }}
                >
                  Delete
                </button>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

export default TaskList;
