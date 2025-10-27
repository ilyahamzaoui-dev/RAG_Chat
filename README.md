# Chat Sessions API

A production-ready FastAPI application for managing chat sessions with API key authentication, rate limiting, centralized logging, and global error handling.

## Features

- **Async Database Operations** - Full async/await support for optimal performance
- **API Key Authentication** - Secure access using API keys from environment variables
- **Rate Limiting** - Protect APIs from abuse using Redis-backed rate limiting
- **Health Check Endpoints** - Monitor API and database status
- **Pagination Support** - Efficiently retrieve paginated results for sessions and messages
- **Centralized Logging** - Structured logging for all requests and responses
- **Global Error Handling** - Graceful error handling with detailed error messages
- **Secure CORS Configuration** - Configurable CORS with allowed origins
- **Service Layer Architecture** - Clean separation of business logic
- **Unit Tests** - Comprehensive test coverage for services
- **Swagger/OpenAPI Documentation** - Auto-generated API documentation
- **Dockerized** - Easy local setup with Docker Compose
- **Database Sessions** - Manage chat sessions with user isolation
- **Message Management** - Save and retrieve messages within sessions

## Quick Start

### Prerequisites

- Docker
- Docker Compose

### 1. Configuration

Create a `.env` file in the root directory:

```env
API_KEY=your_secret_api_key_here
```

### 2. Launch

```bash
docker compose up --build
```

The API will be available at `http://localhost:8000`

### 3. API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### 4. Health Checks

- Basic health: `http://localhost:8000/health`
- Database health: `http://localhost:8000/health/db`

### 5. Running Tests

```bash
pytest
```

## API Endpoints

**Note:** All endpoints except health checks require API key authentication via `X-API-Key` header.

### Health Checks

- `GET /health` - Basic API health check (no auth required)
- `GET /health/db` - Database connectivity check (no auth required)

### Sessions

- `POST /api/v1/sessions` - Create a new chat session
- `GET /api/v1/sessions?skip=0&limit=100` - List sessions (with pagination)
- `GET /api/v1/sessions/{session_id}?skip=0&limit=100` - Get a session with message history (with pagination)
- `PATCH /api/v1/sessions/{session_id}` - Update session (rename or toggle favorite)
- `DELETE /api/v1/sessions/{session_id}` - Delete a session and all its messages

### Messages

- `POST /api/v1/sessions/{session_id}/messages` - Add a message to a session
- `GET /api/v1/sessions/{session_id}/messages?skip=0&limit=100` - Get messages (with pagination)

## Example Usage

### Create a Session

```bash
curl -X POST "http://localhost:8000/api/v1/sessions" \
  -H "X-API-Key: your_secret_api_key_here" \
  -H "Content-Type: application/json" \
  -d '{"name": "My Chat Session"}'
```

### Create a Message

```bash
curl -X POST "http://localhost:8000/api/v1/sessions/1/messages" \
  -H "X-API-Key: your_secret_api_key_here" \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "user",
    "content": "Hello, world!",
    "context": null
  }'
```

### Get Session with Messages

```bash
curl -X GET "http://localhost:8000/api/v1/sessions/1" \
  -H "X-API-Key: your_secret_api_key_here"
```

## Architecture

### Service Layer (Async)

- **SessionService** - Manages session operations with async database access
- **MessageService** - Handles message operations with async database access
- Services include business logic, authentication checks, and logging
- All operations are async for optimal performance

### Security

- API key authentication via `X-API-Key` header
- Rate limiting: 10 requests/minute for sessions, 20 requests/minute for messages
- User isolation - users can only access their own sessions
- Environment-based configuration

### Logging

Structured logging includes:
- Request/response logging with timing
- Error logging with stack traces
- User activity tracking
- Service initialization tracking

### Error Handling

- Global exception handler for unhandled errors
- Custom exceptions for business logic errors
- Detailed error responses
- Centralized error logging

## Development

### Run locally without Docker

```bash
# Install dependencies
pip install -r requirements.txt

# Start PostgreSQL and Redis
# (ensure they're running on localhost)

# Set environment variables
export API_KEY=your_secret_api_key_here

# Run the application
uvicorn app.main:app --reload
```

## CORS Configuration

The API is configured with secure CORS defaults. To add your frontend domain, edit `app/main.py`:

```python
allow_origins=[
    "http://localhost:3000",  # React default
    "http://localhost:8080",  # Vue default
    "https://yourdomain.com"   # Your production domain
]
```

## Pagination

All list endpoints support pagination:
- `skip` - Number of items to skip (default: 0)
- `limit` - Maximum items to return (default: 100, max: 1000)

Example:
```bash
GET /api/v1/sessions?skip=0&limit=50
GET /api/v1/sessions/1/messages?skip=20&limit=30
```

## Rate Limiting

- **Global rate limiter settings available: GLOBAL_RATE_LIMIT=100,60. 100 requests/minute 

## License

MIT