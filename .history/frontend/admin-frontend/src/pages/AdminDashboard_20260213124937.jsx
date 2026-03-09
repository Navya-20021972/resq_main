import { useEffect, useState } from "react";
import axios from "axios";

const API = "http://localhost:8000/api";

export default function AdminDashboard() {
  const [missing, setMissing] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Auth check
  useEffect(() => {
    if (!localStorage.getItem("admin")) {
      window.location.href = "/admin/login";
    }
  }, []);

  // Fetch dashboard stats
  useEffect(() => {
    axios
      .get(`${API}/admin/dashboard-stats/`)
      .then((res) => {
        setStats(res.data.stats);
        setMissing(res.data.recent_reports);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setError("Failed to load data");
        setLoading(false);
      });
  }, []);

  const handleLogout = () => {
    localStorage.removeItem("admin");
    window.location.href = "/admin/login";
  };

  if (loading) return (
    <div style={{ padding: "20px" }}>
      <p>Loading dashboard...</p>
    </div>
  );

  return (
    <div style={{ padding: "20px", fontFamily: "Arial, sans-serif" }}>
      {/* Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "20px" }}>
        <h1>Admin Dashboard</h1>
        <div>
          <span style={{ marginRight: "15px", color: "#666" }}>
            Welcome, {localStorage.getItem("adminUser") || "Admin"}
          </span>
          <button
            onClick={handleLogout}
            style={{ padding: "8px 16px", background: "#dc3545", color: "white", border: "none", borderRadius: "4px", cursor: "pointer" }}
          >
            Logout
          </button>
        </div>
      </div>

      {/* Stats Cards */}
      {stats && (
        <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: "15px", marginBottom: "30px" }}>
          {[
            { label: "Total Reports", value: stats.total_reports, color: "#007bff" },
            { label: "Pending",       value: stats.pending,       color: "#ffc107" },
            { label: "Processing",    value: stats.processing,    color: "#6f42c1" },
            { label: "Found",         value: stats.found,         color: "#28a745" },
          ].map(({ label, value, color }) => (
            <div key={label} style={{
              background: color, color: "white", padding: "20px",
              borderRadius: "8px", textAlign: "center"
            }}>
              <div style={{ fontSize: "36px", fontWeight: "bold" }}>{value}</div>
              <div style={{ fontSize: "14px", marginTop: "5px" }}>{label}</div>
            </div>
          ))}
        </div>
      )}

      {/* Missing Persons Table */}
      <h2>Recent Reports</h2>
      {error && <p style={{ color: "red" }}>{error}</p>}

      {missing.length === 0 ? (
        <p style={{ color: "#666" }}>No records found</p>
      ) : (
        <table style={{ width: "100%", borderCollapse: "collapse", marginTop: "10px" }}>
          <thead>
            <tr style={{ background: "#f8f9fa" }}>
              {["Photo", "Reference ID", "Name", "Department", "Status", "Date"].map(h => (
                <th key={h} style={{ padding: "10px", textAlign: "left", borderBottom: "2px solid #dee2e6" }}>
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {missing.map((m) => (
              <tr key={m.reference_id} style={{ borderBottom: "1px solid #dee2e6" }}>
                <td style={{ padding: "10px" }}>
                  {m.photo && (
                    <img
                      src={`http://localhost:8000${m.photo}`}
                      alt={m.name}
                      style={{ width: "40px", height: "40px", borderRadius: "50%", objectFit: "cover" }}
                    />
                  )}
                </td>
                <td style={{ padding: "10px", fontFamily: "monospace", color: "#007bff" }}>
                  {m.reference_id}
                </td>
                <td style={{ padding: "10px", fontWeight: "bold" }}>{m.name}</td>
                <td style={{ padding: "10px", color: "#666" }}>{m.department || "Outsider"}</td>
                <td style={{ padding: "10px" }}>
                  <span style={{
                    padding: "3px 10px", borderRadius: "12px", fontSize: "12px", fontWeight: "bold",
                    background: m.status === "found" ? "#d4edda" : m.status === "processing" ? "#cce5ff" : "#fff3cd",
                    color: m.status === "found" ? "#155724" : m.status === "processing" ? "#004085" : "#856404",
                  }}>
                    {m.status}
                  </span>
                </td>
                <td style={{ padding: "10px", color: "#666", fontSize: "13px" }}>
                  {new Date(m.created_at).toLocaleDateString()}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}