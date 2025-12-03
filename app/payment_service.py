"""
Payment processing module for crash game
Handles deposits, withdrawals, and transaction management
"""

from flask import current_app
from app.models import User, Transaction, db
from datetime import datetime
import secrets


class PaymentProcessor:
    """Handle payment operations"""
    
    @staticmethod
    def create_deposit(user_id, amount, payment_method='wallet'):
        """
        Create a deposit transaction
        
        Args:
            user_id: ID of the user making deposit
            amount: Amount to deposit
            payment_method: Payment method used
            
        Returns:
            Transaction object if successful, None otherwise
        """
        try:
            user = User.query.get(user_id)
            if not user:
                return None
            
            # Create transaction record
            transaction = Transaction(
                user_id=user_id,
                type='deposit',
                amount=amount,
                status='pending',
                payment_method=payment_method,
                transaction_id=secrets.token_hex(16)
            )
            
            db.session.add(transaction)
            db.session.commit()
            
            return transaction
            
        except Exception as e:
            current_app.logger.error(f"Deposit error: {str(e)}")
            db.session.rollback()
            return None
    
    @staticmethod
    def confirm_deposit(transaction_id):
        """
        Confirm a pending deposit and credit user account
        
        Args:
            transaction_id: ID of the transaction to confirm
            
        Returns:
            Boolean indicating success
        """
        try:
            transaction = Transaction.query.filter_by(
                transaction_id=transaction_id,
                type='deposit',
                status='pending'
            ).first()
            
            if not transaction:
                return False
            
            user = User.query.get(transaction.user_id)
            if not user:
                return False
            
            # Credit user account
            user.balance += transaction.amount
            transaction.status = 'completed'
            transaction.completed_at = datetime.utcnow()
            
            db.session.commit()
            return True
            
        except Exception as e:
            current_app.logger.error(f"Confirm deposit error: {str(e)}")
            db.session.rollback()
            return False
    
    @staticmethod
    def create_withdrawal(user_id, amount, withdrawal_address):
        """
        Create a withdrawal request
        
        Args:
            user_id: ID of the user requesting withdrawal
            amount: Amount to withdraw
            withdrawal_address: Address/account to send funds
            
        Returns:
            Transaction object if successful, None otherwise
        """
        try:
            user = User.query.get(user_id)
            if not user or user.balance < amount:
                return None
            
            # Deduct from balance immediately
            user.balance -= amount
            
            # Create transaction record
            transaction = Transaction(
                user_id=user_id,
                type='withdrawal',
                amount=amount,
                status='pending',
                withdrawal_address=withdrawal_address,
                transaction_id=secrets.token_hex(16)
            )
            
            db.session.add(transaction)
            db.session.commit()
            
            return transaction
            
        except Exception as e:
            current_app.logger.error(f"Withdrawal error: {str(e)}")
            db.session.rollback()
            return None
    
    @staticmethod
    def process_withdrawal(transaction_id):
        """
        Process a pending withdrawal
        
        Args:
            transaction_id: ID of the transaction to process
            
        Returns:
            Boolean indicating success
        """
        try:
            transaction = Transaction.query.filter_by(
                transaction_id=transaction_id,
                type='withdrawal',
                status='pending'
            ).first()
            
            if not transaction:
                return False
            
            # In production, this would interact with payment gateway
            # For now, just mark as completed
            transaction.status = 'completed'
            transaction.completed_at = datetime.utcnow()
            
            db.session.commit()
            return True
            
        except Exception as e:
            current_app.logger.error(f"Process withdrawal error: {str(e)}")
            db.session.rollback()
            return False
    
    @staticmethod
    def get_user_transactions(user_id, limit=50):
        """
        Get transaction history for a user
        
        Args:
            user_id: ID of the user
            limit: Maximum number of transactions to return
            
        Returns:
            List of Transaction objects
        """
        return Transaction.query.filter_by(user_id=user_id)\
            .order_by(Transaction.created_at.desc())\
            .limit(limit)\
            .all()
    
    @staticmethod
    def get_transaction_stats(user_id):
        """
        Get transaction statistics for a user
        
        Args:
            user_id: ID of the user
            
        Returns:
            Dictionary with transaction statistics
        """
        transactions = Transaction.query.filter_by(user_id=user_id).all()
        
        total_deposits = sum(t.amount for t in transactions 
                           if t.type == 'deposit' and t.status == 'completed')
        total_withdrawals = sum(t.amount for t in transactions 
                              if t.type == 'withdrawal' and t.status == 'completed')
        
        return {
            'total_deposits': total_deposits,
            'total_withdrawals': total_withdrawals,
            'net': total_deposits - total_withdrawals,
            'transaction_count': len(transactions)
        } 
