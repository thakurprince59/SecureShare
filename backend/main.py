"""
Main FastAPI application for SecureShare
"""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import socketio
from app.core.config import settings
from app.api import routes
from app.websockets.manager import room_manager
from app.websockets.handlers import WebSocketHandlers

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Create Socket.IO server
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins=settings.CORS_ORIGINS,
    ping_timeout=60,
    ping_interval=25,
    max_http_buffer_size=settings.MAX_FILE_SIZE * 3,
)


# Lifecycle events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Handle application startup and shutdown
    """
    # Startup
    logger.info("Starting SecureShare server")
    await room_manager.start_cleanup()
    yield
    # Shutdown
    logger.info("Shutting down SecureShare server")
    await room_manager.stop_cleanup()


# Create FastAPI app
app = FastAPI(
    title="SecureShare API",
    description="End-to-End Encrypted P2P File Sharing API",
    version="1.0.0",
    lifespan=lifespan
)


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include API routes
app.include_router(routes.router)


# Socket.IO events
@sio.event
async def connect(sid, environ):
    """Handle new connection"""
    logger.info(f"Client {sid} connected")
    
    # Store the emit function for this peer
    async def emit_wrapper(event, data):
        await sio.emit(event, data, to=sid)
    
    WebSocketHandlers.set_emitter(sid, emit_wrapper)


@sio.event
async def disconnect(sid):
    """Handle disconnection"""
    logger.info(f"Client {sid} disconnected")
    await WebSocketHandlers.handle_disconnect(sid)


@sio.event
async def create_room(sid, data):
    """Handle room creation"""
    logger.info(f"Client {sid} creating room")
    await WebSocketHandlers.handle_create_room(sid, data)


@sio.event
async def join_room(sid, data):
    """Handle room joining"""
    logger.info(f"Client {sid} joining room")
    await WebSocketHandlers.handle_join_room(sid, data)


@sio.event
async def webrtc_offer(sid, data):
    """Handle WebRTC offer"""
    await WebSocketHandlers.handle_webrtc_offer(sid, data)


@sio.event
async def webrtc_answer(sid, data):
    """Handle WebRTC answer"""
    await WebSocketHandlers.handle_webrtc_answer(sid, data)


@sio.event
async def ice_candidate(sid, data):
    """Handle ICE candidate"""
    await WebSocketHandlers.handle_ice_candidate(sid, data)

@sio.event
async def initiate_transfer(sid, data):
    """Handle file transfer initiation"""
    await WebSocketHandlers.handle_initiate_transfer(sid, data)

@sio.event
async def leave_room(sid, data):
    """Handle leave room action"""
    await WebSocketHandlers.handle_leave_room(sid, data)


# Create ASGI app
asgi_app = socketio.ASGIApp(sio, app)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:asgi_app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
