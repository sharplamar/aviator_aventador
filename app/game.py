from flask import Blueprint, request, jsonify
from app.utils import generate_game_seed, calculate_crash_point
import logging

# ---------------------------------------------------------------------
# Blueprint Setup
# ---------------------------------------------------------------------
game_bp = Blueprint("game", __name__)

# Setup logging
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------
@game_bp.route("/start", methods=["POST"])
def start_game():
    """
    Start a new crash game round.
    Generates a seed and crash point.
    """
    seed = generate_game_seed()
    crash_point = calculate_crash_point(seed)  # ✅ aligned with utils alias

    logger.info(f"New game started - Seed: {seed}, Crash Point: {crash_point}")

    return jsonify({
        "status": "success",
        "seed": seed,
        "crash_point": crash_point
    }), 200


@game_bp.route("/status", methods=["GET"])
def game_status():
    """
    Simple status endpoint for testing.
    """
    return jsonify({
        "status": "running",
        "message": "Game service is active"
    }), 200


# ---------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------
# Ensure test runner can import `game_bp` directly
__all__ = ["game_bp"]
