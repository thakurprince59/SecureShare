"""
Room models for SecureShare
"""
from dataclasses import dataclass, field
from datetime import datetime
import uuid
import secrets
from typing import Dict, Set


@dataclass
class Room:
    """
    Represents a secure room for file sharing
    """
    room_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    room_code: str = field(default_factory=lambda: secrets.token_urlsafe(8))
    created_at: datetime = field(default_factory=datetime.utcnow)
    peers: Dict[str, dict] = field(default_factory=dict)  # peer_id -> peer_info
    active: bool = True
    
    def add_peer(self, peer_id: str, peer_info: dict) -> None:
        """Add a peer to the room"""
        self.peers[peer_id] = {
            "peer_id": peer_id,
            "username": peer_info.get("username", "Anonymous"),
            "public_key": peer_info.get("public_key"),
            "connected_at": datetime.utcnow().isoformat(),
            **peer_info
        }
    
    def remove_peer(self, peer_id: str) -> None:
        """Remove a peer from the room"""
        if peer_id in self.peers:
            del self.peers[peer_id]
    
    def get_peer_count(self) -> int:
        """Get number of connected peers"""
        return len(self.peers)
    
    def get_peer_list(self) -> list:
        """Get list of all peers in room"""
        return list(self.peers.values())
    
    def is_empty(self) -> bool:
        """Check if room has no peers"""
        return len(self.peers) == 0


@dataclass
class Transfer:
    """
    Represents a file transfer session
    """
    transfer_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    room_id: str = ""
    sender_id: str = ""
    receiver_id: str = ""
    filename: str = ""
    file_size: int = 0
    encrypted_size: int = 0
    transferred_size: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    status: str = "pending"  # pending, in_progress, completed, failed, cancelled
    file_hash: str = ""
    encrypted_hash: str = ""
    mime_type: str = ""
    
    def get_progress(self) -> float:
        """Get transfer progress as percentage"""
        if self.encrypted_size == 0:
            return 0
        return (self.transferred_size / self.encrypted_size) * 100
    
    def is_complete(self) -> bool:
        """Check if transfer is complete"""
        return self.status == "completed"


@dataclass
class Peer:
    """
    Represents a peer in the network
    """
    peer_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    username: str = "Anonymous"
    public_key: str = ""  # RSA public key in PEM format
    session_key: str = ""  # AES session key (encrypted)
    connected_at: datetime = field(default_factory=datetime.utcnow)
    last_activity: datetime = field(default_factory=datetime.utcnow)
    is_online: bool = True
    
    def update_activity(self) -> None:
        """Update last activity timestamp"""
        self.last_activity = datetime.utcnow()
