"""
Utility functions for crash game application
"""

import hashlib
import hmac
import secrets
import re
import os
import logging
from datetime import datetime, timedelta
from functools import wraps
from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from app.models import User

# --------------------------------------------------------------------
# Logging Setup
# --------------------------------------------------------------------
LOG_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    filename=os.path.join(LOG_DIR, "crash_game.log"),
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


# --------------------------------------------------------------------
# Hashing utilities
# --------------------------------------------------------------------
def generate_hash(data, secret_key):
    """Generate HMAC hash for data verification"""
    result = hmac.new(
        secret_key.encode(),
        data.encode(),
        hashlib.sha256
    ).hexdigest()
    logger.debug(f"Generated hash for data: {data}")
    return result


def verify_hash(data, hash_value, secret_key):
    """Verify HMAC hash"""
    expected_hash = generate_hash(data, secret_key)
    valid = hmac.compare_digest(expected_hash, hash_value)
    logger.debug(f"Verify hash result: {valid}")
    return valid


# --------------------------------------------------------------------
# Game fairness & seeds
# --------------------------------------------------------------------
def generate_game_seed():
    """Generate a cryptographically secure seed for game"""
    seed = secrets.token_hex(32)
    logger.info("Generated new game seed")
    return seed


def calculate_crash_point(server_seed=None, client_seed=None, nonce=None):
    """
    Calculate crash point using provably fair algorithm.
    If seeds are None, fallback to random secure seed.
    """
    if not server_seed:
        server_seed = secrets.token_hex(16)
    if not client_seed:
        client_seed = secrets.token_hex(16)
    if nonce is None:
        nonce = secrets.randbelow(1_000_000)

    combined = f"{server_seed}:{client_seed}:{nonce}"
    hash_value = hashlib.sha256(combined.encode()).hexdigest()
    hex_value = int(hash_value[:8], 16)

    crash_point = max(1.0, (2 ** 32 / (hex_value + 1)) * 0.99)
    crash_point = min(crash_point, 1000.0)

    logger.info(f"Crash point calculated: {crash_point:.2f}x")
    return crash_point


# --------------------------------------------------------------------
# Validation utilities
# --------------------------------------------------------------------
def validate_bet_amount(amount, min_bet=1, max_bet=10000):
    """Validate bet amount"""
    if not isinstance(amount, (int, float)):
        return False, "Bet amount must be a number"
    if amount < min_bet:
        return False, f"Minimum bet is {min_bet}"
    if amount > max_bet:
        return False, f"Maximum bet is {max_bet}"
    return True, None


def validate_cashout_multiplier(multiplier):
    """Validate auto-cashout multiplier"""
    if not isinstance(multiplier, (int, float)):
        return False, "Multiplier must be a number"
    if multiplier < 1.01:
        return False, "Minimum multiplier is 1.01x"
    if multiplier > 1000:
        return False, "Maximum multiplier is 1000x"
    return True, None


def format_currency(amount, decimals=2):
    """Format currency amount"""
    return f"{amount:,.{decimals}f}"


def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_username(username):
    """Validate username format"""
    if len(username) < 3:
        return False, "Username must be at least 3 characters"
    if len(username) > 20:
        return False, "Username must be less than 20 characters"
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "Username can only contain letters, numbers, and underscores"
    return True, None


# --------------------------------------------------------------------
# Rate limiting & security
# --------------------------------------------------------------------
def rate_limit(max_requests=10, time_window=60):
    """Decorator for rate limiting endpoints"""
    def decorator(f):
        request_history = {}

        @wraps(f)
        def wrapped(*args, **kwargs):
            try:
                verify_jwt_in_request(optional=True)
                client_id = get_jwt_identity() or request.remote_addr
            except Exception:
                client_id = request.remote_addr

            now = datetime.utcnow()
            if client_id in request_history:
                request_history[client_id] = [
                    ts for ts in request_history[client_id]
                    if now - ts < timedelta(seconds=time_window)
                ]
            else:
                request_history[client_id] = []

            if len(request_history[client_id]) >= max_requests:
                logger.warning(f"Rate limit exceeded for {client_id}")
                return jsonify({
                    'error': 'Rate limit exceeded. Please try again later.'
                }), 429

            request_history[client_id].append(now)
            return f(*args, **kwargs)

        return wrapped
    return decorator


def admin_required(f):
    """Decorator to require admin privileges"""
    @wraps(f)
    def wrapped(*args, **kwargs):
        verify_jwt_in_request()
        user_id = get_jwt_identity()
        user = User.query.get(user_id)

        if not user or not user.is_admin:
            logger.warning(f"Unauthorized admin access attempt by user {user_id}")
            return jsonify({'error': 'Admin privileges required'}), 403

        return f(*args, **kwargs)

    return wrapped


# --------------------------------------------------------------------
# Miscellaneous helpers
# --------------------------------------------------------------------
def sanitize_input(text, max_length=200):
    """Sanitize user input to prevent XSS"""
    if not isinstance(text, str):
        return ""
    text = text[:max_length]
    text = re.sub(r'[<>\"\'&]', '', text)
    return text.strip()


def calculate_profit(bet_amount, cashout_multiplier):
    """Calculate profit from a bet"""
    return (bet_amount * cashout_multiplier) - bet_amount


def get_leaderboard_timeframe(timeframe='daily'):
    """Get datetime for leaderboard queries"""
    now = datetime.utcnow()
    if timeframe == 'daily':
        return now - timedelta(days=1)
    elif timeframe == 'weekly':
        return now - timedelta(weeks=1)
    elif timeframe == 'monthly':
        return now - timedelta(days=30)
    return now - timedelta(days=1)
