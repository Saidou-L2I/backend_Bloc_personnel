from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from models import db
from flask_socketio import SocketIO

# Import blueprints
from routes.auth import auth_bp
from routes.users import users_bp
from routes.friends import friends_bp
from routes.chat import chat_bp
from routes.articles import articles_bp
from routes.main import main_bp

# Import socket handlers
from sockets.handlers import init_socket_handlers

# Create Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
CORS(app,
     resources={r"/api/*": {
         "origins": ["http://localhost:3000", "http://localhost:3001"],
         "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
         "allow_headers": ["Content-Type", "Authorization"],
         "supports_credentials": True
     }})
jwt = JWTManager(app)
db.init_app(app)

# Real-time communication
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize socket handlers
init_socket_handlers(socketio)

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(users_bp)
app.register_blueprint(friends_bp)
app.register_blueprint(chat_bp)
app.register_blueprint(articles_bp)
app.register_blueprint(main_bp)

# JWT Error handlers
@jwt.unauthorized_loader
def handle_auth_error(e):
    """Gère les erreurs d'authentification JWT"""
    return jsonify({'error': 'Token manquant ou invalide'}), 401

@jwt.invalid_token_loader
def handle_invalid_token(e):
    """Gère les tokens invalides"""
    return jsonify({'error': 'Token invalide'}), 401

@jwt.expired_token_loader
def handle_expired_token(e):
    """Gère les tokens expirés"""
    return jsonify({'error': 'Token expiré'}), 401

@app.errorhandler(Exception)
def handle_jwt_error(e):
    """Gère les erreurs JWT et autres erreurs"""
    error_str = str(e)
    if 'jwt' in error_str.lower() or 'token' in error_str.lower():
        return jsonify({'error': 'Token invalide ou expiré'}), 401
    # Pour les autres erreurs, laisser Flask les gérer
    return None

# Database initialization
with app.app_context():
    db.create_all()
    print("✅ Base de données initialisée")

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Route non trouvée'}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Erreur interne du serveur'}), 500

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 Démarrage de l'API Blog Personnel")
    print("="*50)
    print("📍 URL: http://localhost:5000")
    print("📚 Documentation: Voir README.md")
    print("="*50 + "\n")

    # Use waitress on Windows instead of eventlet/socketio to avoid port binding issues
    try:
        from waitress import serve
        print("✅ Serveur Waitress en cours de démarrage...\n")
        serve(app, host='127.0.0.1', port=5000)
    except ImportError:
        print("⚠️  Waitress non installé, utilisation de Werkzeug par défaut...\n")
        app.run(debug=True, host='127.0.0.1', port=5000)



