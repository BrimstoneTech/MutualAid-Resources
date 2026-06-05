# Mutual Aid & Resource Sharing Map

A **hyperlocal, self-hosted** platform where neighbors can post and discover offers/requests for goods, services, skills, time, and resources. Built with **open-source technologies** only.

## Features

### Core Functionality
- ✅ **Interactive Map**: View posts on an OpenStreetMap with color-coded markers (green=offer, red=request)
- ✅ **Post Creation**: Create offers or requests with title, description, category, location, and images
- ✅ **User Authentication**: Email-based registration with verification
- ✅ **Messaging**: Chat with other users about posts
- ✅ **Categories**: Organize posts by type (Food, Tools, Skills, Rides, etc.)
- ✅ **Location Filtering**: Filter posts by distance from your location
- ✅ **Real-time Updates**: Socket.IO for live post and message notifications

### Tech Stack

**Backend:**
- FastAPI (Python) - Async REST API
- PostgreSQL + PostGIS - Database with spatial queries
- SQLAlchemy + GeoAlchemy2 - ORM with PostGIS support
- Socket.IO - Real-time communication
- JWT - Authentication

**Frontend:**
- Next.js 14 (App Router) - React framework
- Leaflet.js + OpenStreetMap - Interactive maps
- Tailwind CSS + shadcn/ui - Styling and components
- Socket.IO Client - Real-time updates

**Infrastructure:**
- Docker Compose - Container orchestration
- All open-source, no proprietary services required

## Quick Start

### Prerequisites
- Docker
- Docker Compose
- Node.js 18+ (for local frontend development)
- Python 3.11+ (for local backend development)

### 1. Clone and Setup

```bash
# Clone the repository
git clone https://github.com/BrimstoneTech/MutualAid-Resources.git
cd MutualAid-Resources

# Copy environment file
cp .env.example .env

# Edit .env with your settings (optional)
# DATABASE_URL=postgresql+asyncpg://mutual_aid:mutual_aid_pass@localhost:5432/mutual_aid
# SECRET_KEY=your-secret-key
# FRONTEND_URL=http://localhost:3000
```

### 2. Start with Docker (Recommended)

```bash
# Start all services (database, backend, frontend)
docker-compose up -d

# Wait for services to initialize (about 30-60 seconds)
# Then open: http://localhost:3000
```

### 3. Or Run Locally

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**Database:**
```bash
# Start PostgreSQL with PostGIS
docker run -d --name mutual_aid_db \
  -e POSTGRES_USER=mutual_aid \
  -e POSTGRES_PASSWORD=mutual_aid_pass \
  -e POSTGRES_DB=mutual_aid \
  -p 5432:5432 \
  postgis/postgis:15-3.3
```

## Usage

### For Users

1. **Register**: Create an account with your email and location
2. **Verify**: Check your email for the verification code
3. **Login**: Access your account
4. **Create Post**: 
   - Click "Create Post" button
   - Select type (Offer or Request)
   - Add title, description, category
   - Set your location (automatically detected or manual)
   - Upload images (optional)
5. **Browse**: View posts on the map or in list view
6. **Filter**: Filter by category, distance, or search
7. **Message**: Contact post authors directly

### For Admins

1. **Manage Categories**: Add, edit, or delete post categories
2. **Moderate Content**: View and manage user posts
3. **User Management**: View and manage users

## API Documentation

