from email import message

from fastapi import APIRouter

from app.apis import auth, cart, category, order, payment, product, user , chat_routes , message , websocket

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(user.router)
api_router.include_router(category.router)
api_router.include_router(product.router)
api_router.include_router(cart.router)
api_router.include_router(order.router)
api_router.include_router(payment.router)
api_router.include_router(chat_routes.router)
api_router.include_router(chat_routes.router)
api_router.include_router(message.router)
api_router.include_router(websocket.router)