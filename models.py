from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80),  unique=True,  nullable=False)
    email    = db.Column(db.String(120), unique=True,  nullable=False)
    password = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

class Product(db.Model):
    id          = db.Column(db.Integer,  primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    price       = db.Column(db.Float,      nullable=False)
    description = db.Column(db.Text)
    image_url   = db.Column(db.String(300))
    stock       = db.Column(db.Integer,  default=10)

class Order(db.Model):
    id         = db.Column(db.Integer,  primary_key=True)
    user_id    = db.Column(db.Integer,  db.ForeignKey('user.id'))
    product_id = db.Column(db.Integer,  db.ForeignKey('product.id'))
    quantity   = db.Column(db.Integer,  default=1)
    status     = db.Column(db.String(20), default='pending')
    date       = db.Column(db.DateTime, default=datetime.utcnow)
    product    = db.relationship('Product')
    user       = db.relationship('User')