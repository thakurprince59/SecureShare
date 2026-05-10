# SecureShare Backend Setup Guide

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git

## Installation Steps

### 1. Create Python Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings (optional for development)
# Default settings are already configured for local development
```

**Important .env Settings:**
- `DEBUG=True` for development
- `SECRET_KEY` - Change this in production
- `CORS_ORIGINS` - Update with your frontend URL
- `MAX_FILE_SIZE` - Maximum upload size (default: 100MB)

### 4. Run the Server

```bash
python main.py
```

You should see output like:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## API Documentation

Once running, view interactive API docs at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── routes.py           # REST API endpoints
│   ├── core/
│   │   ├── config.py           # Configuration
│   │   └── encryption.py       # Encryption utilities
│   ├── models/
│   │   └── room.py             # Data models
│   └── websockets/
│       ├── handlers.py         # Event handlers
│       └── manager.py          # Room management
├── main.py                     # Application entry point
├── requirements.txt            # Dependencies
├── .env.example               # Example env config
└── .gitignore
```

## Key Files Explained

### main.py
- FastAPI application setup
- Socket.IO server configuration
- Route registration
- Startup/shutdown handlers

### app/core/encryption.py
- AES-256 encryption/decryption
- RSA key generation and operations
- Key derivation functions
- Secure random generation

### app/websockets/manager.py
- Room creation and management
- Peer connection tracking
- Automatic room cleanup
- Connection state management

### app/websockets/handlers.py
- WebSocket event handlers
- Room creation logic
- File transfer coordination
- Peer signaling

### app/api/routes.py
- REST endpoints
- Room management endpoints
- Statistics endpoints
- QR code generation

## WebSocket Events

### Emitted by Client

**create_room**
```json
{
  "username": "user"
}
```

**join_room**
```json
{
  "room_code": "ABC123",
  "username": "user"
}
```

**webrtc_offer**
```json
{
  "target_peer_id": "peer-id",
  "offer": { "type": "offer", "sdp": "..." }
}
```

**webrtc_answer**
```json
{
  "target_peer_id": "peer-id",
  "answer": { "type": "answer", "sdp": "..." }
}
```

**ice_candidate**
```json
{
  "target_peer_id": "peer-id",
  "candidate": { "candidate": "...", "sdpMLineIndex": 0, ... }
}
```

### Received by Client

**room_created**
```json
{
  "room_id": "uuid",
  "room_code": "ABC123",
  "peer_id": "socket-id",
  "private_key": "RSA private key PEM",
  "public_key": "RSA public key PEM",
  "peers": []
}
```

**room_joined**
```json
{
  "room_id": "uuid",
  "room_code": "ABC123",
  "peer_id": "socket-id",
  "private_key": "RSA private key PEM",
  "public_key": "RSA public key PEM",
  "peers": [...]
}
```

**peer_joined**
```json
{
  "peer_id": "peer-socket-id",
  "username": "username",
  "public_key": "RSA public key PEM",
  "peers_count": 2
}
```

**peer_left**
```json
{
  "peer_id": "peer-socket-id",
  "peers_count": 1
}
```

**webrtc_offer / webrtc_answer / ice_candidate**
- Relayed from peer with `from_peer_id`

## REST API Endpoints

### Create Room
```
POST /api/rooms
Request: {}
Response: {
  "room_id": "uuid",
  "room_code": "ABC123",
  "created_at": "2024-01-01T12:00:00"
}
```

### Get Room
```
GET /api/rooms/{room_code}
Response: {
  "room_id": "uuid",
  "room_code": "ABC123",
  "peer_count": 2,
  "peers": [...],
  "created_at": "2024-01-01T12:00:00"
}
```

### Generate QR Code
```
POST /api/rooms/{room_id}/qr-code
Request: {}
Response: {
  "room_id": "uuid",
  "room_code": "ABC123",
  "qr_code": "data:image/png;base64,..."
}
```

### Server Statistics
```
GET /api/stats
Response: {
  "active_rooms": 5,
  "connected_peers": 12,
  "timestamp": "2024-01-01T12:00:00"
}
```

### Health Check
```
GET /api/health
Response: {
  "status": "healthy",
  "version": "1.0.0"
}
```

## Error Handling

All errors follow a standard format:
```json
{
  "detail": "Error message"
}
```

HTTP Status Codes:
- `200` - Success
- `400` - Bad Request
- `404` - Not Found
- `500` - Server Error

## Security Notes

1. **Change SECRET_KEY in production** - Use a secure random string
2. **Update CORS_ORIGINS** - Only allow your frontend domain
3. **Use HTTPS in production** - Secure all connections
4. **Validate file sizes** - Check MAX_FILE_SIZE settings
5. **Monitor uploads** - Track disk usage for uploads
6. **Clean up transfers** - Old transfer data should be deleted

## Logging

The application includes comprehensive logging:

```python
import logging
logger = logging.getLogger(__name__)

# Access logs in console output
# Adjust logging level in config.py if needed
```

## Performance Tuning

### Connection Settings
- `ping_timeout=60` - Disconnect inactive clients after 60s
- `ping_interval=25` - Ping clients every 25s

### Room Settings
- `ROOM_TIMEOUT_SECONDS=3600` - Delete room after 1 hour
- `ROOM_CLEANUP_INTERVAL=300` - Check for cleanup every 5 minutes

### File Upload
- `MAX_FILE_SIZE=104857600` - 100MB limit (adjust as needed)

## Troubleshooting

### Connection Issues
```bash
# Check if server is running
curl http://localhost:8000/api/health

# View real-time logs
python main.py
```

### Import Errors
```bash
# Verify all packages installed
pip list | grep -E "fastapi|uvicorn|socketio|cryptography"

# Reinstall if needed
pip install -r requirements.txt --force-reinstall
```

### Port Already in Use
```bash
# Change port in main.py or use environment variable
PORT=8001 python main.py

# Or kill the process using port 8000
# Linux/Mac:
lsof -i :8000 | awk 'NR!=1 {print $2}' | xargs kill -9

# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### CORS Issues
Update `CORS_ORIGINS` in `.env` with your frontend URL:
```
CORS_ORIGINS=["http://localhost:5173", "https://yourdomain.com"]
```

## Monitoring

Monitor the application with:

```python
# Get current statistics
curl http://localhost:8000/api/stats

# Check health
curl http://localhost:8000/api/health

# View logs in main.py output
```

## Production Deployment

### Using Render
1. Push code to GitHub
2. Create new Web Service on Render
3. Connect to GitHub repository
4. Set environment variables
5. Deploy

### Using Railway
1. Push code to GitHub
2. Create new project on Railway
3. Add GitHub repository
4. Set environment variables
5. Deploy

### Using Docker
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

## Database (Optional)

Currently, the application uses in-memory storage. For persistence, integrate:

- **SQLite**: `sqlite3` (simple local storage)
- **PostgreSQL**: `asyncpg` + `sqlalchemy` (production-grade)
- **MongoDB**: `motor` (NoSQL option)

## Next Steps

1. Install and run backend
2. Set up frontend (see frontend/SETUP.md)
3. Test connection by opening frontend
4. Create and join rooms
5. Test file transfers

## Support

- Check logs for detailed error messages
- Review API documentation at http://localhost:8000/docs
- Check WebSocket events in browser console
- Verify CORS settings if frontend can't connect
