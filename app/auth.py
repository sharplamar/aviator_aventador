 
from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, flash
from app import db, limiter
from app.models import User, LoginAttempt
from datetime import datetime, timedelta
from functools import wraps

auth_bp = Blueprint('auth', __name__)

def login_required(f):
    """Decorator to require login for routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({"error": "Authentication required"}), 401
        return f(*args, **kwargs)
    return decorated_function

def check_login_attempts(email, ip_address):
    """Check if too many failed login attempts"""
    since = datetime.utcnow() - timedelta(minutes=15)
    attempts = LoginAttempt.query.filter(
        LoginAttempt.email == email,
        LoginAttempt.ip_address == ip_address,
        LoginAttempt.success == False,
        LoginAttempt.created_at >= since
    ).count()
    
    return attempts < 5  # Max 5 attempts per 15 minutes

def log_login_attempt(email, ip_address, success):
    """Log a login attempt"""
    attempt = LoginAttempt(
        email=email,
        ip_address=ip_address,
        success=success
    )
    db.session.add(attempt)
    db.session.commit()

@auth_bp.route("/")
def index():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    user = User.query.get(session['user_id'])
    if not user:
        session.clear()
        return redirect(url_for('auth.login'))
    
    # Get recent game history
    recent_games = user.game_rounds.order_by('created_at desc').limit(10).all()
    
    return render_template(
        "index.html", 
        balance=round(user.balance, 2),
        email=user.email,
        recent_games=[game.to_dict() for game in recent_games]
    )

@auth_bp.route("/login", methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def login():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        email = data.get('email', '').strip().lower()
        ip_address = request.remote_addr
        
        if not email:
            return jsonify({"error": "Email required"}), 400
        
        # Check login attempts
        if not check_login_attempts(email, ip_address):
            log_login_attempt(email, ip_address, False)
            return jsonify({"error": "Too many login attempts. Try again in 15 minutes."}), 429
        
        # Find or create user
        user = User.query.filter_by(email=email).first()
        if not user:
            # Create new user
            user = User(email=email, balance=1000.0)  # Welcome bonus
            db.session.add(user)
            db.session.commit()
            flash(f'Welcome! You received 1000 KES welcome bonus.', 'success')
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Set session
        session['user_id'] = user.id
        session['email'] = user.email
        session.permanent = True
        
        # Log successful attempt
        log_login_attempt(email, ip_address, True)
        
        return jsonify({"success": True, "redirect": url_for('auth.index')})
    
    return render_template("login.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route("/profile")
@login_required
def profile():
    user = User.query.get(session['user_id'])
    
    # Get user statistics
    total_games = user.game_rounds.count()
    wins = user.game_rounds.filter_by(state='cashed').count()
    losses = user.game_rounds.filter_by(state='crashed').count()
    
    total_bet = db.session.query(db.func.sum(user.game_rounds.c.bet)).scalar() or 0
    total_won = db.session.query(db.func.sum(user.game_rounds.c.win)).scalar() or 0
    
    highest_mult = user.game_rounds.filter(
        user.game_rounds.c.cashout_mult.isnot(None)
    ).order_by(user.game_rounds.c.cashout_mult.desc()).first()
    
    stats = {
        'total_games': total_games,
        'wins': wins,
        'losses': losses,
        'win_rate': round((wins / total_games * 100) if total_games > 0 else 0, 1),
        'total_bet': round(total_bet, 2),
        'total_won': round(total_won, 2),
        'net_profit': round(total_won - total_bet, 2),
        'highest_multiplier': highest_mult.cashout_mult if highest_mult else 0
    }
    
    return render_template("profile.html", user=user, stats=stats)

@auth_bp.route("/api/user")
@login_required
def get_user():
    user = User.query.get(session['user_id'])
    return jsonify(user.to_dict())

@auth_bp.route("/api/user/balance")
@login_required
def get_balance():
    user = User.query.get(session['user_id'])
    return jsonify({"balance": round(user.balance, 2)})