"""
WebSocket event handlers for SecureShare
"""
import json
from typing import Callable, Dict
from app.websockets.manager import room_manager
from app.core.encryption import EncryptionManager
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class WebSocketHandlers:
    """
    Handles WebSocket events
    """
    
    # Store emitter callback for each connection
    emitters: Dict[str, Callable] = {}
    
    @staticmethod
    def set_emitter(peer_id: str, emit_func: Callable):
        """Store the emit function for a peer"""
        WebSocketHandlers.emitters[peer_id] = emit_func
    
    @staticmethod
    def get_emitter(peer_id: str) -> Callable:
        """Get emit function for a peer"""
        return WebSocketHandlers.emitters.get(peer_id)
    
    @staticmethod
    def remove_emitter(peer_id: str):
        """Remove emitter for a peer"""
        WebSocketHandlers.emitters.pop(peer_id, None)
    
    @staticmethod
    async def handle_create_room(sid: str, data: dict):
        """
        Handle room creation
        
        Args:
            sid: Socket ID
            data: Event data containing username and optional room code
        """
        try:
            username = data.get("username", "Anonymous")
            
            # Create new room
            room = room_manager.create_room()
            
            # Generate keys for this peer
            public_key_pem, private_key_pem = EncryptionManager.generate_rsa_keypair()
            
            # Add peer to room
            peer_info = {
                "username": username,
                "public_key": public_key_pem.decode('utf-8'),
            }
            
            room_manager.add_peer_to_room(room.room_id, sid, peer_info)
            
            # Return room details to creator
            emit = WebSocketHandlers.get_emitter(sid)
            if emit:
                await emit("room_created", {
                    "room_id": room.room_id,
                    "room_code": room.room_code,
                    "peer_id": sid,
                    "private_key": private_key_pem.decode('utf-8'),
                    "public_key": public_key_pem.decode('utf-8'),
                    "peers": room.get_peer_list()
                })
        except Exception as e:
            logger.error(f"Error creating room: {e}")
            emit = WebSocketHandlers.get_emitter(sid)
            if emit:
                await emit("error", {"message": str(e)})
    
    @staticmethod
    async def handle_join_room(sid: str, data: dict):
        """
        Handle room joining by code
        
        Args:
            sid: Socket ID
            data: Event data containing room_code and username
        """
        try:
            room_code = data.get("room_code")
            username = data.get("username", "Anonymous")
            
            room = room_manager.get_room_by_code(room_code)
            if not room:
                emit = WebSocketHandlers.get_emitter(sid)
                if emit:
                    await emit("error", {"message": "Room not found"})
                return
            
            # Generate keys for this peer
            public_key_pem, private_key_pem = EncryptionManager.generate_rsa_keypair()
            
            # Add peer to room
            peer_info = {
                "username": username,
                "public_key": public_key_pem.decode('utf-8'),
            }
            
            room_manager.add_peer_to_room(room.room_id, sid, peer_info)
            
            # Notify the joining peer
            emit = WebSocketHandlers.get_emitter(sid)
            if emit:
                await emit("room_joined", {
                    "room_id": room.room_id,
                    "room_code": room.room_code,
                    "peer_id": sid,
                    "private_key": private_key_pem.decode('utf-8'),
                    "public_key": public_key_pem.decode('utf-8'),
                    "peers": room.get_peer_list()
                })
            
            # Notify other peers in room
            other_peers = room_manager.get_room_peers(room.room_id, exclude_peer_id=sid)
            for peer in other_peers:
                peer_emit = WebSocketHandlers.get_emitter(peer["peer_id"])
                if peer_emit:
                    await peer_emit("peer_joined", {
                        "peer_id": sid,
                        "username": username,
                        "public_key": public_key_pem.decode('utf-8'),
                        "peers_count": room.get_peer_count()
                    })
        
        except Exception as e:
            logger.error(f"Error joining room: {e}")
            emit = WebSocketHandlers.get_emitter(sid)
            if emit:
                await emit("error", {"message": str(e)})
    
    @staticmethod
    async def handle_webrtc_offer(sid: str, data: dict):
        """
        Handle WebRTC offer signaling
        """
        try:
            target_peer_id = data.get("target_peer_id")
            offer = data.get("offer")
            
            target_emit = WebSocketHandlers.get_emitter(target_peer_id)
            if target_emit:
                await target_emit("webrtc_offer", {
                    "from_peer_id": sid,
                    "offer": offer
                })
        except Exception as e:
            logger.error(f"Error sending WebRTC offer: {e}")
    
    @staticmethod
    async def handle_webrtc_answer(sid: str, data: dict):
        """
        Handle WebRTC answer signaling
        """
        try:
            target_peer_id = data.get("target_peer_id")
            answer = data.get("answer")
            
            target_emit = WebSocketHandlers.get_emitter(target_peer_id)
            if target_emit:
                await target_emit("webrtc_answer", {
                    "from_peer_id": sid,
                    "answer": answer
                })
        except Exception as e:
            logger.error(f"Error sending WebRTC answer: {e}")
    
    @staticmethod
    async def handle_ice_candidate(sid: str, data: dict):
        """
        Handle ICE candidate signaling
        """
        try:
            target_peer_id = data.get("target_peer_id")
            candidate = data.get("candidate")
            
            target_emit = WebSocketHandlers.get_emitter(target_peer_id)
            if target_emit:
                await target_emit("ice_candidate", {
                    "from_peer_id": sid,
                    "candidate": candidate
                })
        except Exception as e:
            logger.error(f"Error sending ICE candidate: {e}")

    @staticmethod
    async def handle_initiate_transfer(sid: str, data: dict):
        """
        Relay an initiated file transfer to the target peer.
        """
        try:
            target_peer_id = data.get("target_peer_id")
            file_size = data.get("file_size", 0)

            if not target_peer_id:
                logger.error("Missing target_peer_id for file transfer")
                return

            if file_size > settings.MAX_FILE_SIZE:
                logger.warning(
                    f"Rejecting file transfer from {sid}: file size {file_size} exceeds limit {settings.MAX_FILE_SIZE}"
                )
                emit = WebSocketHandlers.get_emitter(sid)
                if emit:
                    await emit("error", {
                        "message": "File exceeds maximum allowed size of 100MB."
                    })
                return

            room = room_manager.get_peer_room(sid)
            sender_name = "Anonymous"
            if room:
                sender_info = room.peers.get(sid)
                if sender_info:
                    sender_name = sender_info.get("username", "Anonymous")

            payload = {
                "transfer_id": data.get("transfer_id"),
                "sender_peer_id": sid,
                "sender_username": sender_name,
                "filename": data.get("filename"),
                "file_size": file_size,
                "encrypted_size": data.get("encrypted_size"),
                "content": data.get("content"),
                "aes_key": data.get("aes_key"),
                "mime_type": data.get("mime_type", "application/octet-stream")
            }

            target_emit = WebSocketHandlers.get_emitter(target_peer_id)
            if target_emit:
                await target_emit("incoming_transfer", payload)
        except Exception as e:
            logger.error(f"Error relaying initiated transfer: {e}")

    @staticmethod
    async def handle_leave_room(sid: str, data: dict):
        """
        Handle a client leaving the room voluntarily.
        """
        try:
            await WebSocketHandlers.handle_disconnect(sid)
        except Exception as e:
            logger.error(f"Error handling leave_room: {e}")

    @staticmethod
    async def handle_disconnect(sid: str):
        """
        Handle peer disconnection
        """
        try:
            room = room_manager.get_peer_room(sid)
            if room:
                room_manager.remove_peer_from_room(room.room_id, sid)
                
                # Notify remaining peers
                remaining_peers = room_manager.get_room_peers(room.room_id)
                for peer in remaining_peers:
                    peer_emit = WebSocketHandlers.get_emitter(peer["peer_id"])
                    if peer_emit:
                        await peer_emit("peer_left", {
                            "peer_id": sid,
                            "peers_count": room.get_peer_count()
                        })
            
            WebSocketHandlers.remove_emitter(sid)
        except Exception as e:
            logger.error(f"Error handling disconnect: {e}")
