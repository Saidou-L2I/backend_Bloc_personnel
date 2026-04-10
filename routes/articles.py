from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from models import db, User, Article, Comment, Reaction, friendships
from utils.helpers import get_current_user_id
from datetime import datetime, timezone

articles_bp = Blueprint('articles', __name__)

@articles_bp.route('/api/articles', methods=['GET'])
@jwt_required()
def get_feed():
    """Obtenir le fil d'actualité (articles publics des amis + ses propres articles)"""
    current_user_id = get_current_user_id()
    current_user = User.query.get(current_user_id)

    # Récupérer les IDs des amis acceptés
    friends_ids = db.session.query(User.id).join(
        friendships,
        ((friendships.c.user_id == current_user_id) & (friendships.c.friend_id == User.id)) |
        ((friendships.c.friend_id == current_user_id) & (friendships.c.user_id == User.id))
    ).filter(friendships.c.status == 'accepted').all()

    friends_ids = [f[0] for f in friends_ids]

    # Récupérer les IDs des utilisateurs qui ont bloqué l'utilisateur actuel
    blocked_by_ids = db.session.query(friendships.c.user_id).filter(
        (friendships.c.friend_id == current_user_id) &
        (friendships.c.status == 'blocked')
    ).all()
    blocked_by_ids = [b[0] for b in blocked_by_ids]

    # Articles publics des amis (non bloqués) + propres articles
    articles = Article.query.filter(
        ((Article.author_id.in_(friends_ids)) & (Article.is_public == True) & (~Article.author_id.in_(blocked_by_ids))) |
        (Article.author_id == current_user_id)
    ).order_by(Article.created_at.desc()).limit(50).all()

    return jsonify({
        'articles': [article.to_dict(include_stats=True) for article in articles]
    }), 200


@articles_bp.route('/api/articles/my', methods=['GET'])
@jwt_required()
def get_my_articles():
    """Obtenir ses propres articles"""
    current_user_id = get_current_user_id()

    articles = Article.query.filter_by(author_id=current_user_id).order_by(
        Article.created_at.desc()
    ).all()

    return jsonify({
        'articles': [article.to_dict(include_stats=True) for article in articles]
    }), 200


@articles_bp.route('/api/articles', methods=['POST'])
@jwt_required()
def create_article():
    """Créer un nouvel article"""
    current_user_id = get_current_user_id()
    data = request.get_json()

    # Validation
    if not data.get('title') or not data.get('content'):
        return jsonify({'error': 'Titre et contenu requis'}), 400

    article = Article(
        title=data['title'],
        content=data['content'],
        is_public=data.get('is_public', True),
        allow_comments=data.get('allow_comments', True),
        author_id=current_user_id
    )

    db.session.add(article)
    db.session.commit()

    return jsonify({
        'message': 'Article créé',
        'article': article.to_dict()
    }), 201


@articles_bp.route('/api/articles/<int:article_id>', methods=['GET'])
@jwt_required()
def get_article(article_id):
    """Obtenir un article spécifique"""
    current_user_id = get_current_user_id()
    article = Article.query.get(article_id)

    if not article:
        return jsonify({'error': 'Article non trouvé'}), 404

    # Vérifier les permissions
    if article.author_id != current_user_id:
        if not article.is_public:
            return jsonify({'error': 'Article privé'}), 403

        # Vérifier si ami
        current_user = User.query.get(current_user_id)
        if not current_user.is_friend_with(article.author_id):
            return jsonify({'error': 'Non autorisé'}), 403

        # Vérifier si bloqué
        if current_user.is_blocked_by(article.author_id):
            return jsonify({'error': 'Accès refusé'}), 403

    return jsonify({'article': article.to_dict(include_stats=True)}), 200


