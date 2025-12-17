import razorpay
from typing import Optional, Dict
from ..config import settings


class PaymentService:
    """Razorpay payment integration"""

    def __init__(self):
        if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
            print("Warning: Razorpay credentials not set. Payment features will be disabled.")
            self.client = None
        else:
            self.client = razorpay.Client(
                auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
            )

    def create_payment_link(
        self,
        order_id: str,
        amount: float,
        customer_name: Optional[str] = None,
        customer_phone: Optional[str] = None,
        customer_email: Optional[str] = None
    ) -> Optional[Dict]:
        """
        Create a Razorpay payment link

        Args:
            order_id: Your internal order ID
            amount: Amount in INR (will be converted to paise)
            customer_name: Customer's name
            customer_phone: Customer's phone number
            customer_email: Customer's email

        Returns:
            Dict with payment link details or None if error
        """
        if not self.client:
            return {
                "short_url": "http://dummy-payment-link.com",
                "id": "dummy_link_id",
                "error": "Payment gateway not configured"
            }

        try:
            # Amount should be in paise (smallest currency unit)
            amount_in_paise = int(amount * 100)

            payment_link_data = {
                "amount": amount_in_paise,
                "currency": "INR",
                "accept_partial": False,
                "description": f"Payment for Order {order_id}",
                "customer": {
                    "name": customer_name or "Customer",
                    "contact": customer_phone or "",
                    "email": customer_email or ""
                },
                "notify": {
                    "sms": True if customer_phone else False,
                    "email": True if customer_email else False
                },
                "reminder_enable": True,
                "notes": {
                    "order_id": order_id
                },
                "callback_url": f"https://yoursite.com/payment/callback",
                "callback_method": "get"
            }

            payment_link = self.client.payment_link.create(payment_link_data)

            return {
                "payment_link_id": payment_link["id"],
                "short_url": payment_link["short_url"],
                "amount": amount,
                "status": "created"
            }

        except Exception as e:
            print(f"Error creating payment link: {e}")
            return None

    def verify_payment(self, payment_id: str) -> Optional[Dict]:
        """
        Verify a payment status

        Args:
            payment_id: Razorpay payment ID

        Returns:
            Payment details or None
        """
        if not self.client:
            return {"status": "captured", "dummy": True}

        try:
            payment = self.client.payment.fetch(payment_id)
            return {
                "payment_id": payment["id"],
                "status": payment["status"],
                "amount": payment["amount"] / 100,  # Convert paise to INR
                "method": payment.get("method"),
                "captured": payment.get("captured", False)
            }
        except Exception as e:
            print(f"Error verifying payment: {e}")
            return None


# Global payment service instance
payment_service = PaymentService()
