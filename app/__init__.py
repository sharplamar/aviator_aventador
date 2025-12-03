from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import redis
import os

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

def create_app(config_name=None):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    from app.config import config
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app, origins=app.config['CORS_ORIGINS'])
    limiter.init_app(app)
    
    # Initialize Redis for session management
    app.redis = redis.from_url(app.config['REDIS_URL'])
    
    # -----------------------------------------------------------------
    # Register blueprints
    # -----------------------------------------------------------------
    from app.auth import auth_bp
    from app.game import game_bp
    from app.payment_routes import payment_bp   # ✅ import from payment_routes
    
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(game_bp, url_prefix="/api/game")
    app.register_blueprint(payment_bp, url_prefix="/api/payment")
    
    # -----------------------------------------------------------------
    # Error handlers
    # -----------------------------------------------------------------
    @app.errorhandler(404)
    def not_found(error):
        return {"error": "Not found"}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return {"error": "Internal server error"}, 500
    
    @app.errorhandler(429)
    def ratelimit_handler(e):
        return {"error": "Rate limit exceeded"}, 429
    
    # -----------------------------------------------------------------
    # Health check endpoint
    # -----------------------------------------------------------------
    @app.route('/health')
    def health():
        try:
            # Check database
            db.session.execute('SELECT 1')
            # Check Redis
            app.redis.ping()
            return {"status": "healthy"}, 200
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}, 500
    
    # Import models so they register properly
    from app import models
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app
