import { useState, useEffect } from "react";
import axios from "axios";
const API = "http://localhost:8000/api";

export default function UploadCCTV() {
  const [form, setForm] = useState({ video: null, location: "", latitude: "", longitude: "" });
  const [uploading, setUploading] = useState(false);
  const [videos, setVideos] = useState([]);
  const [success, setSuccess] = useState(false);

  const loadVideos = () => {
    axios.get(`${API}/admin/get-cctv-videos/`).then(res => setVideos(res.data || []));
  };

  useEffect(() => { loadVideos(); }, []);

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!form.video) { alert("Please select a video"); return; }
    setUploading(true); setSuccess(false);
    const fd = new FormData();
    fd.append("video", form.video);
    fd.append("location", form.location);
    if (form.latitude)  fd.append("latitude",  form.latitude);
    if (form.longitude) fd.append("longitude", form.longitude);
    try {
      await axios.post(`${API}/admin/cctv/upload/`, fd);
      setSuccess(true);
      setForm({ video: null, location: "", latitude: "", longitude: "" });
      loadVideos();
    } catch { alert("Failed to upload video"); }
    finally { setUploading(false); }
  };

  const base = {
    minHeight: "100vh", background: "#0f172a", padding: "32px",
    fontFamily: "'Segoe UI', sans-serif", color: "#fff"
  };

  return (
    <div style={base}>
      <div style={{ marginBottom: "28px" }}>
        <h1 style={{ fontSize: "28px", fontWeight: "800", margin: "0 0 4px" }}>Upload CCTV</h1>
        <p style={{ color: "rgba(255,255,255,0.4)", margin: 0, fontSize: "14px" }}>
          Upload surveillance footage for AI face detection processing
        </p>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "420px 1fr", gap: "28px" }}>
        {/* Upload Form */}
        <div style={{
          background: "rgba(255,255,255,0.04)",
          border: "1px solid rgba(255,255,255,0.08)",
          borderRadius: "20px", overflow: "hidden"
        }}>
          <div style={{ padding: "18px 24px", background: "linear-gradient(135deg,#1d4ed8,#0e7490)", borderBottom: "1px solid rgba(255,255,255,0.1)" }}>
            <h3 style={{ margin: 0, fontSize: "16px", fontWeight: "700" }}>📹 Upload New Video</h3>
          </div>
          <form onSubmit={handleUpload} style={{ padding: "24px" }}>
            {/* Video file */}
            <div style={{ marginBottom: "20px" }}>
              <label style={{ display: "block", color: "#93c5fd", fontSize: "12px", fontWeight: "600", marginBottom: "8px", letterSpacing: "0.05em" }}>
                VIDEO FILE *
              </label>
              <div style={{
                border: "2px dashed rgba(59,130,246,0.3)",
                borderRadius: "12px", padding: "28px 16px",
                textAlign: "center", cursor: "pointer",
                background: form.video ? "rgba(59,130,246,0.08)" : "rgba(255,255,255,0.03)",
                transition: "all 0.2s"
              }}
                onClick={() => document.getElementById("cctv-file").click()}
              >
                <input
                  id="cctv-file"
                  type="file"
                  accept="video/*"
                  style={{ display: "none" }}
                  onChange={e => setForm(p => ({ ...p, video: e.target.files[0] }))}
                />
                {form.video ? (
                  <>
                    <p style={{ fontSize: "32px", margin: "0 0 8px" }}>🎥</p>
                    <p style={{ color: "#4ade80", fontWeight: "600", margin: "0 0 4px", fontSize: "14px" }}>
                      ✅ {form.video.name}
                    </p>
                    <p style={{ color: "rgba(255,255,255,0.3)", margin: 0, fontSize: "12px" }}>
                      {(form.video.size / 1024 / 1024).toFixed(1)} MB
                    </p>
                  </>
                ) : (
                  <>
                    <p style={{ fontSize: "32px", margin: "0 0 8px" }}>📹</p>
                    <p style={{ color: "#60a5fa", fontWeight: "600", margin: "0 0 4px", fontSize: "14px" }}>Click to select video</p>
                    <p style={{ color: "rgba(255,255,255,0.3)", margin: 0, fontSize: "12px" }}>MP4, AVI, MOV supported</p>
                  </>
                )}
              </div>
            </div>

            {/* Location */}
            <div style={{ marginBottom: "16px" }}>
              <label style={{ display: "block", color: "#93c5fd", fontSize: "12px", fontWeight: "600", marginBottom: "8px", letterSpacing: "0.05em" }}>
                CAMERA LOCATION *
              </label>
              <input
                value={form.location}
                onChange={e => setForm(p => ({ ...p, location: e.target.value }))}
                placeholder="e.g. Main Building Entrance - Camera 1"
                required
                style={{
                  width: "100%", padding: "12px 14px",
                  background: "rgba(255,255,255,0.07)",
                  border: "1px solid rgba(255,255,255,0.1)",
                  borderRadius: "10px", color: "#fff", outline: "none",
                  boxSizing: "border-box", fontSize: "14px"
                }}
              />
            </div>

            {/* GPS */}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px", marginBottom: "24px" }}>
              {[
                { label: "LATITUDE",  key: "latitude",  placeholder: "e.g. 8.5241"  },
                { label: "LONGITUDE", key: "longitude", placeholder: "e.g. 76.9366" },
              ].map(({ label, key, placeholder }) => (
                <div key={key}>
                  <label style={{ display: "block", color: "#93c5fd", fontSize: "12px", fontWeight: "600", marginBottom: "6px" }}>{label}</label>
                  <input
                    type="number" step="any"
                    value={form[key]}
                    onChange={e => setForm(p => ({ ...p, [key]: e.target.value }))}
                    placeholder={placeholder}
                    style={{
                      width: "100%", padding: "10px 12px",
                      background: "rgba(255,255,255,0.07)",
                      border: "1px solid rgba(255,255,255,0.1)",
                      borderRadius: "8px", color: "#fff", outline: "none",
                      boxSizing: "border-box", fontSize: "13px"
                    }}
                  />
                </div>
              ))}
            </div>

            {success && (
              <div style={{
                padding: "12px 16px", borderRadius: "10px", marginBottom: "16px",
                background: "rgba(16,185,129,0.1)", border: "1px solid rgba(16,185,129,0.3)",
                color: "#34d399", fontSize: "14px", fontWeight: "600"
              }}>
                ✅ Video uploaded successfully!
              </div>
            )}

            <button type="submit" disabled={uploading} style={{
              width: "100%", padding: "14px",
              background: uploading ? "rgba(59,130,246,0.3)" : "linear-gradient(135deg,#3b82f6,#06b6d4)",
              border: "none", borderRadius: "12px", color: "#fff",
              fontWeight: "700", cursor: uploading ? "not-allowed" : "pointer",
              fontSize: "15px", boxShadow: uploading ? "none" : "0 8px 20px rgba(59,130,246,0.3)"
            }}>
              {uploading ? "⏳ Uploading..." : "⬆ Upload CCTV Video"}
            </button>
          </form>
        </div>

        {/* Uploaded Videos */}
        <div>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "16px" }}>
            <h3 style={{ margin: 0, fontSize: "18px", fontWeight: "700" }}>
              Uploaded Videos ({videos.length})
            </h3>
            <button onClick={loadVideos} style={{
              padding: "8px 16px", background: "rgba(59,130,246,0.2)",
              border: "1px solid rgba(59,130,246,0.3)", borderRadius: "8px",
              color: "#60a5fa", cursor: "pointer", fontSize: "13px"
            }}>↺ Refresh</button>
          </div>

          {videos.length === 0 ? (
            <div style={{
              padding: "48px", textAlign: "center",
              background: "rgba(255,255,255,0.03)",
              border: "1px solid rgba(255,255,255,0.07)", borderRadius: "16px"
            }}>
              <p style={{ fontSize: "36px", margin: "0 0 12px" }}>📹</p>
              <p style={{ color: "rgba(255,255,255,0.3)" }}>No videos uploaded yet</p>
            </div>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
              {videos.map(v => (
                <div key={v.id} style={{
                  background: "rgba(255,255,255,0.04)",
                  border: "1px solid rgba(255,255,255,0.08)",
                  borderRadius: "14px", padding: "18px",
                  display: "flex", justifyContent: "space-between", alignItems: "center"
                }}>
                  <div style={{ display: "flex", alignItems: "center", gap: "16px" }}>
                    <div style={{
                      width: "48px", height: "48px", borderRadius: "12px",
                      background: "rgba(59,130,246,0.2)",
                      display: "flex", alignItems: "center", justifyContent: "center", fontSize: "24px"
                    }}>📹</div>
                    <div>
                      <p style={{ margin: "0 0 3px", fontWeight: "600", fontSize: "15px" }}>{v.location}</p>
                      {v.latitude && v.longitude && (
                        <p style={{ margin: "0 0 3px", color: "rgba(255,255,255,0.4)", fontSize: "12px", fontFamily: "monospace" }}>
                          📍 {parseFloat(v.latitude).toFixed(4)}, {parseFloat(v.longitude).toFixed(4)}
                        </p>
                      )}
                      <p style={{ margin: 0, color: "rgba(255,255,255,0.3)", fontSize: "12px" }}>
                        🕒 {new Date(v.uploaded_at).toLocaleString()}
                      </p>
                    </div>
                  </div>
                  <span style={{
                    padding: "4px 12px", borderRadius: "20px", fontSize: "12px", fontWeight: "700",
                    background: v.processed ? "rgba(16,185,129,0.15)" : "rgba(234,179,8,0.15)",
                    color: v.processed ? "#34d399" : "#fbbf24",
                    border: v.processed ? "1px solid rgba(16,185,129,0.3)" : "1px solid rgba(234,179,8,0.3)"
                  }}>
                    {v.processed ? "✅ Processed" : "⏳ Pending"}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}