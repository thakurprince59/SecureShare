# SecureShare Architecture & Implementation Guide

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Client Browser                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              React Frontend                           │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌────────────┐  │   │
│  │  │  Components  │  │  Context API │  │  Hooks     │  │   │
│  │  └──────────────┘  └──────────────┘  └────────────┘  │   │
│  │         │                │                 │          │   │
│  │         └────────────────┴─────────────────┘          │   │
│  │                    │                                   │   │
│  │  ┌────────────────────────────────────────────────┐   │   │
│  │  │          Utils Layer                           │   │   │
│  │  ├──────────────────────────────────────────────┤   │   │
│  │  │  • Encryption (TweetNaCl)                    │   │   │
│  │  │  • Socket.IO Client                          │   │   │
│  │  │  • WebRTC Utilities                          │   │   │
│  │  │  • Helper Functions                          │   │   │
│  │  └──────────────────────────────────────────────┘   │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
         │                             │
    ┌────▼──────────────────────────────▼────┐
    │  WebSocket (Socket.IO)                  │
    │  + P2P (WebRTC Data Channels)          │
    └────┬──────────────────────────────┬────┘
         │                              │
┌────────▼──────────────────────────────▼────────┐
│        FastAPI Signaling Server                 │
│  ┌──────────────────────────────────────────┐  │
│  │    Room Manager                          │  │
│  │  ├─ Create/Join/Delete Rooms             │  │
│  │  ├─ Manage Peer Connections              │  │
│  │  └─ Auto-cleanup Inactive Rooms          │  │
│  └──────────────────────────────────────────┘  │
│                                                 │
│  ┌──────────────────────────────────────────┐  │
│  │    WebSocket Handlers                    │  │
│  │  ├─ Socket Events Processing             │  │
│  │  ├─ Signal Relaying (Offer/Answer)      │  │
│  │  └─ ICE Candidate Handling               │  │
│  └──────────────────────────────────────────┘  │
│                                                 │
│  ┌──────────────────────────────────────────┐  │
│  │    Encryption Manager                    │  │
│  │  ├─ AES-256 Encryption                   │  │
│  │  ├─ RSA Key Generation                   │  │
│  │  └─ Key Derivation                       │  │
│  └──────────────────────────────────────────┘  │
│                                                 │
│  ┌──────────────────────────────────────────┐  │
│  │    REST API Endpoints                    │  │
│  │  ├─ /api/rooms (CRUD)                    │  │
│  │  ├─ /api/stats (Statistics)              │  │
│  │  └─ /api/qr-code (QR Generation)        │  │
│  └──────────────────────────────────────────┘  │
└────────────────────────────────────────────────┘
```

## Data Flow

### Room Creation Flow
```
Client1                Server               Client2
  │                      │                    │
  ├─create_room──────────►                    │
  │                      │                    │
  │                 [Generate ID]             │
  │                 [Create Room]             │
  │                      │                    │
  ◄──room_created────────┤                    │
  │ (RSA keys)           │                    │
  │                      │                    │
```

### File Transfer Flow
```
Client1 (Sender)         Server          Client2 (Receiver)
     │                      │                    │
     ├─select file          │                    │
     │                      │                    │
     ├─generate AES key     │                    │
     │                      │                    │
     ├─encrypt file─────────┤                    │
     │                      │                    │
     ├─initiate_transfer───►├──transfer_offer──► │
     │                      │                    │
     │                      │ ◄──transfer_accept─┤
     │                      │                    │
     ├─webrtc_offer────────►├──webrtc_offer────► │
     │                      │                    │
     │ ◄────webrtc_answer───┤◄──webrtc_answer────┤
     │                      │                    │
     ├──[ICE Candidates]────►──[ICE Candidates]─► │
     │                      │                    │
     ├═════[P2P WebRTC Data Channel]=════════════► │
     │    (Encrypted chunks)                      │
     │                      │                    │
     │                      │ [decrypt locally]  │
     │                      │                    │
     │                      │ ◄──[transfer_complete]
     │
```

## Encryption Architecture

### Key Exchange (RSA)
```
Peer A                                    Peer B
  │                                         │
  ├─ Generate RSA keypair                   │
  │  ├─ Private Key (Keep Secret)           │
  │  └─ Public Key (Share)                  │
  │                                         │
  ├─ Generate AES-256 key (File Key)        │
  │                                         │
  ├─ Encrypt AES key with Peer B's RSA Public Key
  │                                         │
  ├─ Send Encrypted AES Key ────────────────►
  │                          [Secure Channel]
  │                                         │
  │                     ◄─ Encrypt AES key with Peer A's RSA Public Key
  │                        (Peer B does same)
  │
  └─ Both now have same AES key (only they know it)
```

### File Encryption (AES-256)
```
Plaintext File
     │
     ▼
┌──────────────────────┐
│  Read File Chunks    │  (64KB each)
│  (Sequential)        │
└──────────────────────┘
     │
     ▼
┌──────────────────────┐
│  AES-256 Encryption  │
│  (CTR/CBC mode)      │
│  with:               │
│  - AES Key           │
│  - Random IV         │
└──────────────────────┘
     │
     ▼
┌──────────────────────┐
│  Prepend IV to       │
│  Encrypted Data      │
└──────────────────────┘
     │
     ▼
┌──────────────────────┐
│  Base64 Encode       │  (For transmission)
└──────────────────────┘
     │
     ▼
