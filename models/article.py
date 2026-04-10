from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from .associations import db

class Article(db.Model):
    """Modèle article de blog"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_public = db.Column(db.Boolean, default=True)
    allow_comments = db.Column(db.Boolean, default=True)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    def to_dict(self, include_author=True, include_stats=False):
        """Convertit l'article en dictionnaire"""
        data = {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'is_public': self.is_public,
            'allow_comments': self.allow_comments,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

        if include_author and self.author:
            data['author'] = {
                'id': self.author.id,
                'full_name': self.author.full_name,
                'username': self.author.username
            }

        if include_stats:
            data['stats'] = {
                'comments_count': len(self.comments),
                'reactions_count': len(self.reactions),
                'reactions_by_type': self.get_reactions_summary()
            }

        return data

    def get_reactions_summary(self):
        """Retourne un résumé des réactions par type"""
        summary = {}
        for reaction in self.reactions:
            reaction_type = reaction.type
            if reaction_type not in summary:
                summary[reaction_type] = {
                    'count': 0,
                    'emoji': reaction.emoji
                }
            summary[reaction_type]['count'] += 1
        return summary

    def __repr__(self):
        return f'<Article {self.title}>'