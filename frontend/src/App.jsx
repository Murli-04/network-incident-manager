import { useEffect, useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [alerts, setAlerts] = useState([]);
  const [summary, setSummary] = useState(null);
  const [severityFilter, setSeverityFilter] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [selectedAlertId, setSelectedAlertId] = useState(null);
  const [comments, setComments] = useState([]);
  const [newComment, setNewComment] = useState("");

  // Load alerts and analytics when user is logged in or filter changes.
  useEffect(() => {
    if (token) {
      loadData();
    }
  }, [token, severityFilter, statusFilter]);

  // Connect to backend WebSocket for real-time updates.
  useEffect(() => {
    if (!token) return;

    const socket = new WebSocket("ws://127.0.0.1:8000/ws");

    socket.onmessage = () => {
      loadData();
    };

    return () => socket.close();
  }, [token, severityFilter, statusFilter]);

  async function loadData() {
    const headers = { Authorization: `Bearer ${token}` };

    // Build filter query only for selected filters.
    const params = new URLSearchParams();
    if (severityFilter) params.append("severity", severityFilter);
    if (statusFilter) params.append("status", statusFilter);

    const alertsResponse = await fetch(`${API_URL}/alerts?${params}`, {
      headers,
    });
    if (alertsResponse.ok) {
      setAlerts(await alertsResponse.json());
    }

    const summaryResponse = await fetch(`${API_URL}/analytics/summary`, {
      headers,
    });
    if (summaryResponse.ok) {
      setSummary(await summaryResponse.json());
    }
  }

  // Assign or resolve one alert, then refresh dashboard.
  async function updateAlert(alertId, action) {
    await fetch(`${API_URL}/alerts/${alertId}/${action}`, {
      method: "PATCH",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
    loadData();
  }

  // Open or close comments for one alert.
  async function toggleComments(alertId) {
    if (selectedAlertId === alertId) {
      setSelectedAlertId(null);
      setComments([]);
      return;
    }
    setSelectedAlertId(alertId);
    await loadComments(alertId);
  }

  async function loadComments(alertId) {
    const response = await fetch(`${API_URL}/alerts/${alertId}/comments`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (response.ok) {
      setComments(await response.json());
    }
  }

  async function addComment(alertId) {
    if (!newComment.trim()) return;

    await fetch(`${API_URL}/alerts/${alertId}/comments`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ message: newComment }),
    });

    setNewComment("");
    await loadComments(alertId);
  }

  async function handleLogin(e) {
    e.preventDefault();
    setError("");

    const formData = new URLSearchParams();
    formData.append("username", email);
    formData.append("password", password);

    const response = await fetch(`${API_URL}/login`, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: formData,
    });

    if (!response.ok) {
      setError("Wrong email or password");
      return;
    }

    const data = await response.json();
    localStorage.setItem("token", data.access_token);
    setToken(data.access_token);
  }

  function handleLogout() {
    localStorage.removeItem("token");
    setToken(null);
  }

  if (!token) {
    return (
      <div className="login-page">
        <form className="login-box" onSubmit={handleLogin}>
          <h1>Network Incident Manager</h1>
          <p>Login to see network alerts</p>
          <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          {error && <p className="error">{error}</p>}
          <button type="submit">Login</button>
        </form>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <header>
        <h1>Network Incident Manager</h1>
        <button onClick={handleLogout}>Logout</button>
      </header>

      {summary && (
        <div className="cards">
          <div className="card">Total: {summary.total_alerts}</div>
          <div className="card">Open: {summary.open}</div>
          <div className="card">Assigned: {summary.assigned}</div>
          <div className="card">Resolved: {summary.resolved}</div>
          <div className="card">
            Mean resolve: {summary.mean_time_to_resolve_minutes} min
          </div>
        </div>
      )}

      <h2>Alerts</h2>

      <div className="filters">
        <select
          value={severityFilter}
          onChange={(e) => setSeverityFilter(e.target.value)}
        >
          <option value="">All severities</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>

        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          <option value="">All statuses</option>
          <option value="open">Open</option>
          <option value="assigned">Assigned</option>
          <option value="resolved">Resolved</option>
        </select>
      </div>

      {alerts.length === 0 && <p>No alerts found.</p>}
      {alerts.map((alert) => (
        <div key={alert.id} className="alert-box">
          <div className="alert-row">
            <div>
              <strong>{alert.title}</strong>
              <p>{alert.description}</p>
            </div>
            <span className={`badge ${alert.severity}`}>{alert.severity}</span>
            <span className="badge status">{alert.status}</span>
            <div className="actions">
              {alert.status === "open" && (
                <button onClick={() => updateAlert(alert.id, "assign")}>
                  Assign to me
                </button>
              )}
              {alert.status !== "resolved" && (
                <button onClick={() => updateAlert(alert.id, "resolve")}>
                  Resolve
                </button>
              )}
              <button onClick={() => toggleComments(alert.id)}>
                Comments
              </button>
            </div>
          </div>

          {selectedAlertId === alert.id && (
            <div className="comments">
              {comments.length === 0 && <p>No comments yet.</p>}
              {comments.map((comment) => (
                <p key={comment.id} className="comment">
                  {comment.message}
                </p>
              ))}
              <div className="comment-form">
                <input
                  type="text"
                  placeholder="Write a comment"
                  value={newComment}
                  onChange={(e) => setNewComment(e.target.value)}
                />
                <button onClick={() => addComment(alert.id)}>Add</button>
              </div>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

export default App;