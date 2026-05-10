# SecureShare Deployment Guide

## Quick Start Comparison

| Platform | Difficulty | Cost | Deployment Time | Best For |
|----------|-----------|------|-----------------|----------|
| Vercel + Render | Easy | Free | 5 minutes | Best overall |
| Railway | Easy | Free tier | 5 minutes | Simple setup |


## Option 1: Vercel (Frontend) + Render (Backend) - RECOMMENDED

### Frontend Deployment (Vercel)

#### Step 1: Push to GitHub
```bash
git add .
git commit -m "Deploy to production"
git push origin main
```

#### Step 2: Create Vercel Account
- Go to https://vercel.com
- Sign up with GitHub
- Authorize Vercel

#### Step 3: Import Project
1. Click "New Project"
2. Select your GitHub repository
3. Configure project (auto-detected)
4. Click Deploy

#### Step 4: Set Environment Variables
1. Go to project settings
2. Environment Variables
3. Add variable:
   ```
   VITE_API_URL=https://your-backend.herokuapp.com
   ```
4. Redeploy

### Backend Deployment (Render)

#### Step 1: Create Render Account
- Go to https://render.com
- Sign up (free tier available)

#### Step 2: Create Web Service
1. Dashboard → New Web Service
2. Select GitHub repository
3. Configure:
   ```
   Name: secureshare-backend
   Runtime: Python 3
   Build Command: pip install -r requirements.txt
   Start Command: python main.py
   ```

#### Step 3: Set Environment Variables
1. Environment tab
2. Add variables:
   ```
   DEBUG=False
   SECRET_KEY=your-very-secure-random-key-here-32-chars-minimum
   ALGORITHM=HS256
   CORS_ORIGINS=["https://your-vercel-domain.vercel.app"]
   MAX_FILE_SIZE=104857600
   ROOM_TIMEOUT_SECONDS=3600
   ROOM_CLEANUP_INTERVAL=300
   ```

