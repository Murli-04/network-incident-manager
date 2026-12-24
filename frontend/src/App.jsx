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

  // Load alerts and analytics when user is logged in.
  useEffect(() => {
    if (token) {
      loadData();
    }
  }, [token]);

  async function loadData() {
    const headers = { Authorization: `Bearer ${token}` };

    const alertsResponse = await fetch(`${API_URL}/alerts`, { headers });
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
      {alerts.length === 0 && <p>No alerts yet.</p>}
      {alerts.map((alert) => (
        <div key={alert.id} className="alert-row">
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
          </div>
        </div>
      ))}
    </div>
  );
}

export default App;