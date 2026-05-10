# SecureShare - End-to-End Encrypted P2P File Sharing

A modern, production-ready peer-to-peer file sharing web application with end-to-end encryption. Share files securely with zero-knowledge encryption - your files are encrypted before they leave your device.

## 🎯 Features

### Core Features
- **End-to-End Encryption**: AES-256 encryption with NaCl for secure key exchange
- **P2P File Transfer**: Direct peer-to-peer connections using WebRTC Data Channels
- **Real-time Signaling**: Socket.IO based WebSocket signaling server
- **Room System**: Create temporary secure rooms with unique codes
- **QR Code Sharing**: Generate and share QR codes for easy room joining
- **Progress Tracking**: Live transfer progress, speed, and ETA
- **Multi-file Support**: Queue and transfer multiple files
- **Drag & Drop**: Intuitive drag-and-drop file upload

### Security Features
- Client-side file encryption using AES-256
- RSA key exchange for session key establishment
- Zero-knowledge architecture - server never sees decrypted files
- Temporary room-based sharing
- Secure token generation for room identification
- Automatic cleanup of inactive rooms

### UI/UX Features
- Modern glassmorphism design
- Responsive layout (mobile + desktop)
- Smooth animations with Framer Motion
- Dark theme with gradient accents
- Real-time notifications
- Connection status indicators
- Beautiful loading states

## 🛠️ Tech Stack

### Frontend
- React 18.2.0
- Vite (build tool)
- Tailwind CSS (styling)
- Framer Motion (animations)
- Socket.IO Client (real-time communication)
- WebRTC (P2P data transfer)
- TweetNaCl.js (encryption)

### Backend
- Python 3.8+
- FastAPI (web framework)
- Uvicorn (ASGI server)
- Socket.IO (real-time events)
- Cryptography library (encryption utilities)
- QRCode (QR code generation)

### Database
- None required (stateless architecture)

## 📁 Project Structure

```
SecureShare/
├── backend/                          # Python FastAPI backend
│   ├── app/
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── routes.py             # REST API endpoints
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py             # Configuration settings
│   │   │   └── encryption.py         # Encryption utilities
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── room.py               # Data models
│   │   ├── websockets/
│   │   │   ├── __init__.py
│   │   │   ├── handlers.py           # WebSocket event handlers
│   │   │   └── manager.py            # Room and peer management
│   │   └── __init__.py
│   ├── main.py                       # Main FastAPI application
│   ├── requirements.txt              # Python dependencies
│   ├── .env.example                  # Example environment variables
│   └── .gitignore
│
├── frontend/                         # React + Vite frontend
│   ├── src/
│   │   ├── components/               # React components
│   │   │   ├── Dashboard.jsx         # Home/dashboard
│   │   │   ├── RoomScreen.jsx        # Main room interface
│   │   │   ├── RoomHeader.jsx        # Room header with controls
│   │   │   ├── PeersList.jsx         # Connected peers
│   │   │   ├── FileUploadZone.jsx    # File upload interface
│   │   │   ├── TransfersList.jsx     # Active transfers
│   │   │   ├── RoomForm.jsx          # Room joining form
│   │   │   ├── Stats.jsx             # Server statistics
│   │   │   └── LoadingScreen.jsx     # Loading state
│   │   ├── context/
│   │   │   └── AppContext.jsx        # Global app state
│   │   ├── hooks/
│   │   │   └── index.js              # Custom React hooks
│   │   ├── utils/
│   │   │   ├── encryption.js         # Client-side encryption
│   │   │   ├── socket.js             # Socket.IO manager
│   │   │   ├── webrtc.js             # WebRTC utilities
│   │   │   └── helpers.js            # Helper functions
│   │   ├── App.jsx                   # Root component
│   │   ├── main.jsx                  # Entry point
│   │   └── index.css                 # Global styles
│   ├── index.html                    # HTML template
│   ├── package.json                  # Node dependencies
│   ├── vite.config.js                # Vite configuration
│   ├── tailwind.config.js            # Tailwind configuration
│   ├── postcss.config.js             # PostCSS configuration
│   ├── .gitignore
│   └── .env.example
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+ (for backend)
- Node.js 16+ (for frontend)
- npm or yarn

### Backend Setup

1. **Clone and navigate to backend**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

5. **Run the backend server**
   ```bash
   python main.py
   ```
   
   Server will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Create environment file**
   ```bash
   cp .env.example .env.local
   # Edit .env.local if needed (default is http://localhost:8000)
   ```

4. **Run development server**
   ```bash
   npm run dev
   ```
   
   App will be available at `http://localhost:5173`

5. **Build for production**
   ```bash
   npm run build
   ```

## 🔐 How Encryption Works

### Key Exchange Process
1. **Room Creation**: Both peers generate RSA key pairs
2. **Key Exchange**: Public keys are shared through signaling server
3. **Session Key**: AES-256 session key is generated and encrypted with peer's public key
4. **File Encryption**: Files are encrypted with AES-256 before transfer

### File Transfer Process
1. **File Selection**: User selects file for transfer
2. **Encryption**: File is encrypted client-side using AES-256-CBC
3. **Chunking**: Encrypted file is split into 64KB chunks
4. **P2P Transfer**: Chunks are sent via WebRTC Data Channels
5. **Decryption**: Receiver decrypts file using shared session key
6. **Save**: Decrypted file is saved to receiver's device

### Security Guarantees
- **Zero-Knowledge**: Server never sees unencrypted files
- **No Key Storage**: Keys exist only in memory during session
- **Automatic Cleanup**: Session data is destroyed after transfer
- **Temporary Rooms**: Rooms auto-delete after timeout
- **No Persistence**: No file data stored on server