@articles_bp.route('/api/articles/<int:article_id>', methods=['PUT'])
@jwt_required()
def update_article(article_id):
    """Modifier un article"""
    current_user_id = get_current_user_id()
    article = Article.query.get(article_id)

    if not article:
        return jsonify({'error': 'Article non trouvé'}), 404

    if article.author_id != current_user_id:
        return jsonify({'error': 'Non autorisé'}), 403

    data = request.get_json()

    if 'title' in data:
        article.title = data['title']
    if 'content' in data:
        article.content = data['content']
    if 'is_public' in data:
        article.is_public = data['is_public']
    if 'allow_comments' in data:
        article.allow_comments = data['allow_comments']

    article.updated_at = datetime.now(timezone.utc)
    db.session.commit()

    return jsonify({
        'message': 'Article modifié',
        'article': article.to_dict(include_stats=True)
    }), 200


@articles_bp.route('/api/articles/<int:article_id>', methods=['DELETE'])
@jwt_required()
def delete_article(article_id):
    """Supprimer un article"""
    current_user_id = get_current_user_id()
    article = Article.query.get(article_id)

    if not article:
        return jsonify({'error': 'Article non trouvé'}), 404

    if article.author_id != current_user_id:
        return jsonify({'error': 'Non autorisé'}), 403

    db.session.delete(article)
    db.session.commit()

    return jsonify({'message': 'Article supprimé'}), 200


# ============= ROUTES COMMENTAIRES =============

@articles_bp.route('/api/articles/<int:article_id>/comments', methods=['GET'])
@jwt_required()
def get_article_comments(article_id):
    """Obtenir les commentaires d'un article"""
    current_user_id = get_current_user_id()
    article = Article.query.get(article_id)

    if not article:
        return jsonify({'error': 'Article non trouvé'}), 404

    # Vérifier les permissions
    if article.author_id != current_user_id:
        if not article.is_public:
            return jsonify({'error': 'Article privé'}), 403

        current_user = User.query.get(current_user_id)
        if not current_user.is_friend_with(article.author_id):
            return jsonify({'error': 'Non autorisé'}), 403

        if current_user.is_blocked_by(article.author_id):
            return jsonify({'error': 'Accès refusé'}), 403

    comments = Comment.query.filter_by(article_id=article_id).order_by(Comment.created_at.asc()).all()

    return jsonify({
        'comments': [comment.to_dict() for comment in comments]
    }), 200


@articles_bp.route('/api/articles/<int:article_id>/comments', methods=['POST'])
@jwt_required()
def create_comment(article_id):
    """Créer un commentaire sur un article"""
    current_user_id = get_current_user_id()
    article = Article.query.get(article_id)

    if not article:
        return jsonify({'error': 'Article non trouvé'}), 404

    # Vérifier les permissions
    if article.author_id != current_user_id:
        if not article.is_public:
            return jsonify({'error': 'Article privé'}), 403

        if not article.allow_comments:
            return jsonify({'error': 'Commentaires désactivés'}), 403

        current_user = User.query.get(current_user_id)
        if not current_user.is_friend_with(article.author_id):
            return jsonify({'error': 'Non autorisé'}), 403

        if current_user.is_blocked_by(article.author_id):
            return jsonify({'error': 'Accès refusé'}), 403

    data = request.get_json()
    if not data or not data.get('content', '').strip():
        return jsonify({'error': 'Contenu requis'}), 400

    comment = Comment(
        content=data['content'].strip(),
        author_id=current_user_id,
        article_id=article_id
    )

    db.session.add(comment)
    db.session.commit()

    return jsonify({
        'message': 'Commentaire ajouté',
        'comment': comment.to_dict()
    }), 201


@articles_bp.route('/api/comments/<int:comment_id>', methods=['DELETE'])
@jwt_required()
def delete_comment(comment_id):
    """Supprimer un commentaire"""
    current_user_id = get_current_user_id()
    comment = Comment.query.get(comment_id)

    if not comment:
        return jsonify({'error': 'Commentaire non trouvé'}), 404

    # Vérifier les permissions (auteur du commentaire ou auteur de l'article)
    if comment.author_id != current_user_id and comment.article.author_id != current_user_id:
        return jsonify({'error': 'Non autorisé'}), 403

    db.session.delete(comment)
    db.session.commit()

    return jsonify({'message': 'Commentaire supprimé'}), 200


# ============= ROUTES RÉACTIONS =============