#### Step 4: Deploy
- Click Deploy
- Wait for build to complete (2-3 minutes)
- Note the URL (https://secureshare-backend.onrender.com)

#### Step 5: Update Frontend
- Go back to Vercel
- Add environment variable:
  ```
  VITE_API_URL=https://secureshare-backend.onrender.com
  ```
- Redeploy

## Option 2: Railway

### Frontend on Railway
1. Go to https://railway.app
2. Create new project
3. Deploy from GitHub
4. Set environment: `VITE_API_URL=...`

### Backend on Railway
1. Create new service
2. Select PostgreSQL (if needed)
3. Deploy from GitHub
4. Set environment variables
5. Get URL from service settings

## Option 3: Docker Deployment

### Create Dockerfile (Backend)

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Run application
CMD ["python", "main.py"]
```

### Create docker-compose.yml (Root)

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DEBUG: "False"
      SECRET_KEY: "your-secret-key-here"
      CORS_ORIGINS: '["http://localhost:5173"]'
    volumes:
      - ./backend:/app

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "3000:3000"
    environment:
      VITE_API_URL: "http://localhost:8000"
    depends_on:
      - backend
```

### Docker Frontend Dockerfile

```dockerfile
# frontend/Dockerfile
FROM node:18-alpine AS build

WORKDIR /app

COPY package*.json ./

RUN npm install

COPY . .

RUN npm run build

FROM node:18-alpine

WORKDIR /app

RUN npm install -g serve

COPY --from=build /app/dist ./dist

EXPOSE 3000

CMD ["serve", "-s", "dist", "-l", "3000"]
```

### Deploy with Docker
```bash
docker-compose up -d
```

## Production Checklist

### Security
- [ ] Change `SECRET_KEY` to random string
- [ ] Set `DEBUG=False`
- [ ] Update `CORS_ORIGINS` to your domain
- [ ] Use HTTPS everywhere
- [ ] Set secure cookies
- [ ] Add rate limiting
- [ ] Enable HSTS headers

### Performance
- [ ] Enable gzip compression
- [ ] Set up CDN for frontend
- [ ] Configure caching headers
- [ ] Optimize database queries
- [ ] Set up monitoring/logging
- [ ] Configure auto-scaling

### Reliability
- [ ] Set up error tracking (Sentry)
- [ ] Configure uptime monitoring
- [ ] Set up automated backups
- [ ] Test disaster recovery
- [ ] Configure health checks
- [ ] Set up alerts

### Compliance
- [ ] Review data privacy policies
- [ ] Add privacy notice
- [ ] Accept terms of use
- [ ] Handle user data securely
- [ ] GDPR compliance (if EU users)

## Environment Variables Reference

### Backend (.env)
```
# Development
DEBUG=True
SECRET_KEY=dev-secret-key-change-in-production

# Server
HOST=0.0.0.0
PORT=8000

# CORS
CORS_ORIGINS=["http://localhost:5173", "http://localhost:3000"]

# Security
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Files
UPLOAD_DIRECTORY=./uploads
MAX_FILE_SIZE=104857600

# Rooms
ROOM_TIMEOUT_SECONDS=3600
ROOM_CLEANUP_INTERVAL=300
```

### Frontend (.env.local or .env.production)
```
VITE_API_URL=http://localhost:8000
```

## Monitoring & Logging

### Backend Logging
```python
import logging

logger = logging.getLogger(__name__)
logger.info("Application started")
logger.error("Error occurred", exc_info=True)
```

### Frontend Error Tracking
```javascript
// Add Sentry
import * as Sentry from "@sentry/react";

Sentry.init({
  dsn: "your-sentry-dsn",
  environment: "production",
});
```

### Health Checks
```bash
# Test backend
curl https://your-backend.com/api/health

# Test frontend
curl https://your-frontend.com/
```

## Scaling Considerations

### Horizontal Scaling
- Backend is stateless (can run multiple instances)
- Use load balancer (AWS ELB, Nginx)
- Share session data via Redis (optional)

### Vertical Scaling
- Increase server RAM/CPU
- Optimize database queries
- Cache frequently accessed data

### Database
- Start with SQLite
- Migrate to PostgreSQL for production
- Set up automatic backups

## Common Issues & Solutions

### CORS Errors
**Problem**: Frontend can't connect to backend
**Solution**: Update `CORS_ORIGINS` in backend .env
```
CORS_ORIGINS=["https://your-frontend.vercel.app"]
```

### WebRTC Connection Issues
**Problem**: Peers can't connect for P2P transfer
**Solution**: 
- Use STUN servers (included by default)
- Check firewall/NAT settings
- Test with simple UDP packets

### File Transfer Failures
**Problem**: Files fail to transfer
**Solution**:
- Check file size limits
- Verify network stability
- Test with smaller files first

### High Latency
**Problem**: Slow transfers
**Solution**:
- Deploy backend closer to users
- Use CDN for frontend
- Optimize file chunk size
- Monitor network bandwidth

## Cost Estimates (Monthly)

### Free Tier
- Vercel: Free
- Render: Free (with limitations)
- Railway: Free tier available
- **Total: $0**

### Hobby Tier
- Vercel Pro: $20
- Render: $7 (starter instance)
- Cloudflare CDN: Free/paid
- **Total: $27+**

### Production Tier
- AWS/GCP: $50-200+
- Database: $15-100
- CDN: $10-50
- Monitoring: $10-50
- **Total: $85-400+**

## Useful Links

### Platforms
- [Vercel](https://vercel.com)
- [Render](https://render.com)
- [Railway](https://railway.app)
- [Heroku](https://heroku.com)
- [Fly.io](https://fly.io)

### Monitoring
- [Sentry](https://sentry.io)
- [DataDog](https://datadoghq.com)
- [New Relic](https://newrelic.com)
- [Grafana](https://grafana.com)

### CDN
- [Cloudflare](https://cloudflare.com)
- [AWS CloudFront](https://aws.amazon.com/cloudfront/)
- [Netlify](https://netlify.com)
- [Fastly](https://fastly.com)

## Support

- Check platform documentation
- Review deployment logs
- Monitor application health
- Test in staging environment first
- Use feature flags for gradual rollout
