from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from .associations import db, group_members

class ChatGroup(db.Model):
    """Discussion de groupe entre amis"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    members = db.relationship(
        'User',
        secondary=group_members,
        backref=db.backref('chat_groups', lazy='dynamic'),
        lazy='dynamic'
    )

    def to_dict(self, include_members=False):
        data = {'id': self.id, 'name': self.name, 'created_by': self.created_by}
        if include_members:
            data['members'] = [user.to_dict() for user in self.members]
        return data

    def __repr__(self):
        return f'<ChatGroup {self.name}>'