## 📱 Usage Guide

### Creating a Room
1. Open the app at `http://localhost:5173`
2. Enter your username
3. Click "Create New Room"
4. Share the room code with others

### Joining a Room
1. Open the app
2. Enter your username
3. Paste the room code you received
4. Click "Join Room"

### Sharing Files
1. Once in a room, drag and drop files to the upload zone
2. Select the recipient peer
3. Click the action button to send
4. Monitor progress in the transfers list

### Room Features
- **Copy Code**: Copy room code to clipboard
- **Share QR Code**: Generate and display QR code
- **View Peers**: See all connected peers
- **Leave Room**: Disconnect and return to dashboard

## 🔧 API Endpoints

### REST API

#### Create Room
```
POST /api/rooms
Response: {
  "room_id": "uuid",
  "room_code": "ABC123",
  "created_at": "2024-01-01T12:00:00"
}
```

#### Get Room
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

#### Generate QR Code
```
POST /api/rooms/{room_id}/qr-code
Response: {
  "room_id": "uuid",
  "room_code": "ABC123",
  "qr_code": "data:image/png;base64,..."
}
```

#### Server Stats
```
GET /api/stats
Response: {
  "active_rooms": 5,
  "connected_peers": 12,
  "timestamp": "2024-01-01T12:00:00"
}
```

#### Health Check
```
GET /api/health
Response: {
  "status": "healthy",
  "version": "1.0.0"
}
```

### WebSocket Events

#### Client → Server
- `create_room`: Create new secure room
- `join_room`: Join existing room by code
- `webrtc_offer`: Send WebRTC offer to peer
- `webrtc_answer`: Send WebRTC answer to peer
- `ice_candidate`: Send ICE candidate

#### Server → Client
- `room_created`: Room successfully created
- `room_joined`: Successfully joined room
- `peer_joined`: New peer connected to room
- `peer_left`: Peer disconnected from room
- `webrtc_offer`: Receive WebRTC offer from peer
- `webrtc_answer`: Receive WebRTC answer from peer
- `ice_candidate`: Receive ICE candidate

## 🧪 Testing

### Test Scenario 1: Local Transfer
1. Open two browser windows (side by side)
2. Create room in first window
3. Join room in second window
4. Upload files from first to second
5. Verify encryption and transfer

### Test Scenario 2: Cross-Device
1. Backend on computer (accessible to both devices)
2. Frontend on both devices pointing to same backend
3. Create/join rooms and test transfers

## 📊 Performance Tips

### Optimization Tips
- Keep file sizes under 500MB for smooth transfers
- Use Chrome/Edge for best WebRTC performance
- Ensure good network connectivity
- Close unused browser tabs

### Scaling Considerations
- Backend is stateless (can run multiple instances)
- Use Redis for signaling coordination (optional)
- Load balance frontend across CDN
- Monitor active rooms and peer connections

## 🐛 Troubleshooting

### WebRTC Connection Issues
- Check firewall settings
- Verify STUN/TURN servers are accessible
- Check browser console for errors
- Ensure both peers are in same room

### Encryption Errors
- Verify crypto.subtle is available (HTTPS required)
- Check TweetNaCl.js is loaded
- Verify key exchange completed

### Socket Connection Issues
- Verify backend is running on correct port
- Check CORS settings in backend
- Verify frontend is connecting to correct URL
- Check network connectivity

### File Transfer Failures
- Verify both peers are connected
- Check file size limits
- Ensure sufficient disk space
- Monitor network bandwidth

## 🚀 Deployment

### Backend Deployment (Render/Railway)

1. **Create account on Render/Railway**
2. **Push code to GitHub**
3. **Connect repository**
4. **Configure environment**
   ```
   FLASK_ENV=production
   SECRET_KEY=your-secure-key-here
   CORS_ORIGINS=["https://yourdomain.com"]
   ```
5. **Deploy**

### Frontend Deployment (Vercel)

1. **Create account on Vercel**
2. **Import GitHub repository**
3. **Configure environment**
   ```
   VITE_API_URL=https://your-backend-url.com
   ```
4. **Deploy**

## 📝 Configuration

### Environment Variables (Backend)

```
# .env
DEBUG=False
SECRET_KEY=your-secret-key-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
CORS_ORIGINS=["https://yourdomain.com"]
UPLOAD_DIRECTORY=./uploads
MAX_FILE_SIZE=104857600
ROOM_TIMEOUT_SECONDS=3600
ROOM_CLEANUP_INTERVAL=300
```

### Environment Variables (Frontend)

```
# .env.local
VITE_API_URL=http://localhost:8000
```

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

MIT License - See LICENSE file for details

## 🙋 Support

For issues and questions:
- Check troubleshooting section
- Review error messages in console
- Check backend logs
- Open an issue on GitHub

## 🎓 Educational Value

This project demonstrates:
- **WebRTC**: Peer-to-peer data transfer
- **End-to-End Encryption**: Client-side cryptography
- **Real-time Communication**: WebSocket/Socket.IO
- **Modern Frontend**: React hooks, context API
- **Backend Architecture**: FastAPI, async programming
- **Security Best Practices**: Key management, encryption workflows

Perfect for:
- Computer networking projects
- Information security courses
- Web development portfolios
- Learning distributed systems

## 🔗 Useful Resources

- [WebRTC Documentation](https://webrtc.org/)
- [TweetNaCl.js](https://tweetnacl.js.org/)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Socket.IO Docs](https://socket.io/)
- [React Documentation](https://react.dev/)

---

**Made with ❤️ for secure file sharing**
#   S e c u r e S h a r e  
 