from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.security import OAuth2PasswordRequestForm
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from datetime import datetime
import models
import schemas
from fastapi.middleware.cors import CORSMiddleware
from auth import (
    ALGORITHM,
    SECRET_KEY,
    create_access_token,
    hash_password,
    oauth2_scheme,
    verify_password,
)
from database import engine, get_db

# Create database tables if they do not exist yet.
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Network Incident Manager")

# Allow the React frontend to call this API from the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Keep list of connected dashboard browsers for real-time updates.
connected_clients = []


async def broadcast(message: str):
    # Send message to all connected dashboards.
    for client in connected_clients:
        try:
            await client.send_text(message)
        except Exception:
            pass


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            # Keep connection open. We only send messages, not receive.
            await websocket.receive_text()
    except WebSocketDisconnect:
        connected_clients.remove(websocket)


@app.get("/")
def home():
    return {"message": "Network Incident Manager API is running"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


# Guard function. It checks the JWT token and returns the logged-in user.
# If token is missing or wrong, it stops the request with 401 error.
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(models.User).filter(models.User.email == email).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    return user


# ---- Site APIs ----

@app.post("/sites", response_model=schemas.SiteOut)
def create_site(
    site: schemas.SiteCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    new_site = models.Site(
        name=site.name,
        city=site.city,
        technology=site.technology,
    )
    db.add(new_site)
    db.commit()
    db.refresh(new_site)
    return new_site


@app.get("/sites", response_model=list[schemas.SiteOut])
def list_sites(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return db.query(models.Site).all()


# ---- Alert APIs ----

@app.post("/alerts", response_model=schemas.AlertOut)
async def create_alert(
    alert: schemas.AlertCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    new_alert = models.Alert(
        title=alert.title,
        description=alert.description,
        severity=alert.severity,
        site_id=alert.site_id,
    )
    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)

    # Tell all dashboards that a new alert came.
    await broadcast("new_alert")
    return new_alert


@app.get("/alerts", response_model=list[schemas.AlertOut])
def list_alerts(
    severity: str | None = None,
    status: str | None = None,
    site_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # Start with all alerts, then add filters only if user gave them.
    query = db.query(models.Alert)

    if severity:
        query = query.filter(models.Alert.severity == severity)
    if status:
        query = query.filter(models.Alert.status == status)
    if site_id:
        query = query.filter(models.Alert.site_id == site_id)

    # Newest alerts first, like a live feed.
    return query.order_by(models.Alert.created_at.desc()).all()


@app.patch("/alerts/{alert_id}/assign", response_model=schemas.AlertOut)
async def assign_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    alert = db.query(models.Alert).filter(models.Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    alert.assigned_to = current_user.id
    alert.status = "assigned"
    db.commit()
    db.refresh(alert)
    await broadcast("alert_updated")
    return alert


@app.patch("/alerts/{alert_id}/resolve", response_model=schemas.AlertOut)
async def resolve_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    alert = db.query(models.Alert).filter(models.Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    alert.status = "resolved"
    alert.resolved_at = datetime.utcnow()
    db.commit()
    db.refresh(alert)
    await broadcast("alert_updated")
    return alert


@app.post("/alerts/{alert_id}/comments", response_model=schemas.CommentOut)
def add_comment(
    alert_id: int,
    comment: schemas.CommentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    alert = db.query(models.Alert).filter(models.Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    new_comment = models.Comment(
        alert_id=alert_id,
        user_id=current_user.id,
        message=comment.message,
    )
    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)
    return new_comment


@app.get("/alerts/{alert_id}/comments", response_model=list[schemas.CommentOut])
def list_comments(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return (
        db.query(models.Comment)
        .filter(models.Comment.alert_id == alert_id)
        .order_by(models.Comment.created_at)
        .all()
    )


@app.get("/analytics/summary")
def analytics_summary(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    alerts = db.query(models.Alert).all()

    total = len(alerts)
    open_count = len([a for a in alerts if a.status == "open"])
    assigned_count = len([a for a in alerts if a.status == "assigned"])
    resolved_alerts = [a for a in alerts if a.status == "resolved"]

    # Count alerts for each severity level.
    by_severity = {}
    for alert in alerts:
        by_severity[alert.severity] = by_severity.get(alert.severity, 0) + 1

    # Mean time to resolve, in minutes.
    if resolved_alerts:
        total_minutes = 0
        for alert in resolved_alerts:
            diff = alert.resolved_at - alert.created_at
            total_minutes += diff.total_seconds() / 60
        mean_resolve_minutes = round(total_minutes / len(resolved_alerts), 2)
    else:
        mean_resolve_minutes = 0

    return {
        "total_alerts": total,
        "open": open_count,
        "assigned": assigned_count,
        "resolved": len(resolved_alerts),
        "by_severity": by_severity,
        "mean_time_to_resolve_minutes": mean_resolve_minutes,
    }


# ---- Auth APIs ----

@app.post("/register", response_model=schemas.UserOut)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Check if email is already registered.
    existing_user = db.query(models.User).filter(
        models.User.email == user.email
    ).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = models.User(
        name=user.name,
        email=user.email,
        password_hash=hash_password(user.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post("/login", response_model=schemas.Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    # In OAuth2 form, "username" field is used for email.
    user = db.query(models.User).filter(
        models.User.email == form_data.username
    ).first()

    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Wrong email or password")

    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}