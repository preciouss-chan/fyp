from datetime import datetime
from typing import List, Dict, Optional
from task_similarity import calculate_similarity_based_procrastination

def calculate_procrastination_metrics(task_history: List[Dict], user_id: str = None, current_task: Dict = None) -> Dict:
    """
    Calculate procrastination metrics from task history.
    Returns a dictionary with various metrics that indicate procrastination patterns.
    """
    if not task_history:
        return {
            "completion_rate": 0.0,
            "overdue_count": 0,
            "average_delay_days": 0.0,
            "pending_ratio": 1.0,
            "high_priority_pending": 0,
            "completion_trend": "insufficient_data"
        }
    
    total_tasks = len(task_history)
    completed_tasks = [t for t in task_history if t.get('status') == 'completed']
    pending_tasks = [t for t in task_history if t.get('status') == 'pending']
    overdue_tasks = []
    delays = []
    
    now = datetime.now()
    
    # Calculate completion rate
    completion_rate = len(completed_tasks) / total_tasks if total_tasks > 0 else 0.0
    
    # Analyze completed tasks for delays
    for task in completed_tasks:
        deadline = task.get('deadline')
        completed_at = task.get('completed_at')
        
        if deadline and completed_at:
            try:
                deadline_date = datetime.fromisoformat(deadline.replace('Z', '+00:00'))
                completed_date = datetime.fromisoformat(completed_at.replace('Z', '+00:00'))
                
                # Remove timezone info for comparison
                deadline_date = deadline_date.replace(tzinfo=None)
                completed_date = completed_date.replace(tzinfo=None)
                
                if completed_date > deadline_date:
                    delay_days = (completed_date - deadline_date).days
                    delays.append(delay_days)
            except:
                pass
    
    # Check for overdue pending tasks
    for task in pending_tasks:
        deadline = task.get('deadline')
        if deadline:
            try:
                deadline_date = datetime.fromisoformat(deadline.replace('Z', '+00:00'))
                deadline_date = deadline_date.replace(tzinfo=None)
                if now > deadline_date:
                    overdue_tasks.append(task)
            except:
                pass
    
    # Calculate metrics
    overdue_count = len(overdue_tasks)
    average_delay_days = sum(delays) / len(delays) if delays else 0.0
    pending_ratio = len(pending_tasks) / total_tasks if total_tasks > 0 else 0.0
    
    # Count high priority pending tasks
    high_priority_pending = len([t for t in pending_tasks if t.get('priority') == 'high'])
    
    # Determine completion trend (simplified)
    if len(completed_tasks) < 3:
        completion_trend = "insufficient_data"
    elif len(completed_tasks) >= total_tasks * 0.7:
        completion_trend = "good"
    elif len(completed_tasks) >= total_tasks * 0.5:
        completion_trend = "moderate"
    else:
        completion_trend = "poor"
    
    metrics = {
        "completion_rate": round(completion_rate, 2),
        "overdue_count": overdue_count,
        "average_delay_days": round(average_delay_days, 1),
        "pending_ratio": round(pending_ratio, 2),
        "high_priority_pending": high_priority_pending,
        "completion_trend": completion_trend,
        "total_tasks": total_tasks,
        "completed_tasks": len(completed_tasks),
        "pending_tasks": len(pending_tasks)
    }
    
    # Add similarity-based metrics if current task is provided
    if user_id and current_task and task_history:
        similarity_metrics = calculate_similarity_based_procrastination(
            user_id, current_task, task_history
        )
        metrics['similarity_metrics'] = similarity_metrics
    
    return metrics

def calculate_procrastination_score(metrics: Dict, prioritize_similarity: bool = True) -> float:
    """
    Calculate a procrastination score (0.0-1.0) based on metrics.
    Higher score = higher procrastination risk.
    
    If similarity metrics are available, they are prioritized.
    """
    score = 0.0
    
    # Check if similarity metrics are available
    similarity_metrics = metrics.get('similarity_metrics')
    
    if similarity_metrics and prioritize_similarity:
        # Prioritize similarity-based prediction
        # If user has completed similar tasks before → low procrastination
        # If user hasn't completed similar tasks → high procrastination
        
        if not similarity_metrics.get('has_similar_tasks', False):
            # No similar tasks found - high procrastination risk
            return 0.8
        
        completion_rate_similar = similarity_metrics.get('completion_rate_similar', 0.0)
        
        # Invert completion rate: high completion rate = low procrastination
        # Low completion rate = high procrastination
        similarity_score = 1.0 - completion_rate_similar
        
        # Weight similarity heavily (60% of score)
        score = similarity_score * 0.6
        
        # Add other factors with lower weight (40%)
        completion_rate = metrics.get('completion_rate', 0.0)
        score += (1.0 - completion_rate) * 0.15
        
        overdue_count = metrics.get('overdue_count', 0)
        overdue_score = min(overdue_count / 10.0, 1.0)
        score += overdue_score * 0.15
        
        avg_delay = metrics.get('average_delay_days', 0.0)
        delay_score = min(avg_delay / 7.0, 1.0)
        score += delay_score * 0.05
        
        pending_ratio = metrics.get('pending_ratio', 0.0)
        score += pending_ratio * 0.05
    else:
        # Original calculation without similarity
        completion_rate = metrics.get('completion_rate', 0.0)
        score += (1.0 - completion_rate) * 0.3
        
        overdue_count = metrics.get('overdue_count', 0)
        overdue_score = min(overdue_count / 10.0, 1.0)
        score += overdue_score * 0.3
        
        avg_delay = metrics.get('average_delay_days', 0.0)
        delay_score = min(avg_delay / 7.0, 1.0)
        score += delay_score * 0.2
        
        pending_ratio = metrics.get('pending_ratio', 0.0)
        score += pending_ratio * 0.2
    
    return min(round(score, 2), 1.0)

def get_risk_level(score: float) -> str:
    """Convert score to risk level"""
    if score < 0.3:
        return "low"
    elif score < 0.6:
        return "medium"
    else:
        return "high"

