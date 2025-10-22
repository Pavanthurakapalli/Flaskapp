# auth/models.py

from db import db
from datetime import datetime, timezone


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(80), nullable=False, default='user')

    todos = db.relationship('Todo', backref = 'user', lazy = True, cascade="all, delete-orphan")

    otp_hash = db.Column(db.String(200), nullable=True)
    otp_expiration = db.Column(db.DateTime, nullable = True)

    


    def __repr__(self):
        return f"<User(username='{self.username}', email='{self.email}')>"
    
class TokenBlocklist(db.Model):

    __tablename__='token_blocklist'
    id = db.Column(db.Integer, primary_key=True)
    jti = db.Column(db.String(36), nullable=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<TokenBlocklist(jti='{self.jti}')>"
    
class Todo(db.Model):
    __tablename__ = 'todos'
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(1000), nullable = False)
    completed = db.Column(db.Boolean, default = False, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

