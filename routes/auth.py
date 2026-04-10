from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, jwt_required
from models import db, User
from utils.helpers import get_current_user_id

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/api/auth/register', methods=['POST'])
def register():
    """Inscription d'un nouvel utilisateur"""
    data = request.get_json()

    # Validation
    if not data.get('username') or not data.get('password') or not data.get('full_name'):
        return jsonify({'error': 'Tous les champs sont requis'}), 400

    # Vérifier si l'utilisateur existe déjà
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Ce nom d\'utilisateur existe déjà'}), 400

    # Créer l'utilisateur
    user = User(
        username=data['username'],
        full_name=data['full_name']
    )
    user.set_password(data['password'])

    db.session.add(user)
    db.session.commit()

    # Créer le token JWT
    access_token = create_access_token(identity=str(user.id))

    return jsonify({
        'message': 'Inscription réussie',
        'user': user.to_dict(),
        'access_token': access_token
    }), 201


@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    """Connexion d'un utilisateur"""
    data = request.get_json()

    # Validation
    if not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Nom d\'utilisateur et mot de passe requis'}), 400

    # Trouver l'utilisateur
    user = User.query.filter_by(username=data['username']).first()

    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Identifiants invalides'}), 401

    # Créer le token JWT
    access_token = create_access_token(identity=str(user.id))

    return jsonify({
        'message': 'Connexion réussie',
        'user': user.to_dict(include_stats=True),
        'access_token': access_token
    }), 200


@auth_bp.route('/api/auth/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Obtenir l'utilisateur connecté"""
    user_id = get_current_user_id()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'Utilisateur non trouvé'}), 404

    return jsonify({'user': user.to_dict(include_stats=True)}), 200