The backend provides a comprehensive REST API with the following endpoints:

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/token` - Login and get JWT token
- `POST /auth/verify` - Verify email with code
- `GET /auth/me` - Get current user info

### Posts
- `GET /posts` - List posts with filters
- `POST /posts` - Create new post
- `GET /posts/{id}` - Get post by ID
- `PUT /posts/{id}` - Update post
- `DELETE /posts/{id}` - Delete post
- `GET /posts/nearby` - Get posts within radius
- `POST /posts/{id}/images` - Upload images
- `POST /posts/{id}/claim` - Claim a request
- `POST /posts/{id}/complete` - Mark post as completed

### Users
- `GET /users/me` - Get current user profile
- `PUT /users/me` - Update profile
- `POST /users/me/avatar` - Upload avatar
- `GET /users` - List users
- `GET /users/{id}` - Get user by ID

### Messages
- `GET /messages/conversations` - List conversations
- `POST /messages/conversations` - Create conversation
- `GET /messages/conversations/{id}` - Get conversation with messages
- `POST /messages/conversations/{id}/messages` - Send message
- `GET /messages` - List messages
- `PUT /messages/{id}/read` - Mark message as read
- `GET /messages/unread/count` - Get unread count

### Categories
- `GET /categories` - List all categories
- `POST /categories` - Create category (admin)
- `PUT /categories/{id}` - Update category (admin)
- `DELETE /categories/{id}` - Delete category (admin)

### Health
- `GET /health` - Health check
- `GET /health/db` - Database health check

## Project Structure

```
MutualAid-Resources/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── models/              # Database models
│   │   ├── __init__.py
│   │   ├── database.py      # DB configuration
│   │   ├── user.py          # User model
│   │   ├── post.py          # Post model
│   │   ├── message.py       # Message model
│   │   └── category.py      # Category model
│   ├── schemas/             # Pydantic schemas
│   ├── routes/              # API routes
│   ├── utils/               # Utility functions
│   ├── config/              # Configuration
│   └── requirements.txt     # Python dependencies
│
├── frontend/
│   ├── app/                 # Next.js app directory
│   │   ├── layout.tsx       # Root layout
│   │   ├── page.tsx        # Home page
│   │   └── globals.css      # Global styles
│   ├── components/          # React components
│   │   ├── ui/             # shadcn/ui components
│   │   ├── map-view.tsx     # Map component
│   │   └── ...
│   ├── lib/                 # Utility functions
│   ├── hooks/               # React hooks
│   ├── types/               # TypeScript types
│   └── package.json         # Node dependencies
│
├── docker-compose.yml      # Docker configuration
├── .env.example            # Environment variables template
└── README.md               # This file
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection URL | `postgresql+asyncpg://mutual_aid:mutual_aid_pass@localhost:5432/mutual_aid` |
| `SECRET_KEY` | JWT secret key | `your-secret-key-change-in-production` |
| `DEBUG` | Enable debug mode | `False` |
| `FRONTEND_URL` | Frontend URL | `http://localhost:3000` |
| `UPLOAD_DIR` | File upload directory | `./uploads` |
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000` |
| `NEXT_PUBLIC_SOCKET_URL` | Socket.IO URL | `http://localhost:8000` |

### Database Setup

The application uses PostgreSQL with PostGIS extension for spatial queries. The Docker Compose file automatically:
1. Creates a PostgreSQL container with PostGIS
2. Creates the database and user
3. Initializes the PostGIS extension
4. Creates all tables
5. Seeds default categories

## Deployment

### Docker (Recommended)

```bash
# Build and start
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop
docker-compose down

# Update
docker-compose pull
docker-compose up -d --build
```

### Manual Deployment

1. **Database**: Set up PostgreSQL with PostGIS
2. **Backend**: Deploy FastAPI app with uvicorn or gunicorn
3. **Frontend**: Build and deploy Next.js app
4. **Reverse Proxy**: Configure Nginx or similar

### Production Considerations

- Use HTTPS with valid certificates
- Set `DEBUG=False`
- Use strong `SECRET_KEY`
- Configure proper CORS origins
- Set up database backups
- Monitor resource usage
- Implement rate limiting
- Use a process manager (systemd, supervisor)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests (if available)
5. Submit a pull request

## License

MIT License - Feel free to use, modify, and distribute.

## Support

For issues or questions:
- Open a GitHub issue
- Check the documentation
- Review the API endpoints

## Roadmap

### Phase 2 Features
- [ ] Smart matching suggestions
- [ ] Push notifications
- [ ] User profiles with reputation
- [ ] Resource directories
- [ ] Impact tracker

### Advanced Features
- [ ] AI assistant for post drafting
- [ ] Offline PWA support
- [ ] Analytics dashboard
- [ ] Calendar integration
- [ ] Export reports

---

**Built with ❤️ for local communities**

*Turn "I have extra tomatoes" into instant, trustworthy connections.*
