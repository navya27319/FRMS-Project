import jwt
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, current_app
from backend.models.entities import db, User

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

def generate_token(user):
    payload = {
        'user_id': user.id,
        'username': user.username,
        'role': user.role,
        'full_name': user.full_name,
        'department': user.department,
        'plant_location': user.plant_location,
        'exp': datetime.utcnow() + timedelta(days=7)
    }
    secret = current_app.config.get('JWT_SECRET_KEY', 'msil-frms-jwt-token-key-2026')
    return jwt.encode(payload, secret, algorithm='HS256')

def get_current_user_from_token(req):
    auth_header = req.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return None
    token = auth_header.split(' ')[1]
    secret = current_app.config.get('JWT_SECRET_KEY', 'msil-frms-jwt-token-key-2026')
    try:
        payload = jwt.decode(token, secret, algorithms=['HS256'])
        return User.query.get(payload['user_id'])
    except Exception:
        return None

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    username_or_email = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username_or_email or not password:
        return jsonify({'error': 'Username and password are required'}), 400

    user = User.query.filter(
        (User.username == username_or_email) | (User.email == username_or_email)
    ).first()

    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid credentials. Please check username or password.'}), 401

    token = generate_token(user)
    return jsonify({
        'token': token,
        'user': user.to_dict(),
        'message': f'Welcome back, {user.full_name}'
    }), 200

@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    user = get_current_user_from_token(request)
    if not user:
        return jsonify({'error': 'Unauthorized or token expired'}), 401
    return jsonify({'user': user.to_dict()}), 200

@auth_bp.route('/switch-role', methods=['POST'])
def switch_role():
    """Demo-friendly role switching to quickly test role-based UI perspectives"""
    data = request.get_json() or {}
    role = data.get('role', 'supervisor')
    
    user = User.query.filter_by(role=role).first()
    if not user:
        # Fallback to any user
        user = User.query.first()
    
    token = generate_token(user)
    return jsonify({
        'token': token,
        'user': user.to_dict(),
        'message': f'Switched role to {user.role.replace("_", " ").title()} ({user.full_name})'
    }), 200
