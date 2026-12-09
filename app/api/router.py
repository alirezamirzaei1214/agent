"""Aggregates all routers."""
from fastapi import APIRouter

from app.api import (auth, bookings, channels, clinic, conversations, customers,
                     knowledge, payments, reports, webhooks)
from app.growth.router import router as growth_router

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(clinic.router)
api_router.include_router(customers.router)
api_router.include_router(bookings.router)
api_router.include_router(payments.router)
api_router.include_router(conversations.router)
api_router.include_router(knowledge.router)
api_router.include_router(reports.router)
api_router.include_router(channels.router)
api_router.include_router(webhooks.router)
api_router.include_router(growth_router)
