# Network Incident Manager

[![CI](https://github.com/Murli-04/network-incident-manager/actions/workflows/ci.yml/badge.svg)](https://github.com/Murli-04/network-incident-manager/actions/workflows/ci.yml)

A real-time full-stack web application for monitoring network alerts and managing incidents. I built this project to understand how internal tools used by telecom network operations and R&D teams can work.

The system receives alerts from a simulator, shows them live on a dashboard, and allows an engineer to assign, comment on, filter, and resolve alerts.

![Dashboard](docs/dashboard.png)

## Features

- User registration and login with JWT authentication
- Password hashing with bcrypt
- Create and list network sites
- Create and list network alerts
- Assign alerts to the logged-in engineer
- Resolve alerts and store resolved time
- Add and view comments on alerts
- Filter alerts by severity and status
- Analytics summary with total, open, assigned, and resolved alerts
- Mean time to resolve calculation
- Real-time dashboard updates using WebSockets
- Alert simulator that creates random network alerts every 5 seconds
- Backend tests with pytest
- GitHub Actions CI
- Docker Compose setup with PostgreSQL

## Tech Stack

### Frontend

- React
- Vite
- CSS

### Backend

- Python
- FastAPI
- SQLAlchemy
- Pydantic
- JWT authentication
- WebSockets

### Database

- PostgreSQL when running with Docker
- SQLite for local development and tests

### Tools

- Docker and Docker Compose
- pytest
- GitHub Actions

## How It Works

```text
Alert Simulator
      |
      | HTTP request
      v
FastAPI Backend ---- PostgreSQL Database
      |
      | WebSocket message
      v
React Dashboard
```

1. The simulator sends a new alert to the backend.
2. The backend saves the alert in the database.
3. The backend sends a WebSocket message to connected dashboards.
4. The React dashboard reloads alerts and analytics automatically.
5. An engineer can assign, comment on, or resolve the alert.

## Run With Docker

This is the easiest way to run the full project.

### 1. Clone the repository

```bash
git clone https://github.com/Murli-04/network-incident-manager.git
cd network-incident-manager
```

### 2. Optional: create environment file

```bash
cp .env.example .env
```

Then change `SECRET_KEY` in `.env` to a long random value. If this step is skipped, a development fallback secret is used.

### 3. Start the project

```bash
docker compose up --build
```

Open:

- Frontend: http://localhost:5173
- Backend API docs: http://127.0.0.1:8000/docs

### 4. First-time setup

The PostgreSQL database starts empty, so first create a user and a site from the API docs page:

1. Use `POST /register` to create a user.
2. Click **Authorize** and login with the same email and password.
3. Use `POST /sites` to create a site, for example Karlskrona Site 1.
4. Open the frontend and login with the registered user.

### 5. Run the simulator

The simulator uses the test user `murli@example.com` and site ID `1`. Register that user and create the first site before running it.

Install the requests package if needed:

```bash
pip install requests
```

Then run:

```bash
python simulator/simulator.py
```

A new random alert is created every 5 seconds and appears on the dashboard without refreshing the page. Press `Ctrl+C` to stop the simulator.

## Run Without Docker

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

On Linux or macOS, activate the virtual environment with:

```bash
source venv/bin/activate
```

### Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

## Run Tests

```bash
cd backend
pytest -v
```

The tests check the home route, health route, protected alerts route, registration, and login.

## Main API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/register` | Register a new user |
| POST | `/login` | Login and get JWT token |
| POST | `/sites` | Create a network site |
| GET | `/sites` | List network sites |
| POST | `/alerts` | Create an alert |
| GET | `/alerts` | List alerts with optional filters |
| PATCH | `/alerts/{alert_id}/assign` | Assign alert to current user |
| PATCH | `/alerts/{alert_id}/resolve` | Resolve an alert |
| POST | `/alerts/{alert_id}/comments` | Add a comment |
| GET | `/alerts/{alert_id}/comments` | List comments |
| GET | `/analytics/summary` | Get analytics summary |
| WebSocket | `/ws` | Receive real-time update messages |

## Project Structure

```text
network-incident-manager/
  backend/
    main.py
    auth.py
    database.py
    models.py
    schemas.py
    tests/
    Dockerfile
  frontend/
    src/
      App.jsx
      App.css
    Dockerfile
  simulator/
    simulator.py
  docs/
    dashboard.png
  docker-compose.yml
  .env.example
```

## What I Learned

- Building REST APIs with FastAPI
- Designing database tables with SQLAlchemy
- Using schemas to control data coming into and going out of an API
- Implementing JWT login and protected routes
- Connecting a React frontend to a backend API
- Using WebSockets for real-time updates
- Writing backend tests with pytest
- Running tests automatically with GitHub Actions
- Running frontend, backend, and PostgreSQL together with Docker Compose
- Keeping secrets and local database files out of Git

## Future Improvements

- Role-based access for admin and engineer users
- SLA timers and breach warnings
- Pagination for large alert lists
- More frontend and backend tests
- Deployment to a cloud server
