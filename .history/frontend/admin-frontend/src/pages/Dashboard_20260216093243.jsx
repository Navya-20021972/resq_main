import { useEffect, useState } from "react";
import axios from "axios";

const API = "http://localhost:8000/api";

const Card = ({ label, value, color, icon }) => (
  <div style={{
    background: `linear-gradient(135deg, ${color[0]}, ${color[1]})`,
    borderRadius: "16px", padding: "24px",
    boxShadow: `0 8px 24px ${color[2]}`,
    display: "flex", alignItems: "center", gap: "16px"
  }}>
    <div style={{
      fontSize: "32px", background: "rgba(255,255,255,0.2)",
      borderRadius: "12px", width: "56px", height: "56px",
      display: "flex", alignItems: "center", justifyContent: "center"
    }}>{icon}</div>
    <div>
      <p style={{ color: "rgba(255,255,255,0.75)", fontSize: "13px", margin: "0 0 4px", fontWeight: "600" }}>{label}</p>
      <p style={{ color: "#fff", fontSize: "32px", fontWeight: "800", margin: 0, lineHeight: 1 }}>{value ?? "—"}</p>
    </div>
  </div>
);

const StatusBadge = ({ status }) => {
  const colors = {
    pending:    { bg: "rgba(234,179,8,0.15)",   color: "#fbbf24", border: "rgba(234,179,8,0.3)"    },
    processing: { bg: "rgba(59,130,246,0.15)",  color: "#60a5fa", border: "rgba(59,130,246,0.3)"   },
    completed:  { bg: "rgba(34,197,94,0.15)",   color: "#4ade80", border: "rgba(34,197,94,0.3)"    },
    found:      { bg: "rgba(16,185,129,0.15)",  color: "#34d399", border: "rgba(16,185,129,0.3)"   },
  };
  const s = colors[status] || colors.pending;
  return (
    <span style={{
      padding: "3px 12px", borderRadius: "20px", fontSize: "12px", fontWeight: "700",
      background: s.bg, color: s.color, border: `1px solid ${s.border}`
    }}>{status}</span>
  );
};

