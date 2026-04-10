from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timezone
from .associations import db, friendships

class User(db.Model):
    """Modèle utilisateur"""
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relations
    articles = db.relationship('Article', backref='author', lazy='dynamic', cascade='all, delete-orphan')

    # Amis (relation many-to-many avec self)
    friends = db.relationship(
        'User',
        secondary=friendships,
        primaryjoin=(friendships.c.user_id == id),
        secondaryjoin=(friendships.c.friend_id == id),
        backref=db.backref('friend_of', lazy='dynamic'),
        lazy='dynamic'
    )

    def set_password(self, password):
        """Hash le mot de passe"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Vérifie le mot de passe"""
        return check_password_hash(self.password_hash, password)

    def to_dict(self, include_stats=False):
        """Convertit l'utilisateur en dictionnaire"""
        data = {
            'id': self.id,
            'full_name': self.full_name,
            'username': self.username,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

        if include_stats:
            data['stats'] = {
                'articles_count': self.articles.count(),
                'friends_count': self.get_friends_count()
            }

        return data

    def get_friends_count(self):
        """Retourne le nombre d'amis acceptés"""
        return db.session.query(friendships).filter(
            ((friendships.c.user_id == self.id) | (friendships.c.friend_id == self.id)) &
            (friendships.c.status == 'accepted')
        ).count()

    def is_friend_with(self, user_id):
        """Vérifie si l'utilisateur est ami avec user_id"""
        friendship = db.session.query(friendships).filter(
            ((friendships.c.user_id == self.id) & (friendships.c.friend_id == user_id)) |
            ((friendships.c.user_id == user_id) & (friendships.c.friend_id == self.id))
        ).first()

        return friendship is not None and friendship.status == 'accepted'

    def is_blocked_by(self, user_id):
        """Vérifie si l'utilisateur est bloqué par user_id"""
        friendship = db.session.query(friendships).filter(
            (friendships.c.user_id == user_id) &
            (friendships.c.friend_id == self.id) &
            (friendships.c.status == 'blocked')
        ).first()

        return friendship is not None

    def __repr__(self):
        return f'<User {self.username}>'