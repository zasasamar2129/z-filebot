import logging
from typing import Optional

logger = logging.getLogger(__name__)

class PaymentProcessor:
    def __init__(self, db):
        self.db = db
    
    async def process_bmc_payment(self, user_id: int, transaction_id: str) -> bool:
        """Process Buy Me a Coffee payment"""
        try:
            # In a real implementation, you would verify the payment with BMC API
            # For now, we'll simulate successful payment
            
            # Add 30 days premium
            await self.db.add_premium(user_id, 30)
            logger.info(f"Processed BMC payment for user {user_id}, transaction {transaction_id}")
            return True
            
        except Exception as e:
            logger.error(f"BMC payment processing error for user {user_id}: {e}")
            return False
    
    async def process_manual_payment(self, user_id: int, admin_id: int, days: int = 30) -> bool:
        """Process manual payment (admin activated)"""
        try:
            await self.db.add_premium(user_id, days)
            logger.info(f"Manual premium activation for user {user_id} by admin {admin_id} for {days} days")
            return True
            
        except Exception as e:
            logger.error(f"Manual payment processing error for user {user_id}: {e}")
            return False
    
    async def check_payment_status(self, user_id: int) -> Optional[dict]:
        """Check user's payment status"""
        user_data = await self.db.get_user(user_id)
        if not user_data:
            return None
        
        return {
            'is_premium': user_data.get('is_premium', False),
            'premium_expiry': user_data.get('premium_expiry'),
            'days_remaining': self._calculate_days_remaining(user_data.get('premium_expiry'))
        }
    
    def _calculate_days_remaining(self, expiry_date) -> Optional[int]:
        """Calculate days remaining in premium subscription"""
        if not expiry_date:
            return None
        
        from datetime import datetime
        if isinstance(expiry_date, str):
            expiry_date = datetime.fromisoformat(expiry_date)
        
        now = datetime.now()
        if expiry_date < now:
            return 0
        
        return (expiry_date - now).days