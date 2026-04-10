from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from .associations import db

class Comment(db.Model):
    """Modèle pour les commentaires d'articles"""
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    article_id = db.Column(db.Integer, db.ForeignKey('article.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relations
    author = db.relationship('User', backref='comments')
    article = db.relationship('Article', backref='comments')

    def to_dict(self, include_author=True):
        """Convertit le commentaire en dictionnaire"""
        data = {
            'id': self.id,
            'content': self.content,
            'article_id': self.article_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

        if include_author and self.author:
            data['author'] = {
                'id': self.author.id,
                'full_name': self.author.full_name,
                'username': self.author.username
            }

        return data

    def __repr__(self):
        return f'<Comment by {self.author_id} on article {self.article_id}>'