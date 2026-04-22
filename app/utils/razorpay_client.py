from razorpay import Client

from app.core.config import settings

razorpay_client = Client(auth=(settings.razorpay_key_id, settings.razorpay_key_secret))
