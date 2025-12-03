"""
Flask routes for payment processing
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
import logging
from app.payment_service import PaymentProcessor

payment_bp = Blueprint("payment", __name__)
logger = logging.getLogger(__name__)


@payment_bp.route("/deposit", methods=["POST"])
@jwt_required()
def deposit():
    """Create a deposit request"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()

        amount = data.get("amount")
        payment_method = data.get("payment_method", "wallet")

        if not amount or amount <= 0:
            return jsonify({"error": "Invalid amount"}), 400

        transaction = PaymentProcessor.create_deposit(user_id, amount, payment_method)

        if transaction:
            return jsonify({
                "status": "success",
                "transaction_id": transaction.reference,
                "amount": transaction.amount,
                "message": "Deposit request created"
            }), 201
        else:
            return jsonify({"error": "Failed to create deposit"}), 500

    except Exception as e:
        logger.error(f"Deposit endpoint error: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500


@payment_bp.route("/withdraw", methods=["POST"])
@jwt_required()
def withdraw():
    """Create a withdrawal request"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()

        amount = data.get("amount")
        withdrawal_address = data.get("withdrawal_address")

        if not amount or amount <= 0:
            return jsonify({"error": "Invalid amount"}), 400

        if not withdrawal_address:
            return jsonify({"error": "Withdrawal address required"}), 400

        transaction = PaymentProcessor.create_withdrawal(user_id, amount, withdrawal_address)

        if transaction:
            return jsonify({
                "status": "success",
                "transaction_id": transaction.reference,
                "amount": transaction.amount,
                "message": "Withdrawal request created"
            }), 201
        else:
            return jsonify({"error": "Insufficient balance or invalid request"}), 400

    except Exception as e:
        logger.error(f"Withdraw endpoint error: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500


@payment_bp.route("/transactions", methods=["GET"])
@jwt_required()
def get_transactions():
    """Get user's transaction history"""
    try:
        user_id = get_jwt_identity()
        limit = request.args.get("limit", 50, type=int)

        transactions = PaymentProcessor.get_user_transactions(user_id, limit)

        return jsonify({
            "status": "success",
            "transactions": [{
                "transaction_id": t.reference,
                "type": t.transaction_type,
                "amount": t.amount,
                "status": t.status,
                "created_at": t.created_at.isoformat()
            } for t in transactions]
        }), 200

    except Exception as e:
        logger.error(f"Get transactions error: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500


@payment_bp.route("/stats", methods=["GET"])
@jwt_required()
def get_stats():
    """Get user's transaction statistics"""
    try:
        user_id = get_jwt_identity()
        stats = PaymentProcessor.get_transaction_stats(user_id)

        return jsonify({
            "status": "success",
            "stats": stats
        }), 200

    except Exception as e:
        logger.error(f"Get stats error: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500


__all__ = ["payment_bp"]
