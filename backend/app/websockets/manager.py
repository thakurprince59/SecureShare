"""
WebSocket connection manager for SecureShare
Handles room management and peer connections
"""
from typing import Dict, List, Callable
from datetime import datetime, timedelta
import asyncio
from app.models.room import Room, Peer
from app.core.config import settings


class RoomManager:
    """
    Manages rooms and peer connections
    """
    
    def __init__(self):
        self.rooms: Dict[str, Room] = {}  # room_id -> Room
        self.room_by_code: Dict[str, str] = {}  # room_code -> room_id
        self.peer_rooms: Dict[str, str] = {}  # peer_id -> room_id
        self.cleanup_task: asyncio.Task = None
    
    async def start_cleanup(self):
        """Start background cleanup task"""
        if self.cleanup_task is None:
            self.cleanup_task = asyncio.create_task(self._cleanup_inactive_rooms())
    
    async def stop_cleanup(self):
        """Stop background cleanup task"""
        if self.cleanup_task:
            self.cleanup_task.cancel()
            try:
                await self.cleanup_task
            except asyncio.CancelledError:
                pass
    
    async def _cleanup_inactive_rooms(self):
        """Periodically clean up inactive rooms"""
        while True:
            try:
                await asyncio.sleep(settings.ROOM_CLEANUP_INTERVAL)
                current_time = datetime.utcnow()
                
                rooms_to_delete = []
                for room_id, room in self.rooms.items():
                    age = current_time - room.created_at
                    if age > timedelta(seconds=settings.ROOM_TIMEOUT_SECONDS):
                        if room.is_empty():
                            rooms_to_delete.append(room_id)
                
                for room_id in rooms_to_delete:
                    await self.delete_room(room_id)
                    
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Error in room cleanup: {e}")
    
    def create_room(self) -> Room:
        """Create a new room"""
        room = Room()
        self.rooms[room.room_id] = room
        self.room_by_code[room.room_code] = room.room_id
        return room
    
    def get_room(self, room_id: str) -> Room:
        """Get room by ID"""
        return self.rooms.get(room_id)
    
    def get_room_by_code(self, room_code: str) -> Room:
        """Get room by code"""
        room_id = self.room_by_code.get(room_code)
        if room_id:
            return self.rooms.get(room_id)
        return None
    
    async def delete_room(self, room_id: str) -> bool:
        """Delete a room"""
        room = self.rooms.pop(room_id, None)
        if room:
            # Remove from code mapping
            self.room_by_code.pop(room.room_code, None)
            
            # Remove peer mappings
            for peer_id in list(room.peers.keys()):
                self.peer_rooms.pop(peer_id, None)
            
            return True
        return False
    
    def add_peer_to_room(self, room_id: str, peer_id: str, peer_info: dict) -> bool:
        """Add peer to room"""
        room = self.rooms.get(room_id)
        if room:
            room.add_peer(peer_id, peer_info)
            self.peer_rooms[peer_id] = room_id
            return True
        return False
    
    def remove_peer_from_room(self, room_id: str, peer_id: str) -> bool:
        """Remove peer from room"""
        room = self.rooms.get(room_id)
        if room:
            room.remove_peer(peer_id)
            self.peer_rooms.pop(peer_id, None)
            
            # Delete room if empty
            if room.is_empty():
                asyncio.create_task(self.delete_room(room_id))
            
            return True
        return False
    
    def get_peer_room(self, peer_id: str) -> Room:
        """Get room for a peer"""
        room_id = self.peer_rooms.get(peer_id)
        if room_id:
            return self.rooms.get(room_id)
        return None
    
    def get_room_peers(self, room_id: str, exclude_peer_id: str = None) -> list:
        """Get peers in room, optionally excluding one"""
        room = self.rooms.get(room_id)
        if room:
            peers = room.get_peer_list()
            if exclude_peer_id:
                peers = [p for p in peers if p["peer_id"] != exclude_peer_id]
            return peers
        return []
    
    def get_all_rooms(self) -> Dict[str, Room]:
        """Get all active rooms"""
        return self.rooms.copy()
    
    def get_room_count(self) -> int:
        """Get total number of active rooms"""
        return len(self.rooms)
    
    def get_peer_count(self) -> int:
        """Get total number of connected peers"""
        return len(self.peer_rooms)


# Global room manager instance
room_manager = RoomManager()
