import { useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";

const API = "http://localhost:8000/api";

export default function AdminLogin() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError]       = useState("");
  const [loading, setLoading]   = useState(false);
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const res = await axios.post(`${API}/admin/login/`, { username, password });
      if (res.data.success) {
        localStorage.setItem("admin", "true");
        localStorage.setItem("adminUser", res.data.username);
        navigate("/admin/dashboard");
      } else {
        setError("Invalid credentials");
      }
    } catch (err) {
      setError(err.response?.status === 401
        ? "Invalid admin credentials"
        : "Cannot connect to server. Is backend running on port 8000?");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      minHeight: "100vh",
      background: "linear-gradient(135deg, #0f172a 0%, #1e3a5f 50%, #0f172a 100%)",
      display: "flex", alignItems: "center", justifyContent: "center",
      fontFamily: "'Segoe UI', sans-serif"
    }}>
      <div style={{
        background: "rgba(255,255,255,0.05)",
        backdropFilter: "blur(20px)",
        border: "1px solid rgba(255,255,255,0.1)",
        borderRadius: "20px",
        padding: "48px",
        width: "100%",
        maxWidth: "420px",
        boxShadow: "0 25px 60px rgba(0,0,0,0.5)"
      }}>
        {/* Logo */}
        <div style={{ textAlign: "center", marginBottom: "36px" }}>
          <div style={{
            width: "60px", height: "60px",
            background: "linear-gradient(135deg, #3b82f6, #06b6d4)",
            borderRadius: "16px",
            display: "inline-flex", alignItems: "center", justifyContent: "center",
            fontSize: "28px", marginBottom: "16px",
            boxShadow: "0 8px 24px rgba(59,130,246,0.4)"
          }}>🔍</div>
          <h1 style={{ color: "#fff", fontSize: "24px", fontWeight: "700", margin: "0 0 4px" }}>
            MissingLink Admin
          </h1>
          <p style={{ color: "rgba(255,255,255,0.5)", fontSize: "14px", margin: 0 }}>
            Control Center
          </p>
        </div>

        <form onSubmit={handleLogin}>
          {/* Username */}
          <div style={{ marginBottom: "20px" }}>
            <label style={{ display: "block", color: "#93c5fd", fontSize: "13px", fontWeight: "600", marginBottom: "8px", letterSpacing: "0.05em" }}>
              USERNAME
            </label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
              placeholder="Enter username"
              style={{
                width: "100%", padding: "14px 16px",
                background: "rgba(255,255,255,0.07)",
                border: "1px solid rgba(255,255,255,0.15)",
                borderRadius: "10px",
                color: "#fff", fontSize: "15px",
                outline: "none", boxSizing: "border-box",
                transition: "border-color 0.2s"
              }}
              onFocus={e => e.target.style.borderColor = "#3b82f6"}
              onBlur={e => e.target.style.borderColor = "rgba(255,255,255,0.15)"}
            />
          </div>

          {/* Password */}
          <div style={{ marginBottom: "28px" }}>
            <label style={{ display: "block", color: "#93c5fd", fontSize: "13px", fontWeight: "600", marginBottom: "8px", letterSpacing: "0.05em" }}>
              PASSWORD
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              placeholder="Enter password"
              style={{
                width: "100%", padding: "14px 16px",
                background: "rgba(255,255,255,0.07)",
                border: "1px solid rgba(255,255,255,0.15)",
                borderRadius: "10px",
                color: "#fff", fontSize: "15px",
                outline: "none", boxSizing: "border-box"
              }}
              onFocus={e => e.target.style.borderColor = "#3b82f6"}
              onBlur={e => e.target.style.borderColor = "rgba(255,255,255,0.15)"}
            />
          </div>

          {error && (
            <div style={{
              background: "rgba(239,68,68,0.15)",
              border: "1px solid rgba(239,68,68,0.4)",
              borderRadius: "10px",
              padding: "12px 16px",
              color: "#fca5a5",
              fontSize: "14px",
              marginBottom: "20px",
              textAlign: "center"
            }}>
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            style={{
              width: "100%", padding: "14px",
              background: loading
                ? "rgba(59,130,246,0.4)"
                : "linear-gradient(135deg, #3b82f6, #06b6d4)",
              border: "none", borderRadius: "10px",
              color: "#fff", fontSize: "16px", fontWeight: "700",
              cursor: loading ? "not-allowed" : "pointer",
              boxShadow: loading ? "none" : "0 8px 24px rgba(59,130,246,0.35)",
              transition: "all 0.2s"
            }}
          >
            {loading ? "Logging in..." : "Login to Admin Panel"}
          </button>

          <p style={{ color: "rgba(255,255,255,0.35)", fontSize: "13px", textAlign: "center", marginTop: "20px" }}>
            Use your Django superuser credentials
          </p>
        </form>
      </div>
    </div>
  );
}