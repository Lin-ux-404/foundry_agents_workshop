# Copyright (c) Microsoft. All rights reserved.

"""
Routers package for API endpoints
"""

from .agents import router as agents_router
from .chat import router as chat_router

__all__ = ["agents_router", "chat_router"]