export default function Dashboard() {
  const [stats, setStats]     = useState(null);
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError]     = useState(null);

  useEffect(() => {
    axios.get(`${API}/admin/dashboard-stats/`)
      .then(res => {
        setStats(res.data.stats);
        setReports(res.data.recent_reports || []);
      })
      .catch(() => setError("Failed to load. Is the backend running?"))
      .finally(() => setLoading(false));
  }, []);

  const base = {
    minHeight: "100vh",
    background: "#0f172a",
    padding: "32px",
    fontFamily: "'Segoe UI', sans-serif",
    color: "#fff"
  };

  if (loading) return (
    <div style={{ ...base, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ textAlign: "center" }}>
        <div style={{ fontSize: "40px", marginBottom: "16px" }}>⏳</div>
        <p style={{ color: "rgba(255,255,255,0.5)" }}>Loading dashboard...</p>
      </div>
    </div>
  );

  if (error) return (
    <div style={{ ...base, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{
        background: "rgba(239,68,68,0.1)", border: "1px solid rgba(239,68,68,0.3)",
        borderRadius: "16px", padding: "32px", textAlign: "center"
      }}>
        <p style={{ fontSize: "40px", margin: "0 0 12px" }}>⚠️</p>
        <p style={{ color: "#f87171" }}>{error}</p>
      </div>
    </div>
  );

  return (
    <div style={base}>
      {/* Header */}
      <div style={{ marginBottom: "32px" }}>
        <h1 style={{ fontSize: "28px", fontWeight: "800", margin: "0 0 4px" }}>Dashboard</h1>
        <p style={{ color: "rgba(255,255,255,0.4)", margin: 0, fontSize: "14px" }}>
          Overview of all missing person reports
        </p>
      </div>

      {/* Stat Cards */}
      {stats && (
        <div style={{
          display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
          gap: "16px", marginBottom: "32px"
        }}>
          <Card label="Total Reports" value={stats.total_reports} icon="📋"
            color={["#1d4ed8","#1e40af","rgba(29,78,216,0.3)"]} />
          <Card label="Pending"       value={stats.pending}       icon="⏳"
            color={["#d97706","#b45309","rgba(217,119,6,0.3)"]} />
          <Card label="Processing"    value={stats.processing}    icon="🔄"
            color={["#7c3aed","#6d28d9","rgba(124,58,237,0.3)"]} />
          <Card label="Found"         value={stats.found}         icon="✅"
            color={["#059669","#047857","rgba(5,150,105,0.3)"]} />
        </div>
      )}

      {/* Secondary Stats */}
      {stats && (
        <div style={{
          display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
          gap: "12px", marginBottom: "32px"
        }}>
          {[
            { label: "Students in DB", value: stats.total_students, icon: "👥" },
            { label: "CCTV Videos",    value: stats.total_videos,   icon: "📹" },
            { label: "Completed",      value: stats.completed,      icon: "🏁" },
          ].map(({ label, value, icon }) => (
            <div key={label} style={{
              background: "rgba(255,255,255,0.05)",
              border: "1px solid rgba(255,255,255,0.08)",
              borderRadius: "12px", padding: "18px",
              display: "flex", alignItems: "center", gap: "12px"
            }}>
              <span style={{ fontSize: "24px" }}>{icon}</span>
              <div>
                <p style={{ color: "rgba(255,255,255,0.5)", fontSize: "12px", margin: "0 0 2px" }}>{label}</p>
                <p style={{ color: "#fff", fontSize: "22px", fontWeight: "700", margin: 0 }}>{value ?? "—"}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Recent Reports Table */}
      <div style={{
        background: "rgba(255,255,255,0.03)",
        border: "1px solid rgba(255,255,255,0.08)",
        borderRadius: "16px", overflow: "hidden"
      }}>
        <div style={{
          padding: "20px 24px",
          borderBottom: "1px solid rgba(255,255,255,0.07)",
          display: "flex", justifyContent: "space-between", alignItems: "center"
        }}>
          <h2 style={{ margin: 0, fontSize: "18px", fontWeight: "700" }}>Recent Reports</h2>
          <span style={{ color: "rgba(255,255,255,0.4)", fontSize: "13px" }}>
            {reports.length} record{reports.length !== 1 && "s"}
          </span>
        </div>

        {reports.length === 0 ? (
          <div style={{ padding: "48px", textAlign: "center" }}>
            <p style={{ fontSize: "36px", margin: "0 0 12px" }}>📭</p>
            <p style={{ color: "rgba(255,255,255,0.3)" }}>No reports yet</p>
          </div>
        ) : (
          <div style={{ overflowX: "auto" }}>
            <table style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr style={{ background: "rgba(255,255,255,0.03)" }}>
                  {["Photo","Reference ID","Name","Department","Status","Date"].map(h => (
                    <th key={h} style={{
                      padding: "12px 16px", textAlign: "left",
                      color: "rgba(255,255,255,0.4)", fontSize: "12px",
                      fontWeight: "600", letterSpacing: "0.08em",
                      borderBottom: "1px solid rgba(255,255,255,0.07)"
                    }}>{h.toUpperCase()}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {reports.map((m, i) => (
                  <tr key={m.reference_id || i} style={{
                    borderBottom: "1px solid rgba(255,255,255,0.05)",
                    transition: "background 0.15s"
                  }}
                    onMouseEnter={e => e.currentTarget.style.background = "rgba(255,255,255,0.03)"}
                    onMouseLeave={e => e.currentTarget.style.background = "transparent"}
                  >
                    <td style={{ padding: "14px 16px" }}>
                      {m.photo ? (
                        <img src={`http://localhost:8000${m.photo}`} alt={m.name}
                          style={{ width: "36px", height: "36px", borderRadius: "50%", objectFit: "cover", border: "2px solid rgba(59,130,246,0.4)" }} />
                      ) : (
                        <div style={{
                          width: "36px", height: "36px", borderRadius: "50%",
                          background: "rgba(59,130,246,0.2)",
                          display: "flex", alignItems: "center", justifyContent: "center",
                          color: "#60a5fa", fontSize: "16px"
                        }}>👤</div>
                      )}
                    </td>
                    <td style={{ padding: "14px 16px" }}>
                      <span style={{ fontFamily: "monospace", color: "#60a5fa", fontSize: "13px", fontWeight: "600" }}>
                        {m.reference_id}
                      </span>
                    </td>
                    <td style={{ padding: "14px 16px", color: "#fff", fontWeight: "600" }}>{m.name}</td>
                    <td style={{ padding: "14px 16px", color: "rgba(255,255,255,0.5)", fontSize: "14px" }}>
                      {m.department || <span style={{ color: "#f97316" }}>Outsider</span>}
                    </td>
                    <td style={{ padding: "14px 16px" }}><StatusBadge status={m.status} /></td>
                    <td style={{ padding: "14px 16px", color: "rgba(255,255,255,0.4)", fontSize: "13px" }}>
                      {new Date(m.created_at || m.submitted_at).toLocaleDateString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}