"""
API routes for SecureShare
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from app.websockets.manager import room_manager
import qrcode
from io import BytesIO
import base64

router = APIRouter(prefix="/api", tags=["api"])


@router.post("/rooms")
async def create_room(data: dict):
    """Create a new secure room"""
    try:
        room = room_manager.create_room()
        return {
            "room_id": room.room_id,
            "room_code": room.room_code,
            "created_at": room.created_at.isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/rooms/{room_code}")
async def get_room(room_code: str):
    """Get room by code"""
    try:
        room = room_manager.get_room_by_code(room_code)
        if not room:
            raise HTTPException(status_code=404, detail="Room not found")
        
        return {
            "room_id": room.room_id,
            "room_code": room.room_code,
            "peer_count": room.get_peer_count(),
            "peers": room.get_peer_list(),
            "created_at": room.created_at.isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/rooms/{room_id}/qr-code")
async def generate_qr_code(room_id: str):
    """Generate QR code for room"""
    try:
        room = room_manager.get_room(room_id)
        if not room:
            raise HTTPException(status_code=404, detail="Room not found")
        
        # Create QR code with room code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(room.room_code)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        return {
            "room_id": room_id,
            "room_code": room.room_code,
            "qr_code": f"data:image/png;base64,{img_str}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_stats():
    """Get server statistics"""
    try:
        return {
            "active_rooms": room_manager.get_room_count(),
            "connected_peers": room_manager.get_peer_count(),
            "timestamp": __import__('datetime').datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0"
    }
