from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from sockets.handlers import get_user_sid_map

main_bp = Blueprint('main', __name__)

@main_bp.route('/api/health', methods=['GET'])
def health_check():
    """Vérifier que l'API fonctionne"""
    return jsonify({
        'status': 'healthy',
        'message': 'API Blog Personnel est opérationnelle'
    }), 200


@main_bp.route('/api/debug/sockets', methods=['GET'])
@jwt_required()
def debug_sockets():
    """Show current connected users (debug only)"""
    return jsonify({
        'connected_users': {str(user_id): sid for user_id, sid in get_user_sid_map().items()}
    }), 200