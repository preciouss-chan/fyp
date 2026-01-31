from flask import Blueprint, request, jsonify
from db_models import UserModel
from auth import hash_password, verify_password, create_access_token, get_current_user
from datetime import datetime
import re

auth = Blueprint('auth', __name__)

def validate_email(email):
    """Simple email validation"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@auth.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        # Validation
        if not username:
            return jsonify({'error': 'Username is required'}), 400
        if len(username) < 3:
            return jsonify({'error': 'Username must be at least 3 characters'}), 400
        if not email:
            return jsonify({'error': 'Email is required'}), 400
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        if not password:
            return jsonify({'error': 'Password is required'}), 400
        if len(password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters'}), 400
        
        # Check if user already exists
        if UserModel.find_by_username(username):
            return jsonify({'error': 'Username already exists'}), 400
        if UserModel.find_by_email(email):
            return jsonify({'error': 'Email already exists'}), 400
        
        # Create new user
        password_hash = hash_password(password)
        
        new_user = {
            'username': username,
            'email': email,
            'password_hash': password_hash
        }
        
        user_id = UserModel.create(new_user)
        
        # Create access token
        access_token = create_access_token(data={"sub": user_id})
        
        return jsonify({
            'message': 'User registered successfully',
            'user': {
                'id': user_id,
                'username': username,
                'email': email
            },
            'access_token': access_token,
            'token_type': 'bearer'
        }), 201
        
    except Exception as e:
        import traceback
        print(f"Login error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': f'Login failed: {str(e)}'}), 500

@auth.route('/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        if not username:
            return jsonify({'error': 'Username is required'}), 400
        if not password:
            return jsonify({'error': 'Password is required'}), 400
        
        # Find user by username or email
        user = UserModel.find_by_username(username)
        if not user:
            user = UserModel.find_by_email(username)
        
        if not user:
            return jsonify({'error': 'Invalid username or password'}), 401
        
        # Verify password
        if not verify_password(password, user.get('password_hash')):
            return jsonify({'error': 'Invalid username or password'}), 401
        
        # Create access token
        user_id = str(user['_id'])
        access_token = create_access_token(data={"sub": user_id})
        
        return jsonify({
            'message': 'Login successful',
            'user': {
                'id': user_id,
                'username': user.get('username'),
                'email': user.get('email')
            },
            'access_token': access_token,
            'token_type': 'bearer'
        }), 200
        
    except Exception as e:
        import traceback
        print(f"Login error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': f'Login failed: {str(e)}'}), 500

@auth.route('/logout', methods=['POST'])
def logout():
    """Logout user (client-side token removal)"""
    return jsonify({'message': 'Logged out successfully'}), 200

@auth.route('/me', methods=['GET'])
def get_current_user_info():
    """Get current user information"""
    try:
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'Authorization header missing'}), 401
        
        token = auth_header.split(' ')[1] if ' ' in auth_header else auth_header
        user_id = None
        
        # Decode token to get user_id
        from auth import verify_token
        payload = verify_token(token)
        if payload:
            user_id = payload.get('sub')
        
        if not user_id:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Get user from database
        user = UserModel.find_by_id(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'id': str(user['_id']),
            'username': user.get('username'),
            'email': user.get('email'),
            'created_at': user.get('created_at').isoformat() if user.get('created_at') else None
        }), 200
        
    except Exception as e:
        import traceback
        print(f"Login error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': f'Login failed: {str(e)}'}), 500

