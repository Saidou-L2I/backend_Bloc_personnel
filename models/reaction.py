from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from .associations import db

class Reaction(db.Model):
    """Modèle pour les réactions (likes/émojis) aux articles"""
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(20), nullable=False)  # like, love, haha, wow, sad, angry, ou texte personnalisé
    custom_text = db.Column(db.String(100), nullable=True)  # Pour les réactions texte personnalisées
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    article_id = db.Column(db.Integer, db.ForeignKey('article.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relations
    author = db.relationship('User', backref='reactions')
    article = db.relationship('Article', backref='reactions')

    # Types de réactions prédéfinis avec émojis
    PREDEFINED_REACTIONS = {
        'like': '👍',
        'love': '❤️',
        'haha': '😂',
        'wow': '😮',
        'sad': '😢',
        'angry': '😠'
    }

    @property
    def emoji(self):
        """Retourne l'émoji correspondant au type de réaction"""
        if self.type in self.PREDEFINED_REACTIONS:
            return self.PREDEFINED_REACTIONS[self.type]
        else:
            # Pour les réactions texte personnalisées, retourner un émoji générique
            return '💬'

    @property
    def display_text(self):
        """Retourne le texte à afficher pour la réaction"""
        if self.custom_text:
            return self.custom_text
        elif self.type in self.PREDEFINED_REACTIONS:
            return self.type.capitalize()
        else:
            return self.type

    def to_dict(self, include_author=True):
        """Convertit la réaction en dictionnaire"""
        data = {
            'id': self.id,
            'type': self.type,
            'custom_text': self.custom_text,
            'emoji': self.emoji,
            'display_text': self.display_text,
            'article_id': self.article_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

        if include_author and self.author:
            data['author'] = {
                'id': self.author.id,
                'full_name': self.author.full_name,
                'username': self.author.username
            }

        return data

    def __repr__(self):
        return f'<Reaction {self.display_text} by {self.author_id} on article {self.article_id}>'