"""Payment processing service."""


class PaymentService:
    """Service for handling payment processing logic."""

    @staticmethod
    def process_payment(amount: float, currency: str, payment_method: str) -> str:
        """
        Simulates payment processing logic.
        
        Args:
            amount: Payment amount
            currency: Payment currency
            payment_method: Payment method used
            
        Returns:
            "processed" or "not processed" based on processing criteria
        """
        # Simple processing logic: process if amount > 0
        if amount > 0:
            return "processed"
        return "not processed"
