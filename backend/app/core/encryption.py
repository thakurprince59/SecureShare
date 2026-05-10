"""
End-to-end encryption utilities
"""
import os
import json
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import secrets


class EncryptionManager:
    """
    Handles encryption and decryption operations for SecureShare
    """
    
    # RSA key size (2048 bits for balance between security and performance)
    RSA_KEY_SIZE = 2048
    
    # AES block size
    BLOCK_SIZE = 128  # bits
    
    # Salt size for key derivation
    SALT_SIZE = 16  # bytes
    
    @staticmethod
    def generate_rsa_keypair() -> tuple[bytes, bytes]:
        """
        Generate RSA public-private key pair
        
        Returns:
            Tuple of (public_key_pem, private_key_pem) as bytes
        """
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=EncryptionManager.RSA_KEY_SIZE,
            backend=default_backend()
        )
        
        public_key = private_key.public_key()
        
        # Serialize to PEM format
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        
        return public_pem, private_pem
    
    @staticmethod
    def generate_aes_key() -> bytes:
        """
        Generate a random AES-256 key
        
        Returns:
            32-byte AES key
        """
        return secrets.token_bytes(32)  # 256 bits
    
    @staticmethod
    def generate_iv() -> bytes:
        """
        Generate a random initialization vector for AES
        
        Returns:
            16-byte IV
        """
        return secrets.token_bytes(16)  # 128 bits
    
    @staticmethod
    def rsa_encrypt_key(public_key_pem: bytes, aes_key: bytes) -> bytes:
        """
        Encrypt an AES key using RSA public key
        
        Args:
            public_key_pem: RSA public key in PEM format
            aes_key: AES key to encrypt
            
        Returns:
            Encrypted key
        """
        public_key = serialization.load_pem_public_key(
            public_key_pem,
            backend=default_backend()
        )
        
        encrypted_key = public_key.encrypt(
            aes_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        return encrypted_key
    
    @staticmethod
    def rsa_decrypt_key(private_key_pem: bytes, encrypted_key: bytes) -> bytes:
        """
        Decrypt an AES key using RSA private key
        
        Args:
            private_key_pem: RSA private key in PEM format
            encrypted_key: Encrypted AES key
            
        Returns:
            Decrypted AES key
        """
        private_key = serialization.load_pem_private_key(
            private_key_pem,
            password=None,
            backend=default_backend()
        )
        
        aes_key = private_key.decrypt(
            encrypted_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        return aes_key
    
    @staticmethod
    def aes_encrypt(data: bytes, key: bytes, iv: bytes) -> bytes:
        """
        Encrypt data using AES-256-CBC
        
        Args:
            data: Data to encrypt
            key: AES key (32 bytes)
            iv: Initialization vector (16 bytes)
            
        Returns:
            Encrypted data
        """
        cipher = Cipher(
            algorithms.AES(key),
            modes.CBC(iv),
            backend=default_backend()
        )
        
        encryptor = cipher.encryptor()
        
        # Pad data to block size
        padded_data = EncryptionManager._add_padding(data)
        
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()
        
        return ciphertext
    
    @staticmethod
    def aes_decrypt(ciphertext: bytes, key: bytes, iv: bytes) -> bytes:
        """
        Decrypt data using AES-256-CBC
        
        Args:
            ciphertext: Encrypted data
            key: AES key (32 bytes)
            iv: Initialization vector (16 bytes)
            
        Returns:
            Decrypted data
        """
        cipher = Cipher(
            algorithms.AES(key),
            modes.CBC(iv),
            backend=default_backend()
        )
        
        decryptor = cipher.decryptor()
        padded_data = decryptor.update(ciphertext) + decryptor.finalize()
        
        # Remove padding
        data = EncryptionManager._remove_padding(padded_data)
        
        return data
    
    @staticmethod
    def _add_padding(data: bytes) -> bytes:
        """
        Add PKCS7 padding to data
        
        Args:
            data: Data to pad
            
        Returns:
            Padded data
        """
        block_size = 16  # AES block size in bytes
        padding_length = block_size - (len(data) % block_size)
        padding = bytes([padding_length] * padding_length)
        return data + padding
    
    @staticmethod
    def _remove_padding(data: bytes) -> bytes:
        """
        Remove PKCS7 padding from data
        
        Args:
            data: Padded data
            
        Returns:
            Unpadded data
        """
        padding_length = data[-1]
        return data[:-padding_length]
    
    @staticmethod
    def create_session_key(
        shared_secret: bytes,
        salt: bytes = None,
        info: str = "secureshare-session-key"
    ) -> tuple[bytes, bytes]:
        """
        Derive a session key from shared secret
        
        Args:
            shared_secret: Shared secret from key exchange
            salt: Optional salt (will be generated if not provided)
            info: Context string
            
        Returns:
            Tuple of (session_key, salt)
        """
        if salt is None:
            salt = secrets.token_bytes(16)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        
        session_key = kdf.derive(shared_secret)
        
        return session_key, salt
