import { useState } from "react";

const API = "http://localhost:8000/api";

export default function App() {
  const [view, setView] = useState("submit"); // submit | details | status
  const [formData, setFormData] = useState({
    name: "", dressCode: "", department: "",
    isOutsider: false, lastSeenLocation: "", submitterEmail: "",
    photo: null, photoPreview: null
  });
  const [searchEmail, setSearchEmail]     = useState("");
  const [searchRefId, setSearchRefId]     = useState("");
  const [submittedData, setSubmittedData] = useState(null);
  const [statusData, setStatusData]       = useState(null);
  const [loading, setLoading]             = useState(false);
  const [error, setError]                 = useState("");

  // ── helpers ────────────────────────────────────────────────
  const input = (name) => ({
    name,
    value: formData[name],
    onChange: (e) => {
      const { type, checked, value } = e.target;
      if (name === "isOutsider") {
        setFormData(p => ({ ...p, isOutsider: checked, department: checked ? "" : p.department }));
      } else {
        setFormData(p => ({ ...p, [name]: type === "checkbox" ? checked : value }));
      }
    }
  });

  const handlePhoto = (e) => {
    const f = e.target.files[0];
    if (f) setFormData(p => ({ ...p, photo: f, photoPreview: URL.createObjectURL(f) }));
  };

  // ── submit report ───────────────────────────────────────────
  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true); setError("");
    const fd = new FormData();
    fd.append("name",            formData.name);
    fd.append("dressCode",       formData.dressCode);
    fd.append("department",      formData.department);
    fd.append("isOutsider",      formData.isOutsider ? "true" : "false");
    fd.append("lastSeenLocation",formData.lastSeenLocation);
    fd.append("submitterEmail",  formData.submitterEmail);
    if (formData.photo) fd.append("photo", formData.photo);

    try {
      const res  = await fetch(`${API}/submit-missing-person/`, { method: "POST", body: fd });
      const data = await res.json();
      if (res.ok) {
        setSubmittedData(data);
        setStatusData(null);
        setView("details");
      } else {
        setError(data.error || "Submission failed. Please try again.");
      }
    } catch {
      setError("Cannot connect to server. Is the backend running?");
    } finally { setLoading(false); }
  };

  // ── email search ────────────────────────────────────────────
  const handleEmailSearch = async (e) => {
    e.preventDefault();
    setLoading(true); setError("");
    try {
      const res  = await fetch(`${API}/get-reference-by-email/${encodeURIComponent(searchEmail)}/`);
      const data = await res.json();
      if (res.ok && data.references?.length > 0) {
        alert(`Your Reference IDs:\n\n${data.references.join("\n")}`);
      } else {
        alert("No submissions found for this email.");
      }
    } catch { alert("Cannot connect to backend."); }
    finally { setLoading(false); }
  };

  // ── view details by ref id ──────────────────────────────────
  const handleViewDetails = async (e) => {
    e.preventDefault();
    if (!searchRefId.trim()) { alert("Please enter a Reference ID"); return; }
    setLoading(true); setError("");
    try {
      // try both endpoints
      let res = await fetch(`${API}/reports/${encodeURIComponent(searchRefId.trim())}/`);
      if (!res.ok) res = await fetch(`${API}/check-status/${encodeURIComponent(searchRefId.trim())}/`);
      const data = await res.json();
      if (res.ok) {
        setSubmittedData(data);
        setStatusData(null);
        setView("details");
      } else {
        setError("Reference ID not found. Please check and try again.");
      }
    } catch { setError("Cannot connect to backend."); }
    finally { setLoading(false); }
  };

  // ── check status ────────────────────────────────────────────
  const handleCheckStatus = async () => {
    const refId = submittedData?.reference_id || searchRefId;
    if (!refId) return;
    setLoading(true);
    try {
      const res  = await fetch(`${API}/check-status/${encodeURIComponent(refId)}/`);
      const data = await res.json();
      if (res.ok) setStatusData(data);
      else alert("Could not fetch status.");
    } catch { alert("Cannot connect to backend."); }
    finally { setLoading(false); }
  };

  // ── styles ──────────────────────────────────────────────────
  const S = {
    page:    { minHeight:"100vh", background:"linear-gradient(135deg,#0f172a 0%,#1e3a5f 50%,#0f172a 100%)", fontFamily:"'Segoe UI',sans-serif", color:"#fff" },
    card:    { background:"rgba(255,255,255,0.05)", backdropFilter:"blur(20px)", border:"1px solid rgba(255,255,255,0.1)", borderRadius:"20px", overflow:"hidden" },
    label:   { display:"block", color:"#93c5fd", fontSize:"12px", fontWeight:"600", marginBottom:"6px", letterSpacing:"0.05em" },
    inputEl: { width:"100%", padding:"12px 14px", background:"rgba(255,255,255,0.07)", border:"1px solid rgba(255,255,255,0.15)", borderRadius:"10px", color:"#fff", fontSize:"14px", outline:"none", boxSizing:"border-box" },
    btn:     { width:"100%", padding:"14px", background:"linear-gradient(135deg,#3b82f6,#06b6d4)", border:"none", borderRadius:"12px", color:"#fff", fontWeight:"700", fontSize:"15px", cursor:"pointer" },
    btnSm:   { width:"100%", padding:"11px", background:"rgba(255,255,255,0.08)", border:"1px solid rgba(255,255,255,0.15)", borderRadius:"10px", color:"#fff", fontWeight:"600", fontSize:"13px", cursor:"pointer" },
  };

  const Field = ({ label, children }) => (
    <div style={{ marginBottom:"16px" }}>
      <label style={S.label}>{label}</label>
      {children}
    </div>
  );

  // ── SUBMIT VIEW ─────────────────────────────────────────────
  const SubmitView = () => (
    <div style={{ maxWidth:"1100px", margin:"0 auto", padding:"32px 16px", display:"grid", gridTemplateColumns:"1fr 320px", gap:"24px" }}>

      {/* Main form */}
      <div style={S.card}>
        <div style={{ background:"linear-gradient(135deg,#1d4ed8,#0e7490)", padding:"24px 32px" }}>
          <h2 style={{ margin:0, fontSize:"22px", fontWeight:"800" }}>🔍 Report Missing Person</h2>
          <p style={{ margin:"4px 0 0", color:"rgba(255,255,255,0.7)", fontSize:"14px" }}>Fill in all details to help us locate them faster</p>
        </div>

        <form onSubmit={handleSubmit} style={{ padding:"28px 32px" }}>
          {/* Photo */}
          <Field label="PHOTO *">
            <input type="file" accept="image/*" onChange={handlePhoto} required id="photo-up" style={{ display:"none" }} />
            <label htmlFor="photo-up" style={{ display:"flex", flexDirection:"column", alignItems:"center", justifyContent:"center", height:"160px", border:"2px dashed rgba(59,130,246,0.4)", borderRadius:"12px", cursor:"pointer", background:"rgba(59,130,246,0.05)", overflow:"hidden" }}>
              {formData.photoPreview
                ? <img src={formData.photoPreview} style={{ width:"100%", height:"100%", objectFit:"cover" }} alt="preview" />
                : <><span style={{ fontSize:"36px", marginBottom:"8px" }}>📷</span><span style={{ color:"#60a5fa", fontWeight:"600" }}>Click to upload photo</span><span style={{ color:"rgba(255,255,255,0.3)", fontSize:"12px", marginTop:"4px" }}>PNG, JPG up to 10MB</span></>
              }
            </label>
          </Field>

          <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:"16px" }}>
            <Field label="FULL NAME *">
              <input {...input("name")} required placeholder="Enter full name" style={S.inputEl} />
            </Field>
            <Field label={`DEPARTMENT${formData.isOutsider ? " (optional)" : " *"}`}>
              <select {...input("department")} required={!formData.isOutsider} disabled={formData.isOutsider}
                style={{ ...S.inputEl, opacity: formData.isOutsider ? 0.4 : 1 }}>
                <option value="">Select department</option>
                {["Computer Science","Electronics","Mechanical","Civil","Electrical","MBA","MCA"].map(d =>
                  <option key={d} value={d}>{d}</option>
                )}
              </select>
            </Field>
          </div>

          <Field label="DRESS DESCRIPTION *">
            <textarea {...input("dressCode")} required rows={3} placeholder="e.g. Blue shirt, black jeans, white sneakers..."
              style={{ ...S.inputEl, resize:"none" }} />
          </Field>

          <Field label="LAST SEEN LOCATION *">
            <input {...input("lastSeenLocation")} required placeholder="e.g. Main Building, Library, Cafeteria..." style={S.inputEl} />
          </Field>

          <Field label="YOUR EMAIL *">
            <input {...input("submitterEmail")} type="email" required placeholder="your.email@example.com" style={S.inputEl} />
          </Field>

          {/* Outsider checkbox */}
          <div style={{ display:"flex", alignItems:"center", gap:"10px", padding:"12px 16px", background:"rgba(255,255,255,0.04)", borderRadius:"10px", marginBottom:"20px", border:"1px solid rgba(255,255,255,0.08)" }}>
            <input type="checkbox" id="outsider" checked={formData.isOutsider}
              onChange={e => setFormData(p => ({ ...p, isOutsider: e.target.checked, department: e.target.checked ? "" : p.department }))}
              style={{ width:"18px", height:"18px", accentColor:"#3b82f6" }} />
            <label htmlFor="outsider" style={{ color:"rgba(255,255,255,0.8)", fontSize:"14px", cursor:"pointer" }}>
              This person is <strong>not a student</strong> of this institution (outsider)
            </label>
          </div>

          {error && (
            <div style={{ padding:"12px 16px", background:"rgba(239,68,68,0.1)", border:"1px solid rgba(239,68,68,0.3)", borderRadius:"10px", color:"#fca5a5", fontSize:"14px", marginBottom:"16px" }}>
              ⚠️ {error}
            </div>
          )}

          <button type="submit" disabled={loading} style={{ ...S.btn, opacity: loading ? 0.6 : 1 }}>
            {loading ? "⏳ Submitting..." : "🚀 Submit Report"}
          </button>
        </form>
      </div>

      {/* Sidebar */}
      <div style={{ display:"flex", flexDirection:"column", gap:"16px" }}>

        {/* Track by email */}
        <div style={S.card}>
          <div style={{ padding:"18px 20px", borderBottom:"1px solid rgba(255,255,255,0.07)" }}>
            <h3 style={{ margin:0, fontSize:"15px", fontWeight:"700" }}>📧 Find Your Reports</h3>
          </div>
          <form onSubmit={handleEmailSearch} style={{ padding:"18px 20px" }}>
            <Field label="YOUR EMAIL">
              <input type="email" value={searchEmail} onChange={e => setSearchEmail(e.target.value)}
                required placeholder="your.email@example.com" style={S.inputEl} />
            </Field>
            <button type="submit" disabled={loading} style={S.btnSm}>
              {loading ? "Searching..." : "Get Reference IDs"}
            </button>
          </form>
        </div>

        {/* View by reference ID */}
        <div style={S.card}>
          <div style={{ padding:"18px 20px", borderBottom:"1px solid rgba(255,255,255,0.07)" }}>
            <h3 style={{ margin:0, fontSize:"15px", fontWeight:"700" }}>🔎 View Report Details</h3>
          </div>
          <form onSubmit={handleViewDetails} style={{ padding:"18px 20px" }}>
            <Field label="REFERENCE ID">
              <input value={searchRefId} onChange={e => setSearchRefId(e.target.value)}
                required placeholder="Enter your reference ID" style={{ ...S.inputEl, fontFamily:"monospace" }} />
            </Field>
            <button type="submit" disabled={loading} style={S.btn}>
              {loading ? "Loading..." : "View Details"}
            </button>
          </form>
        </div>

        {/* Emergency */}
        <div style={{ ...S.card, background:"rgba(239,68,68,0.08)", border:"1px solid rgba(239,68,68,0.2)" }}>
          <div style={{ padding:"18px 20px" }}>
            <h3 style={{ margin:"0 0 12px", fontSize:"15px", fontWeight:"700", color:"#fca5a5" }}>🚨 Emergency Contacts</h3>
            <p style={{ margin:"0 0 6px", color:"rgba(255,255,255,0.7)", fontSize:"13px" }}>Campus Security: <strong style={{ color:"#fff" }}>+91 9876543210</strong></p>
            <p style={{ margin:"0 0 6px", color:"rgba(255,255,255,0.7)", fontSize:"13px" }}>Police: <strong style={{ color:"#fff" }}>100</strong></p>
            <p style={{ margin:0, color:"rgba(255,255,255,0.7)", fontSize:"13px" }}>Admin Office: <strong style={{ color:"#fff" }}>+91 9876543211</strong></p>
          </div>
        </div>
      </div>
    </div>
  );

  // ── DETAILS VIEW ────────────────────────────────────────────
  const DetailsView = () => {
    if (!submittedData) return null;
    const d = submittedData;
    const refId = d.reference_id || d.id || "N/A";
    const photo = d.photo;

    return (
      <div style={{ maxWidth:"720px", margin:"0 auto", padding:"32px 16px" }}>
        <div style={S.card}>
          {/* Header */}
          <div style={{ background:"linear-gradient(135deg,#059669,#0891b2)", padding:"24px 32px", display:"flex", alignItems:"center", gap:"16px" }}>
            <span style={{ fontSize:"36px" }}>✅</span>
            <div>
              <h2 style={{ margin:0, fontSize:"22px", fontWeight:"800" }}>Report Submitted!</h2>
              <p style={{ margin:"4px 0 0", color:"rgba(255,255,255,0.7)", fontSize:"14px" }}>Your case is being processed</p>
            </div>
          </div>

          <div style={{ padding:"28px 32px" }}>
            {/* Reference ID box */}
            <div style={{ background:"rgba(59,130,246,0.1)", border:"1px solid rgba(59,130,246,0.3)", borderRadius:"14px", padding:"20px 24px", marginBottom:"24px" }}>
              <p style={{ margin:"0 0 6px", color:"#93c5fd", fontSize:"12px", fontWeight:"600", letterSpacing:"0.08em" }}>YOUR REFERENCE ID</p>
              <div style={{ display:"flex", alignItems:"center", justifyContent:"space-between", gap:"12px" }}>
                <p style={{ margin:0, fontFamily:"monospace", fontSize:"20px", fontWeight:"800", color:"#fff", wordBreak:"break-all" }}>{String(refId)}</p>
                <button onClick={() => { navigator.clipboard.writeText(String(refId)); alert("Copied!"); }}
                  style={{ padding:"8px 16px", background:"rgba(59,130,246,0.3)", border:"1px solid rgba(59,130,246,0.5)", borderRadius:"8px", color:"#fff", cursor:"pointer", fontWeight:"600", fontSize:"13px", whiteSpace:"nowrap" }}>
                  Copy
                </button>
              </div>
              <p style={{ margin:"8px 0 0", color:"rgba(255,255,255,0.5)", fontSize:"12px" }}>Save this ID to track your report status</p>
            </div>

            {/* Photo */}
            {photo && (
              <div style={{ marginBottom:"20px" }}>
                <p style={{ ...S.label, marginBottom:"8px" }}>PHOTO</p>
                <img src={photo.startsWith("http") ? photo : `http://localhost:8000${photo}`}
                  alt={d.name} style={{ width:"100%", maxHeight:"240px", objectFit:"contain", borderRadius:"12px", background:"rgba(0,0,0,0.3)" }} />
              </div>
            )}

            {/* Details grid */}
            <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:"12px", marginBottom:"24px" }}>
              {[
                ["NAME",          d.name],
                ["DEPARTMENT",    d.department || "Outsider"],
                ["STATUS",        d.status || "Processing"],
                ["TYPE",          d.is_outsider ? "Outsider" : "Student"],
                ["LAST SEEN",     d.last_seen_location, true],
                ["DRESS CODE",    d.dress_code, true],
                ["EMAIL",         d.email || d.submitter_email, true],
                ["SUBMITTED",     d.created_at || d.submitted_at ? new Date(d.created_at || d.submitted_at).toLocaleString() : "Just now", true],
              ].map(([label, value, full]) => value ? (
                <div key={label} style={{ gridColumn: full ? "1/-1" : "auto", background:"rgba(255,255,255,0.04)", borderRadius:"10px", padding:"12px 16px" }}>
                  <p style={{ margin:"0 0 3px", color:"rgba(255,255,255,0.4)", fontSize:"11px", fontWeight:"600", letterSpacing:"0.08em" }}>{label}</p>
                  <p style={{ margin:0, color:"#fff", fontSize:"14px" }}>{value}</p>
                </div>
              ) : null)}
            </div>

            {/* Check status button */}
            <button onClick={handleCheckStatus} disabled={loading}
              style={{ ...S.btn, marginBottom:"12px", opacity: loading ? 0.6 : 1 }}>
              {loading ? "⏳ Checking..." : "📡 Check Detection Status"}
            </button>

            {/* Status result */}
            {statusData && (
              <div style={{ background:"rgba(59,130,246,0.08)", border:"1px solid rgba(59,130,246,0.25)", borderRadius:"12px", padding:"20px", marginBottom:"16px" }}>
                <h3 style={{ margin:"0 0 12px", fontSize:"16px", fontWeight:"700" }}>Detection Status</h3>
                <div style={{ display:"flex", alignItems:"center", justifyContent:"space-between", marginBottom:"10px" }}>
                  <span style={{ color:"rgba(255,255,255,0.6)", fontSize:"14px" }}>Current Status</span>
                  <span style={{
                    padding:"4px 14px", borderRadius:"20px", fontSize:"13px", fontWeight:"700",
                    background: statusData.status === "found" ? "rgba(16,185,129,0.2)" : "rgba(59,130,246,0.2)",
                    color:      statusData.status === "found" ? "#34d399" : "#60a5fa"
                  }}>{statusData.status}</span>
                </div>
                {statusData.message && (
                  <p style={{ margin:"0 0 10px", color:"rgba(255,255,255,0.6)", fontSize:"14px" }}>{statusData.message}</p>
                )}
                {statusData.detected_locations?.length > 0 && (
                  <div>
                    <p style={{ margin:"0 0 8px", color:"#93c5fd", fontSize:"12px", fontWeight:"600" }}>DETECTED LOCATIONS:</p>
                    {statusData.detected_locations.map((loc, i) => (
                      <div key={i} style={{ background:"rgba(16,185,129,0.1)", border:"1px solid rgba(16,185,129,0.2)", borderRadius:"8px", padding:"10px 14px", marginBottom:"6px" }}>
                        <p style={{ margin:"0 0 2px", color:"#34d399", fontWeight:"600", fontSize:"14px" }}>📍 {loc.location}</p>
                        <p style={{ margin:"0 0 2px", color:"rgba(255,255,255,0.5)", fontSize:"12px" }}>🕒 {new Date(loc.timestamp).toLocaleString()}</p>
                        <p style={{ margin:0, color:"rgba(255,255,255,0.5)", fontSize:"12px" }}>Confidence: {(loc.confidence * 100).toFixed(1)}%</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            <button onClick={() => { setView("submit"); setSubmittedData(null); setStatusData(null); }}
              style={S.btnSm}>
              ← Submit Another Report
            </button>
          </div>
        </div>
      </div>
    );
  };

  // ── RENDER ──────────────────────────────────────────────────
  return (
    <div style={S.page}>
      {/* Header */}
      <header style={{ background:"rgba(15,23,42,0.95)", backdropFilter:"blur(20px)", borderBottom:"1px solid rgba(255,255,255,0.08)", position:"sticky", top:0, zIndex:50 }}>
        <div style={{ maxWidth:"1100px", margin:"0 auto", padding:"16px", display:"flex", alignItems:"center", justifyContent:"space-between" }}>
          <div style={{ display:"flex", alignItems:"center", gap:"14px" }}>
            <div style={{ width:"48px", height:"48px", background:"linear-gradient(135deg,#3b82f6,#06b6d4)", borderRadius:"14px", display:"flex", alignItems:"center", justifyContent:"center", fontSize:"24px" }}>🔍</div>
            <div>
              <h1 style={{ margin:0, fontSize:"22px", fontWeight:"800", color:"#fff" }}>MissingLink</h1>
              <p style={{ margin:0, fontSize:"12px", color:"#60a5fa" }}>Student Safety Network</p>
            </div>
          </div>
          <button onClick={() => { setView("submit"); setSubmittedData(null); setStatusData(null); setError(""); }}
            style={{ padding:"10px 22px", background:"linear-gradient(135deg,#3b82f6,#06b6d4)", border:"none", borderRadius:"10px", color:"#fff", fontWeight:"700", cursor:"pointer", fontSize:"14px" }}>
            New Report
          </button>
        </div>
      </header>

      {/* Content */}
      {view === "submit"  && <SubmitView />}
      {view === "details" && <DetailsView />}

      {/* Footer */}
      <footer style={{ background:"rgba(15,23,42,0.9)", borderTop:"1px solid rgba(255,255,255,0.07)", padding:"20px", textAlign:"center", marginTop:"40px" }}>
        <p style={{ margin:0, color:"rgba(255,255,255,0.4)", fontSize:"13px" }}>© 2026 MissingLink - Student Safety Network</p>
        <p style={{ margin:"4px 0 0", color:"rgba(255,255,255,0.3)", fontSize:"12px" }}>Emergency: Campus Security +91 9876543210 | Police 100</p>
      </footer>
    </div>
  );
}