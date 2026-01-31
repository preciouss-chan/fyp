from difflib import SequenceMatcher
from typing import List, Dict, Optional
from db_models import TaskModel

def calculate_string_similarity(str1: str, str2: str) -> float:
    """Calculate similarity between two strings (0.0 - 1.0)"""
    if not str1 or not str2:
        return 0.0
    return SequenceMatcher(None, str1.lower(), str2.lower()).ratio()

def find_similar_tasks(user_id: str, current_task: Dict, all_tasks: List[Dict], threshold: float = 0.4) -> List[Dict]:
    """
    Find tasks similar to the current task based on title and category.
    Returns list of similar tasks with similarity scores.
    """
    similar_tasks = []
    current_title = current_task.get('title', '').lower()
    current_category = current_task.get('category', '')
    
    for task in all_tasks:
        if task.get('id') == current_task.get('id'):
            continue
        
        task_title = task.get('title', '').lower()
        task_category = task.get('category', '')
        
        title_similarity = calculate_string_similarity(current_title, task_title)
        
        category_match = 0.2 if current_category and current_category == task_category else 0
        
        similarity_score = title_similarity + category_match
        
        if similarity_score >= threshold:
            task_with_score = task.copy()
            task_with_score['similarity_score'] = similarity_score
            similar_tasks.append(task_with_score)
    
    similar_tasks.sort(key=lambda x: x.get('similarity_score', 0), reverse=True)
    
    return similar_tasks

def calculate_similarity_based_procrastination(user_id: str, task: Dict, all_user_tasks: List[Dict]) -> Dict:
    """
    Calculate procrastination likelihood based on similar task completion history.
    Returns a dictionary with similarity-based metrics.
    """
    similar_tasks = find_similar_tasks(user_id, task, all_user_tasks, threshold=0.3)
    
    if not similar_tasks:
        return {
            'has_similar_tasks': False,
            'similarity_score': 0.0,
            'completion_rate_similar': 0.0,
            'procrastination_risk': 'high',
            'reason': 'No similar tasks found in history'
        }
    
    completed_similar = [t for t in similar_tasks if t.get('status') == 'completed']
    completion_rate = len(completed_similar) / len(similar_tasks) if similar_tasks else 0.0
    
    avg_similarity = sum(t.get('similarity_score', 0) for t in similar_tasks) / len(similar_tasks)
    
    if completion_rate >= 0.7:
        risk = 'low'
        reason = f'High completion rate ({completion_rate*100:.0f}%) for similar tasks'
    elif completion_rate >= 0.4:
        risk = 'medium'
        reason = f'Moderate completion rate ({completion_rate*100:.0f}%) for similar tasks'
    else:
        risk = 'high'
        reason = f'Low completion rate ({completion_rate*100:.0f}%) for similar tasks'
    
    return {
        'has_similar_tasks': True,
        'similarity_score': round(avg_similarity, 2),
        'completion_rate_similar': round(completion_rate, 2),
        'similar_tasks_count': len(similar_tasks),
        'completed_similar_count': len(completed_similar),
        'procrastination_risk': risk,
        'reason': reason,
        'top_similar_tasks': similar_tasks[:5]  
    }

