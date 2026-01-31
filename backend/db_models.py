from datetime import datetime
from database import users_collection, tasks_collection, mood_history_collection, db
from bson import ObjectId

def check_db_connection():
    """Check if database is connected"""
    if db is None:
        raise Exception("MongoDB not connected. Please start MongoDB and restart the server.")

class UserModel:
    @staticmethod
    def create(user_data):
        """Create a new user"""
        if users_collection is None:
            raise Exception("MongoDB not connected. Please start MongoDB and restart the server.")
        user_data['created_at'] = datetime.now()
        result = users_collection.insert_one(user_data)
        return str(result.inserted_id)
    
    @staticmethod
    def find_by_username(username):
        """Find user by username"""
        if users_collection is None:
            raise Exception("MongoDB not connected. Please start MongoDB and restart the server.")
        return users_collection.find_one({'username': username})
    
    @staticmethod
    def find_by_email(email):
        """Find user by email"""
        if users_collection is None:
            raise Exception("MongoDB not connected. Please start MongoDB and restart the server.")
        return users_collection.find_one({'email': email})
    
    @staticmethod
    def find_by_id(user_id):
        """Find user by ID"""
        if users_collection is None:
            raise Exception("MongoDB not connected. Please start MongoDB and restart the server.")
        try:
            return users_collection.find_one({'_id': ObjectId(user_id)})
        except:
            return None
    
    @staticmethod
    def update(user_id, updates):
        """Update user"""
        try:
            result = users_collection.update_one(
                {'_id': ObjectId(user_id)},
                {'$set': updates}
            )
            return result.modified_count > 0
        except:
            return False

class TaskModel:
    @staticmethod
    def create(user_id, task_data):
        """Create a new task"""
        check_db_connection()
        task_data['user_id'] = user_id
        task_data['created_at'] = datetime.now()
        task_data['status'] = task_data.get('status', 'pending')
        if '_id' in task_data:
            del task_data['_id']  # Remove if present
        result = tasks_collection.insert_one(task_data)
        task_data['_id'] = result.inserted_id
        return TaskModel._to_dict(task_data)
    
    @staticmethod
    def find_by_user(user_id, status=None, category=None):
        """Find all tasks for a user"""
        check_db_connection()
        query = {'user_id': user_id}
        if status:
            # Special case: 'in_progress_or_pending' means show both pending and in_progress
            if status == 'in_progress_or_pending':
                query['status'] = {'$in': ['pending', 'in_progress']}
            else:
                query['status'] = status
        if category:
            query['category'] = category
        
        tasks = tasks_collection.find(query).sort('created_at', -1)
        return [TaskModel._to_dict(task) for task in tasks]
    
    @staticmethod
    def find_by_id(task_id):
        """Find task by ID"""
        check_db_connection()
        try:
            task = tasks_collection.find_one({'_id': ObjectId(task_id)})
            return TaskModel._to_dict(task) if task else None
        except:
            return None
    
    @staticmethod
    def update(task_id, updates):
        """Update a task"""
        check_db_connection()
        try:
            if 'status' in updates and updates['status'] == 'completed':
                updates['completed_at'] = datetime.now()
            elif 'status' in updates and updates['status'] != 'completed':
                updates['completed_at'] = None
            
            result = tasks_collection.update_one(
                {'_id': ObjectId(task_id)},
                {'$set': updates}
            )
            if result.modified_count > 0:
                return TaskModel.find_by_id(task_id)
            return None
        except Exception as e:
            print(f"Error updating task: {e}")
            return None
    
    @staticmethod
    def delete(task_id):
        """Delete a task"""
        check_db_connection()
        try:
            result = tasks_collection.delete_one({'_id': ObjectId(task_id)})
            return result.deleted_count > 0
        except:
            return False
    
    @staticmethod
    def find_similar_tasks(user_id, task_title, task_category=None, limit=10):
        """Find similar tasks based on title and category"""
        check_db_connection()
        query = {
            'user_id': user_id,
            'title': {'$regex': task_title, '$options': 'i'}  
        }
        if task_category:
            query['category'] = task_category
        
        tasks = tasks_collection.find(query).sort('created_at', -1).limit(limit)
        return [TaskModel._to_dict(task) for task in tasks]
    
    @staticmethod
    def get_completion_rate_for_similar_tasks(user_id, task_title, task_category=None):
        """Get completion rate for similar tasks"""
        similar_tasks = TaskModel.find_similar_tasks(user_id, task_title, task_category, limit=50)
        if not similar_tasks:
            return None
        
        completed = [t for t in similar_tasks if t.get('status') == 'completed']
        completion_rate = len(completed) / len(similar_tasks)
        
        return {
            'completion_rate': completion_rate,
            'total_similar': len(similar_tasks),
            'completed_similar': len(completed)
        }
    
    @staticmethod
    def _to_dict(task):
        """Convert MongoDB document to dictionary"""
        if not task:
            return None
        
        task_dict = {
            'id': str(task['_id']),
            'user_id': task.get('user_id'),
            'title': task.get('title', ''),
            'description': task.get('description', ''),
            'priority': task.get('priority', 'medium'),
            'status': task.get('status', 'pending'),
            'category': task.get('category', 'other'),
            'estimated_duration': task.get('estimated_duration', 30),
            'deadline': task.get('deadline'),
            'created_at': task.get('created_at').isoformat() if task.get('created_at') else None,
            'completed_at': task.get('completed_at').isoformat() if task.get('completed_at') else None
        }
        return task_dict

class MoodHistoryModel:
    @staticmethod
    def create(user_id, mood_data):
        """Create a mood history entry"""
        check_db_connection()
        mood_data['user_id'] = user_id
        mood_data['timestamp'] = datetime.now()
        result = mood_history_collection.insert_one(mood_data)
        return str(result.inserted_id)
    
    @staticmethod
    def find_by_user(user_id, limit=10):
        """Find mood history for a user"""
        check_db_connection()
        moods = mood_history_collection.find({'user_id': user_id})\
            .sort('timestamp', -1)\
            .limit(limit)
        return [MoodHistoryModel._to_dict(mood) for mood in moods]
    
    @staticmethod
    def _to_dict(mood):
        """Convert MongoDB document to dictionary"""
        if not mood:
            return None
        
        return {
            'id': str(mood['_id']),
            'user_id': mood.get('user_id'),
            'mood': mood.get('mood'),
            'confidence': mood.get('confidence'),
            'text': mood.get('text'),
            'timestamp': mood.get('timestamp').isoformat() if mood.get('timestamp') else None
        }

