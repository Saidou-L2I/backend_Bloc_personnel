from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from models import db, User
from utils.helpers import get_current_user_id

users_bp = Blueprint('users', __name__)

@users_bp.route('/api/users/search', methods=['GET'])
@jwt_required()
def search_users():
    """Rechercher des utilisateurs"""
    query = request.args.get('q', '').strip()

    if len(query) < 2:
        return jsonify({'users': []}), 200

    current_user_id = get_current_user_id()

    # Recherche par username ou nom complet
    users = User.query.filter(
        (User.username.ilike(f'%{query}%')) | (User.full_name.ilike(f'%{query}%'))
    ).filter(User.id != current_user_id).limit(20).all()

    return jsonify({
        'users': [user.to_dict() for user in users]
    }), 200


@users_bp.route('/api/users/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user_profile(user_id):
    """Obtenir le profil d'un utilisateur"""
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'Utilisateur non trouvé'}), 404

    return jsonify({'user': user.to_dict(include_stats=True)}), 200