@articles_bp.route('/api/articles/<int:article_id>/reactions', methods=['GET'])
@jwt_required()
def get_article_reactions(article_id):
    """Obtenir les réactions d'un article"""
    current_user_id = get_current_user_id()
    article = Article.query.get(article_id)

    if not article:
        return jsonify({'error': 'Article non trouvé'}), 404

    # Vérifier les permissions
    if article.author_id != current_user_id:
        if not article.is_public:
            return jsonify({'error': 'Article privé'}), 403

        current_user = User.query.get(current_user_id)
        if not current_user.is_friend_with(article.author_id):
            return jsonify({'error': 'Non autorisé'}), 403

        if current_user.is_blocked_by(article.author_id):
            return jsonify({'error': 'Accès refusé'}), 403

    reactions = Reaction.query.filter_by(article_id=article_id).order_by(Reaction.created_at.desc()).all()

    return jsonify({
        'reactions': [reaction.to_dict() for reaction in reactions]
    }), 200


@articles_bp.route('/api/articles/<int:article_id>/reactions', methods=['POST'])
@jwt_required()
def create_or_update_reaction(article_id):
    """Créer ou modifier une réaction sur un article"""
    current_user_id = get_current_user_id()
    article = Article.query.get(article_id)

    if not article:
        return jsonify({'error': 'Article non trouvé'}), 404

    # Vérifier les permissions
    if article.author_id != current_user_id:
        if not article.is_public:
            return jsonify({'error': 'Article privé'}), 403

        current_user = User.query.get(current_user_id)
        if not current_user.is_friend_with(article.author_id):
            return jsonify({'error': 'Non autorisé'}), 403

        if current_user.is_blocked_by(article.author_id):
            return jsonify({'error': 'Accès refusé'}), 403

    data = request.get_json()
    if not data:
        return jsonify({'error': 'Données requises'}), 400

    reaction_type = data.get('type', '').strip()
    custom_text = data.get('custom_text', '').strip() if data.get('custom_text') else None

    if not reaction_type:
        return jsonify({'error': 'Type de réaction requis'}), 400

    # Validation du texte personnalisé
    if custom_text and len(custom_text) > 100:
        return jsonify({'error': 'Le texte personnalisé ne peut pas dépasser 100 caractères'}), 400

    # Si c'est du texte personnalisé, utiliser un type spécial
    if custom_text:
        reaction_type = 'custom'
    elif reaction_type not in Reaction.PREDEFINED_REACTIONS:
        return jsonify({'error': f'Type de réaction invalide. Types autorisés: {", ".join(Reaction.PREDEFINED_REACTIONS.keys())} ou texte personnalisé'}), 400

    # Vérifier si l'utilisateur a déjà cette réaction (même type)
    if reaction_type == 'custom' and custom_text:
        # Pour les réactions personnalisées, chaque texte est unique
        existing_reaction = Reaction.query.filter_by(
            author_id=current_user_id,
            article_id=article_id,
            type='custom',
            custom_text=custom_text
        ).first()
    else:
        # Pour les émojis prédéfinis, une seule par type
        existing_reaction = Reaction.query.filter_by(
            author_id=current_user_id,
            article_id=article_id,
            type=reaction_type
        ).first()

    if existing_reaction:
        # Réaction identique existe, la supprimer (toggle off)
        db.session.delete(existing_reaction)
        db.session.commit()
        return jsonify({'message': 'Réaction supprimée'}), 200
    else:
        # Créer une nouvelle réaction
        reaction = Reaction(
            type=reaction_type,
            custom_text=custom_text,
            author_id=current_user_id,
            article_id=article_id
        )
        db.session.add(reaction)
        db.session.commit()
        return jsonify({
            'message': 'Réaction ajoutée',
            'reaction': reaction.to_dict()
        }), 201


@articles_bp.route('/api/articles/<int:article_id>/reactions/mine', methods=['GET'])
@jwt_required()
def get_my_reactions(article_id):
    """Obtenir toutes ses réactions sur un article"""
    current_user_id = get_current_user_id()

    reactions = Reaction.query.filter_by(
        author_id=current_user_id,
        article_id=article_id
    ).all()

    return jsonify({
        'reactions': [reaction.to_dict() for reaction in reactions]
    }), 200