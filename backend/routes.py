from flask import Blueprint, request, jsonify
from models import Task
from db_models import TaskModel, MoodHistoryModel
from openai_service import OpenAIService
from middleware import require_auth
from datetime import datetime
import json

api = Blueprint('api', __name__)

def get_user_id():
    """Get current user ID from request"""
    if hasattr(request, 'current_user'):
        user = request.current_user
        # Handle both MongoDB ObjectId and string IDs
        if isinstance(user.get('_id'), str):
            return user.get('_id')
        elif hasattr(user.get('_id'), '__str__'):
            return str(user.get('_id'))
        return user.get('id')
    return None

@api.route('/mood/detect', methods=['POST'])
@require_auth
def detect_mood():
    """Detect mood from text input"""
    try:
        user_id = get_user_id()
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'Text is required'}), 400
        
        result = OpenAIService.detect_mood(text)
        
        # Store mood history in MongoDB
        mood_entry = {
            'mood': result.get('mood', 'neutral'),
            'confidence': result.get('confidence', 0.5),
            'text': text
        }
        MoodHistoryModel.create(user_id, mood_entry)
        
        return jsonify(result), 200
    except Exception as e:
        import traceback
        print(f"Mood detection error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@api.route('/mood/history', methods=['GET'])
@require_auth
def get_mood_history():
    """Get mood history"""
    try:
        user_id = get_user_id()
        limit = request.args.get('limit', 10, type=int)
        
        user_mood_history = MoodHistoryModel.find_by_user(user_id, limit=limit)
        return jsonify(user_mood_history), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/tasks/extract', methods=['POST'])
@require_auth
def extract_tasks():
    """Extract tasks from unstructured text"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'Text is required'}), 400
        
        extracted_tasks = OpenAIService.extract_tasks(text)
        
        return jsonify({'tasks': extracted_tasks}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/tasks', methods=['GET'])
@require_auth
def get_tasks():
    """Get all tasks for current user"""
    try:
        user_id = get_user_id()
        status = request.args.get('status')
        category = request.args.get('category')
        
        if status == 'in_progress':
            user_tasks = TaskModel.find_by_user(user_id, status='in_progress_or_pending', category=category)
        else:
            user_tasks = TaskModel.find_by_user(user_id, status=status, category=category)
        
        return jsonify(user_tasks), 200
    except Exception as e:
        import traceback
        print(f"Get tasks error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@api.route('/tasks', methods=['POST'])
@require_auth
def create_task():
    """Create a new task"""
    try:
        user_id = get_user_id()
        data = request.get_json()
        
        task_data = {
            'title': data.get('title', ''),
            'description': data.get('description', ''),
            'priority': data.get('priority', 'medium'),
            'category': data.get('category', 'other'),
            'estimated_duration': data.get('estimated_duration') if data.get('estimated_duration') is not None else None,
            'deadline': data.get('deadline'),
            'status': data.get('status', 'pending')
        }
        
        task = TaskModel.create(user_id, task_data)
        
        return jsonify(task), 201
    except Exception as e:
        import traceback
        print(f"Create task error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@api.route('/tasks/batch', methods=['POST'])
@require_auth
def create_tasks_batch():
    """Create multiple tasks at once"""
    try:
        user_id = get_user_id()
        data = request.get_json()
        tasks_data = data.get('tasks', [])
        
        created_tasks = []
        for task_item in tasks_data:
            task_data = {
                'title': task_item.get('title', ''),
                'description': task_item.get('description', ''),
                'priority': task_item.get('priority', 'medium'),
                'category': task_item.get('category', 'other'),
                'estimated_duration': task_item.get('estimated_duration') if task_item.get('estimated_duration') is not None else None,
                'deadline': task_item.get('deadline'),
                'status': task_item.get('status', 'pending')
            }
            task = TaskModel.create(user_id, task_data)
            created_tasks.append(task)
        
        return jsonify({'tasks': created_tasks}), 201
    except Exception as e:
        import traceback
        print(f"Create tasks batch error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@api.route('/tasks/<task_id>', methods=['GET'])
@require_auth
def get_task(task_id):
    """Get a specific task"""
    try:
        user_id = get_user_id()
        task = TaskModel.find_by_id(task_id)
        
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        # Verify task belongs to user
        if task.get('user_id') != user_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        return jsonify(task), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/tasks/<task_id>', methods=['PUT'])
@require_auth
def update_task(task_id):
    """Update a task"""
    try:
        user_id = get_user_id()
        task = TaskModel.find_by_id(task_id)
        
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        # Verify task belongs to user
        if task.get('user_id') != user_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        updates = {}
        
        allowed_fields = ['title', 'description', 'priority', 'status', 'category', 'estimated_duration', 'deadline']
        for field in allowed_fields:
            if field in data:
                updates[field] = data[field]
        
        updated_task = TaskModel.update(task_id, updates)
        
        if not updated_task:
            return jsonify({'error': 'Failed to update task'}), 500
        
        return jsonify(updated_task), 200
    except Exception as e:
        import traceback
        print(f"Update task error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@api.route('/tasks/<task_id>', methods=['DELETE'])
@require_auth
def delete_task(task_id):
    """Delete a task"""
    try:
        user_id = get_user_id()
        task = TaskModel.find_by_id(task_id)
        
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        # Verify task belongs to user
        if task.get('user_id') != user_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        success = TaskModel.delete(task_id)
        
        if not success:
            return jsonify({'error': 'Failed to delete task'}), 500
        
        return jsonify({'message': 'Task deleted'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/tasks/schedule', methods=['POST'])
@require_auth
def schedule_tasks():
    """Get adaptive schedule based on mood"""
    try:
        user_id = get_user_id()
        data = request.get_json()
        current_mood = data.get('mood', 'neutral')
        
        # Get pending tasks from MongoDB
        pending_tasks = TaskModel.find_by_user(user_id, status='pending')
        
        recommendations = OpenAIService.recommend_tasks(current_mood, pending_tasks)
        
        # Sort tasks by recommendation
        recommended_ids = recommendations.get('recommended_tasks', [])
        recommended_tasks = [t for t in pending_tasks if t.get('id') in recommended_ids]
        other_tasks = [t for t in pending_tasks if t.get('id') not in recommended_ids]
        
        schedule = {
            'recommended': recommended_tasks,
            'other': other_tasks,
            'reasoning': recommendations.get('reasoning', ''),
            'energy_level': recommendations.get('energy_level', 'medium')
        }
        
        return jsonify(schedule), 200
    except Exception as e:
        import traceback
        print(f"Schedule tasks error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@api.route('/predict/procrastination', methods=['POST'])
@require_auth
def predict_procrastination():
    """Predict procrastination likelihood based on task similarity"""
    try:
        user_id = get_user_id()
        data = request.get_json() or {}
        current_task = data.get('task')  # Optional: current task to analyze
        
        # Get all tasks from MongoDB
        from db_models import TaskModel
        all_tasks = TaskModel.find_by_user(user_id)
        
        # If current task provided, use it for similarity analysis
        # Otherwise, analyze overall procrastination
        if current_task:
            prediction = OpenAIService.predict_procrastination(
                all_tasks, 
                user_id=user_id, 
                current_task=current_task
            )
        else:
            # Overall prediction without specific task
            prediction = OpenAIService.predict_procrastination(all_tasks, user_id=user_id)
        
        return jsonify(prediction), 200
    except Exception as e:
        import traceback
        print(f"Procrastination prediction error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500
