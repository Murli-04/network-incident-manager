# Network Incident Manager

A real-time, full-stack platform for monitoring network alerts and managing
incidents, modelled on the internal tools used by telecom network operations
and R&D teams.

A simulator generates network alerts (severity, site/cell, type) that stream
into a React dashboard in real time via WebSockets. Engineers log in with JWT
authentication, see the live alert feed, filter by severity/site/status,
assign alerts, add comments and resolve them, with role-based access
(engineer vs admin) and SLA timers. An analytics page shows
mean-time-to-resolve, alerts by severity/site and SLA breach rate.

## Tech stack

- **Frontend:** React, WebSockets
- **Backend:** FastAPI (Python), REST APIs, JWT auth
- **Database:** PostgreSQL
- **Testing/CI:** pytest, Vitest, GitHub Actions
- **DevOps:** Docker Compose

## Status

Work in progress.