Encrypted Chunk Ready for Transfer
```

## Component Hierarchy

```
App
├─ LoadingScreen
│  └─ Animated Loading
│
├─ AppProvider (Context)
│  └─ room, peers, transfers, username
│
└─ AppContent
   ├─ Dashboard (Home)
   │  ├─ RoomForm (Join Room)
   │  ├─ Stats (Server Stats)
   │  └─ Features Display
   │
   └─ RoomScreen (File Sharing)
      ├─ RoomHeader
      │  ├─ Room Code
      │  ├─ Peer Count
      │  ├─ Copy Code Button
      │  ├─ QR Code Button
      │  └─ Leave Room Button
      │
      ├─ FileUploadZone (Main Content)
      │  ├─ Drag & Drop Area
      │  └─ File Queue
      │     ├─ File Items
      │     ├─ Recipient Selector
      │     └─ Send Button
      │
      ├─ TransfersList
      │  └─ Transfer Items
      │     ├─ Status Icon
      │     ├─ Progress Bar
      │     ├─ Speed/ETA
      │     └─ Cancel Button
      │
      └─ PeersList (Sidebar)
         └─ Peer Items
            ├─ Avatar
            ├─ Name
            ├─ Status Indicator
            └─ Connection Time
```

## Hook Architecture

```
Custom Hooks
├─ useApp()
│  └─ Global state (room, peers, transfers)
│
├─ useFileUpload()
│  └─ File queue management & drag-drop
│
├─ useWebRTC()
│  └─ Peer connections & data channels
│
├─ useSocket()
│  └─ Socket.IO event listeners
│
├─ useTransferProgress()
│  └─ Transfer progress tracking
│
└─ useCountdown()
   └─ Timer functionality
```

## State Management

```
AppContext (Global)
├─ room: { room_id, room_code, peers, private_key, public_key }
├─ peers: [{ peer_id, username, public_key }]
├─ transfers: [{ id, filename, progress, speed, status }]
├─ username: string
├─ connected: boolean
└─ theme: "dark" | "light"

Component Local State
├─ files: File[]
├─ isDragging: boolean
├─ loading: boolean
└─ showQRCode: boolean

WebRTC State (useWebRTC hook)
├─ peerConnections: { peerId -> RTCPeerConnection }
└─ dataChannels: { peerId -> RTCDataChannel }
```

## Security Considerations

### Client-Side Security
1. **Key Generation**
   - Keys generated in browser memory only
   - Never sent to server
   - Destroyed after use

2. **File Encryption**
   - Encrypted before leaving browser
   - Server never sees unencrypted data
   - Each transfer has unique key

3. **HTTPS/TLS**
   - Required for crypto.subtle API
   - Protects signaling communication
   - Prevents man-in-the-middle

### Server-Side Security
1. **No Key Storage**
   - Server never stores encryption keys
   - Keys exist only during handshake
   - Immediately destroyed after use

2. **Room Isolation**
   - Each room is separate
   - No access to other room data
   - Auto-delete after timeout

3. **Rate Limiting**
   - Prevent abuse
   - Limit connections per peer
   - Monitor abnormal activity

## Performance Optimization

### File Transfer Optimization
```
Large File (100MB+)
    │
    ├─ Split into 64KB chunks
    │
    ├─ Encrypt each chunk
    │     (Parallel where possible)
    │
    ├─ Send via WebRTC Data Channel
    │     (Ordered delivery)
    │
    ├─ Buffer received chunks
    │
    └─ Decrypt and combine chunks
         (Reconstruct original file)
```

### Network Optimization
- **Chunked Transfer**: Prevents memory overflow
- **WebRTC**: Direct P2P avoids server bottleneck
- **Lazy Loading**: Components load on demand
- **Code Splitting**: Vite automatic splitting

### Frontend Optimization
- **Component Memoization**: Prevent unnecessary re-renders
- **Event Debouncing**: Limit update frequency
- **Virtual Scrolling**: For large lists (future)
- **Lazy Loading**: Images and components

## Error Handling

```
Error Hierarchy

Network Errors
├─ Connection Lost
├─ Timeout
└─ CORS

Encryption Errors
├─ Key Generation Failed
├─ Encryption Failed
└─ Decryption Failed

File Errors
├─ File Not Found
├─ File Too Large
└─ Storage Full

WebRTC Errors
├─ Connection Failed
├─ Data Channel Failed
└─ Signaling Failed
```

## Testing Strategy

### Unit Tests
- Encryption utilities
- Helper functions
- Hook logic

### Integration Tests
- Room creation/joining
- File transfer flow
- Encryption end-to-end

### E2E Tests
- Multiple browsers
- File transfer scenarios
- Error handling

## Performance Metrics

### Benchmarks
- Room creation: < 100ms
- Peer connection: < 1s
- File encryption (1MB): < 100ms
- Transfer speed: Limited by network

### Monitoring
- Active rooms count
- Connected peers count
- Transfer success rate
- Average transfer speed

## Future Enhancements

### Features
- [ ] File previews
- [ ] Batch operations
- [ ] Transfer history
- [ ] User accounts
- [ ] Large file support (chunking)
- [ ] Resume interrupted transfers
- [ ] Selective file encryption
- [ ] Comment/message system

### Performance
- [ ] Redis for faster signaling
- [ ] CDN for static assets
- [ ] Database for persistence
- [ ] Caching strategies
- [ ] Worker threads for crypto

### Security
- [ ] Rate limiting
- [ ] CAPTCHA protection
- [ ] Two-factor auth
- [ ] IP whitelisting
- [ ] Audit logging

### UX
- [ ] Mobile app (React Native)
- [ ] Desktop app (Electron)
- [ ] Offline mode
- [ ] Accessibility improvements
- [ ] i18n support

---

**Architecture designed for scalability, security, and performance**
