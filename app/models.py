from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

# -------------------------------------------------
# User model
# -------------------------------------------------
class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default="user")   # e.g. admin, user
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    games = db.relationship("Game", backref="user", lazy=True)
    bets = db.relationship("Bet", backref="user", lazy=True)
    payments = db.relationship("Transaction", backref="user", lazy=True)
    login_attempts = db.relationship("LoginAttempt", backref="user", lazy=True)

    # Password helpers
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"

# -------------------------------------------------
# Login attempt tracking
# -------------------------------------------------
class LoginAttempt(db.Model):
    __tablename__ = "login_attempts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    ip_address = db.Column(db.String(45))  # IPv4 or IPv6
    successful = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<LoginAttempt user_id={self.user_id} success={self.successful}>"

# -------------------------------------------------
# Game model
# -------------------------------------------------
class Game(db.Model):
    __tablename__ = "games"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    crash_point = db.Column(db.Float, nullable=False)  # the crash multiplier
    started_at = db.Column(db.DateTime, default=datetime.utcnow)

    bets = db.relationship("Bet", backref="game", lazy=True)

    def __repr__(self):
        return f"<Game id={self.id} crash_point={self.crash_point}>"

# -------------------------------------------------
# Bet model
# -------------------------------------------------
class Bet(db.Model):
    __tablename__ = "bets"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    game_id = db.Column(db.Integer, db.ForeignKey("games.id"), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    cashout_multiplier = db.Column(db.Float, nullable=True)  # when user cashed out
    profit = db.Column(db.Float, default=0.0)
    placed_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Bet user_id={self.user_id} game_id={self.game_id} amount={self.amount}>"

# -------------------------------------------------
# Transaction model (for payments)
# -------------------------------------------------
class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(10), default="USD")
    status = db.Column(db.String(20), default="pending")  # pending, success, failed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Transaction user_id={self.user_id} amount={self.amount} {self.currency} status={self.status}>"
