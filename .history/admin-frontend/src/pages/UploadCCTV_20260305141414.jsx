// src/pages/UploadCCTV.jsx
import { useState, useEffect } from "react";
import axios from "axios";

const API = "http://localhost:8000/api";

const S = {
  page: {
    minHeight: "100vh",
    background: "#0f172a",
    padding: "32px",
    fontFamily: "'Segoe UI', system-ui, sans-serif",
    color: "#fff",
  },
  card: {
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(255,255,255,0.08)",
    borderRadius: "16px",
    overflow: "hidden",
  },
  cardHeader: {
    padding: "20px 24px",
    borderBottom: "1px solid rgba(255,255,255,0.07)",
    display: "flex",
    alignItems: "center",
    gap: "12px",
  },
  label: {
    display: "block",
    color: "#93c5fd",
    fontSize: "11px",
    fontWeight: "700",
    letterSpacing: "0.08em",
    marginBottom: "7px",
  },
  input: {
    width: "100%",
    padding: "11px 14px",
    background: "rgba(255,255,255,0.07)",
    border: "1px solid rgba(255,255,255,0.12)",
    borderRadius: "8px",
    color: "#fff",
    fontSize: "14px",
    outline: "none",
    boxSizing: "border-box",
    fontFamily: "inherit",
  },
  btnPrimary: {
    width: "100%",
    padding: "13px",
    background: "linear-gradient(135deg, #1a56db, #0891b2)",
    border: "none",
    borderRadius: "10px",
    color: "#fff",
    fontWeight: "700",
    fontSize: "14px",
    cursor: "pointer",
    fontFamily: "inherit",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    gap: "8px",
  },
};

// ── Status badge ──────────────────────────────────────────────────
function StatusBadge({ status }) {
  const s = (status || "").toLowerCase();
  const cfg =
    s.includes("detected") || s.includes("found")
      ? { bg: "rgba(16,185,129,0.2)", color: "#34d399", label: "Detected" }
      : s.includes("processing")
      ? { bg: "rgba(147,51,234,0.2)", color: "#a78bfa", label: "Processing" }
      : { bg: "rgba(234,179,8,0.2)", color: "#fbbf24", label: "Pending" };

  return (
    <span
      style={{
        padding: "3px 12px",
        borderRadius: "12px",
        fontSize: "11px",
        fontWeight: "700",
        background: cfg.bg,
        color: cfg.color,
      }}
    >
      {cfg.label}
    </span>
  );
}

// ── Progress bar ──────────────────────────────────────────────────
function ProgressBar({ value, label }) {
  return (
    <div style={{ marginTop: "10px" }}>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          marginBottom: "5px",
        }}
      >
        <span style={{ fontSize: "12px", color: "rgba(255,255,255,0.6)" }}>
          {label}
        </span>
        <span style={{ fontSize: "12px", color: "#60a5fa", fontWeight: "700" }}>
          {value}%
        </span>
      </div>
      <div
        style={{
          height: "8px",
          background: "rgba(255,255,255,0.08)",
          borderRadius: "10px",
          overflow: "hidden",
        }}
      >
        <div
          style={{
            height: "100%",
            width: `${value}%`,
            background: "linear-gradient(90deg, #3b82f6, #8b5cf6)",
            borderRadius: "10px",
            transition: "width 0.4s ease",
          }}
        />
      </div>
    </div>
  );
}

export default function UploadCCTV() {
  // ── Upload form state ───────────────────────────────────────────
  const [videoFile, setVideoFile]     = useState(null);
  const [location, setLocation]       = useState("");
  const [latitude, setLatitude]       = useState("");
  const [longitude, setLongitude]     = useState("");
  const [uploading, setUploading]     = useState(false);
  const [uploadMsg, setUploadMsg]     = useState(null); // {type:"success"|"error", text}

  // ── Videos list ─────────────────────────────────────────────────
  const [videos, setVideos]           = useState([]);
  const [loadingVideos, setLoadingVideos] = useState(true);

  // ── Reports (for detection) ─────────────────────────────────────
  const [reports, setReports]         = useState([]);

  // ── Detection state per video ────────────────────────────────────
  // { [videoId]: { running, progress, message, result } }
  const [detectionState, setDetectionState] = useState({});

  // ── Selected report per video ────────────────────────────────────
  const [selectedReport, setSelectedReport] = useState({}); // { [videoId]: referenceId }

  // ── Upload progress ──────────────────────────────────────────────
  const [uploadProgress, setUploadProgress] = useState(0);

  useEffect(() => {
    fetchVideos();
    fetchReports();
  }, []);

  // ── Fetch uploaded CCTV videos ──────────────────────────────────
  const fetchVideos = async () => {
    setLoadingVideos(true);
    try {
      const res = await axios.get(`${API}/admin/get-cctv-videos/`);
      setVideos(res.data || []);
    } catch (e) {
      console.error("fetchVideos error:", e);
    } finally {
      setLoadingVideos(false);
    }
  };

  // ── Fetch missing person reports ────────────────────────────────
  const fetchReports = async () => {
    try {
      const res = await axios.get(`${API}/admin/get-reports/`);
      setReports(res.data || []);
    } catch (e) {
      console.error("fetchReports error:", e);
    }
  };

  // ── Handle video upload ─────────────────────────────────────────
  const handleUpload = async (e) => {
    e.preventDefault();
    if (!videoFile) {
      setUploadMsg({ type: "error", text: "Please select a video file." });
      return;
    }
    if (!location.trim()) {
      setUploadMsg({ type: "error", text: "Please enter the camera location." });
      return;
    }

    setUploading(true);
    setUploadMsg(null);
    setUploadProgress(0);

    const fd = new FormData();
    fd.append("video", videoFile);
    fd.append("location", location.trim());
    if (latitude)  fd.append("latitude",  latitude);
    if (longitude) fd.append("longitude", longitude);

    try {
      const res = await axios.post(`${API}/admin/upload-cctv/`, fd, {
        headers: { "Content-Type": "multipart/form-data" },
        onUploadProgress: (ev) => {
          const pct = Math.round((ev.loaded * 100) / ev.total);
          setUploadProgress(pct);
        },
      });

      setUploadMsg({
        type: "success",
        text: `✅ "${res.data.location}" uploaded successfully! (ID: ${res.data.id})`,
      });
      // Reset form
      setVideoFile(null);
      setLocation("");
      setLatitude("");
      setLongitude("");
      setUploadProgress(0);
      document.getElementById("video-input").value = "";
      fetchVideos();
    } catch (err) {
      const errMsg =
        err.response?.data?.error ||
        err.response?.data?.detail ||
        "Upload failed. Check console for details.";
      setUploadMsg({ type: "error", text: `❌ ${errMsg}` });
      console.error("Upload error:", err.response?.data || err);
    } finally {
      setUploading(false);
    }
  };

  // ── Handle delete video ─────────────────────────────────────────
  const handleDelete = async (videoId) => {
    if (!window.confirm("Delete this CCTV footage?")) return;
    try {
      await axios.delete(`${API}/admin/delete-cctv/${videoId}/`);
      setVideos((v) => v.filter((vid) => vid.id !== videoId));
    } catch (e) {
      alert("Delete failed: " + (e.response?.data?.error || e.message));
    }
  };

  // ── Run AI detection for a video ────────────────────────────────
  const handleRunDetection = async (video) => {
    const refId = selectedReport[video.id];
    if (!refId) {
      alert("Please select a missing person to detect first.");
      return;
    }

    // Mark this video as running
    setDetectionState((prev) => ({
      ...prev,
      [video.id]: { running: true, progress: 5, message: "Initialising AI detection...", result: null },
    }));

    // Simulate progress ticks while waiting for backend
    let tick = 5;
    const timer = setInterval(() => {
      tick = Math.min(tick + 3, 90);
      setDetectionState((prev) => ({
        ...prev,
        [video.id]: { ...prev[video.id], progress: tick },
      }));
    }, 800);

    try {
      setDetectionState((prev) => ({
        ...prev,
        [video.id]: { ...prev[video.id], message: "🔍 DeepFace scanning frames..." },
      }));

      const res = await axios.post(`${API}/admin/run-detection/`, {
        report_id: refId,
        video_id:  video.id,
      });

      clearInterval(timer);

      const data = res.data;
      const found = data.detections_count > 0 || data.status === "Detected";

      setDetectionState((prev) => ({
        ...prev,
        [video.id]: {
          running:  false,
          progress: 100,
          message:  found
            ? `✅ Person FOUND! Confidence: ${data.detections?.[0]?.confidence ?? "—"}%`
            : "❌ No match found in this footage.",
          result: data,
          found,
        },
      }));

      // Refresh reports to reflect new status
      fetchReports();
    } catch (err) {
      clearInterval(timer);
      const data   = err.response?.data || {};
      const errMsg = data.error || data.detail || err.message || "Detection failed.";
      const status = err.response?.status || "network";
      console.error("=== DETECTION ERROR ===", status, data);
      setDetectionState((prev) => ({
        ...prev,
        [video.id]: {
          running:  false,
          progress: 0,
          message:  `❌ HTTP ${status}: ${errMsg}`,
          result:   null,
          found:    false,
        },
      }));
    }
  };

  // ── Campus locations for the dropdown ───────────────────────────
  const CAMPUS_LOCATIONS = [
    "Main Gate",
    "Canteen",
    "Central Complex (CC)",
    "RB Lawn",
    "Library",
    "Auditorium",
    "Sports Complex",
    "Hostel Block A",
    "Hostel Block B",
    "Parking Area",
    "Other",
  ];

  return (
    <div style={S.page}>
      {/* ── Page header ─────────────────────────────────────── */}
      <div style={{ marginBottom: "28px" }}>
        <h1 style={{ fontSize: "26px", fontWeight: "800", margin: "0 0 4px" }}>
          📹 Upload & Manage CCTV Footage
        </h1>
        <p style={{ color: "rgba(255,255,255,0.4)", margin: 0, fontSize: "14px" }}>
          Upload and manage CCTV footage for AI detection
        </p>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "420px 1fr",
          gap: "24px",
          alignItems: "start",
        }}
      >
        {/* ══════════════════════════════════════════════════
            LEFT — Upload Form
        ══════════════════════════════════════════════════ */}
        <div style={{ display: "flex", flexDirection: "column", gap: "20px" }}>

          {/* Upload card */}
          <div style={S.card}>
            <div style={{ ...S.cardHeader, background: "linear-gradient(135deg,#1a56db,#0891b2)" }}>
              <span style={{ fontSize: "22px" }}>⬆️</span>
              <div>
                <h2 style={{ margin: 0, fontSize: "16px", fontWeight: "800" }}>
                  Upload New Footage
                </h2>
                <p style={{ margin: 0, fontSize: "12px", color: "rgba(255,255,255,0.7)" }}>
                  MP4, AVI, MOV, MKV supported
                </p>
              </div>
            </div>

            <form onSubmit={handleUpload} style={{ padding: "22px" }}>

              {/* Video file */}
              <div style={{ marginBottom: "16px" }}>
                <label style={S.label}>VIDEO FILE *</label>
                <div
                  style={{
                    border: "2px dashed rgba(255,255,255,0.15)",
                    borderRadius: "10px",
                    padding: "20px",
                    textAlign: "center",
                    cursor: "pointer",
                    background: videoFile ? "rgba(26,86,219,0.1)" : "rgba(255,255,255,0.02)",
                    transition: "all 0.2s",
                  }}
                  onClick={() => document.getElementById("video-input").click()}
                >
                  <input
                    id="video-input"
                    type="file"
                    accept="video/mp4,video/avi,video/mov,video/quicktime,video/x-msvideo,video/mkv,video/webm,.mp4,.avi,.mov,.mkv,.webm"
                    style={{ display: "none" }}
                    onChange={(e) => {
                      setVideoFile(e.target.files[0] || null);
                      setUploadMsg(null);
                    }}
                  />
                  {videoFile ? (
                    <div>
                      <p style={{ margin: "0 0 4px", color: "#60a5fa", fontWeight: "700", fontSize: "14px" }}>
                        🎬 {videoFile.name}
                      </p>
                      <p style={{ margin: 0, color: "rgba(255,255,255,0.4)", fontSize: "12px" }}>
                        {(videoFile.size / (1024 * 1024)).toFixed(1)} MB
                      </p>
                    </div>
                  ) : (
                    <div>
                      <p style={{ margin: "0 0 4px", fontSize: "28px" }}>🎥</p>
                      <p style={{ margin: "0 0 2px", color: "rgba(255,255,255,0.6)", fontSize: "13px", fontWeight: "600" }}>
                        Click to browse video file
                      </p>
                      <p style={{ margin: 0, color: "rgba(255,255,255,0.3)", fontSize: "11px" }}>
                        MP4, AVI, MOV, MKV up to 500MB
                      </p>
                    </div>
                  )}
                </div>
              </div>

              {/* Camera location */}
              <div style={{ marginBottom: "16px" }}>
                <label style={S.label}>CAMERA LOCATION *</label>
                <select
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  style={{ ...S.input, cursor: "pointer" }}
                  required
                >
                  <option value="">-- Select Campus Location --</option>
                  {CAMPUS_LOCATIONS.map((loc) => (
                    <option key={loc} value={loc}>{loc}</option>
                  ))}
                </select>
                <p style={{ margin: "5px 0 0", color: "rgba(255,255,255,0.35)", fontSize: "11px" }}>
                  ⚠️ Must match the location selected by the user when reporting
                </p>
              </div>

              {/* Lat / Lng */}
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px", marginBottom: "20px" }}>
                <div>
                  <label style={S.label}>LATITUDE (optional)</label>
                  <input
                    type="number" step="any" value={latitude}
                    onChange={(e) => setLatitude(e.target.value)}
                    placeholder="e.g. 10.8505"
                    style={S.input}
                  />
                </div>
                <div>
                  <label style={S.label}>LONGITUDE (optional)</label>
                  <input
                    type="number" step="any" value={longitude}
                    onChange={(e) => setLongitude(e.target.value)}
                    placeholder="e.g. 76.2711"
                    style={S.input}
                  />
                </div>
              </div>

              {/* Upload progress */}
              {uploading && uploadProgress > 0 && (
                <ProgressBar value={uploadProgress} label="Uploading..." />
              )}

              {/* Message */}
              {uploadMsg && (
                <div
                  style={{
                    padding: "11px 16px",
                    borderRadius: "8px",
                    fontSize: "13px",
                    marginBottom: "14px",
                    background: uploadMsg.type === "success"
                      ? "rgba(16,185,129,0.15)" : "rgba(239,68,68,0.15)",
                    border: `1px solid ${uploadMsg.type === "success" ? "#10b981" : "#ef4444"}`,
                    color: uploadMsg.type === "success" ? "#34d399" : "#fca5a5",
                  }}
                >
                  {uploadMsg.text}
                </div>
              )}

              <button
                type="submit"
                disabled={uploading}
                style={{ ...S.btnPrimary, opacity: uploading ? 0.7 : 1 }}
              >
                {uploading ? "⏳ Uploading..." : "⬆️ Upload CCTV Video"}
              </button>
            </form>
          </div>

          {/* How it works */}
          <div style={S.card}>
            <div style={S.cardHeader}>
              <span style={{ fontSize: "18px" }}>🤖</span>
              <h3 style={{ margin: 0, fontSize: "14px", fontWeight: "700" }}>
                HOW AI DETECTION WORKS
              </h3>
            </div>
            <div style={{ padding: "18px 22px" }}>
              {[
                "Upload CCTV video with location tag",
                "Go to Reports → select a missing person",
                "Click 'Run Detection' — AI scans every frame",
                "DeepFace compares faces against missing person photo",
                "If matched → status updates to 'Detected'",
                "Location & timestamp saved automatically",
                "Reporter gets updated status on their portal",
              ].map((step, i) => (
                <div
                  key={i}
                  style={{ display: "flex", gap: "12px", marginBottom: "10px", alignItems: "flex-start" }}
                >
                  <div
                    style={{
                      minWidth: "22px", height: "22px", borderRadius: "50%",
                      background: "linear-gradient(135deg,#1a56db,#0891b2)",
                      display: "flex", alignItems: "center", justifyContent: "center",
                      fontSize: "11px", fontWeight: "800", flexShrink: 0,
                    }}
                  >
                    {i + 1}
                  </div>
                  <p style={{ margin: 0, color: "rgba(255,255,255,0.65)", fontSize: "13px", paddingTop: "3px" }}>
                    {step}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* ══════════════════════════════════════════════════
            RIGHT — Uploaded Videos
        ══════════════════════════════════════════════════ */}
        <div style={S.card}>
          <div style={{ ...S.cardHeader, justifyContent: "space-between" }}>
            <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
              <span style={{ fontSize: "20px" }}>🎬</span>
              <h2 style={{ margin: 0, fontSize: "16px", fontWeight: "800" }}>
                Uploaded Footage
              </h2>
              <span
                style={{
                  background: "rgba(59,130,246,0.2)", color: "#60a5fa",
                  padding: "3px 10px", borderRadius: "12px", fontSize: "12px", fontWeight: "700",
                }}
              >
                {videos.length} video{videos.length !== 1 ? "s" : ""}
              </span>
            </div>
            <button
              onClick={fetchVideos}
              style={{
                padding: "7px 16px",
                background: "rgba(255,255,255,0.06)",
                border: "1px solid rgba(255,255,255,0.1)",
                borderRadius: "8px", color: "#fff", cursor: "pointer",
                fontSize: "13px", fontFamily: "inherit",
              }}
            >
              ↻ Refresh
            </button>
          </div>

          <div style={{ padding: "20px" }}>
            {loadingVideos ? (
              <p style={{ color: "rgba(255,255,255,0.3)", textAlign: "center", padding: "40px" }}>
                Loading...
              </p>
            ) : videos.length === 0 ? (
              <div style={{ textAlign: "center", padding: "48px" }}>
                <p style={{ fontSize: "36px", margin: "0 0 10px" }}>📭</p>
                <p style={{ color: "rgba(255,255,255,0.3)", margin: 0 }}>
                  No CCTV footage uploaded yet
                </p>
              </div>
            ) : (
              <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
                {videos.map((video) => {
                  const ds      = detectionState[video.id] || {};
                  const selRef  = selectedReport[video.id] || "";

                  return (
                    <div
                      key={video.id}
                      style={{
                        background: "rgba(255,255,255,0.03)",
                        border: "1px solid rgba(255,255,255,0.08)",
                        borderRadius: "14px",
                        overflow: "hidden",
                      }}
                    >
                      {/* Video player */}
                      <div style={{ background: "#000", position: "relative" }}>
                        {video.video ? (
                          <video
                            controls
                            style={{ width: "100%", maxHeight: "220px", display: "block" }}
                            src={
                              video.video.startsWith("http")
                                ? video.video
                                : `http://localhost:8000${video.video}`
                            }
                          >
                            Your browser does not support video playback.
                          </video>
                        ) : (
                          <div
                            style={{
                              height: "140px", display: "flex", alignItems: "center",
                              justifyContent: "center", color: "rgba(255,255,255,0.2)", fontSize: "13px",
                            }}
                          >
                            No video file
                          </div>
                        )}
                      </div>

                      {/* Info */}
                      <div style={{ padding: "16px 20px" }}>
                        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: "12px" }}>
                          <div>
                            <p style={{ margin: "0 0 3px", fontWeight: "700", fontSize: "15px" }}>
                              📍 {video.location}
                            </p>
                            <p style={{ margin: "0 0 3px", color: "rgba(255,255,255,0.4)", fontSize: "12px" }}>
                              ID: {video.id} &nbsp;·&nbsp;
                              {video.uploaded_at
                                ? new Date(video.uploaded_at).toLocaleString()
                                : "—"}
                            </p>
                            {video.latitude && (
                              <p style={{ margin: 0, color: "rgba(255,255,255,0.3)", fontSize: "11px" }}>
                                🌐 {video.latitude}, {video.longitude}
                              </p>
                            )}
                          </div>
                          <StatusBadge status={video.processed ? "Detected" : "Pending"} />
                        </div>

                        {/* ── Select missing person ── */}
                        <div style={{ marginBottom: "12px" }}>
                          <label style={{ ...S.label, marginBottom: "5px" }}>
                            SELECT MISSING PERSON TO DETECT
                          </label>
                          <select
                            value={selRef}
                            onChange={(e) =>
                              setSelectedReport((prev) => ({
                                ...prev,
                                [video.id]: e.target.value,
                              }))
                            }
                            style={{ ...S.input, cursor: "pointer", fontSize: "13px" }}
                          >
                            <option value="">-- Select Person --</option>
                            {reports.map((r) => (
                              <option key={r.reference_id} value={r.reference_id}>
                                {r.name} — {r.last_seen_location} [{r.status}]
                              </option>
                            ))}
                          </select>
                        </div>

                        {/* ── Detection progress ── */}
                        {ds.running && (
                          <ProgressBar value={ds.progress || 0} label={ds.message || "Scanning..."} />
                        )}

                        {/* ── Detection result ── */}
                        {!ds.running && ds.message && (
                          <div
                            style={{
                              padding: "10px 14px",
                              borderRadius: "8px",
                              fontSize: "13px",
                              marginBottom: "10px",
                              background: ds.found
                                ? "rgba(16,185,129,0.15)" : "rgba(239,68,68,0.12)",
                              border: `1px solid ${ds.found ? "#10b981" : "#ef4444"}`,
                              color: ds.found ? "#34d399" : "#fca5a5",
                            }}
                          >
                            {ds.message}
                            {ds.found && ds.result?.detections?.[0] && (
                              <div style={{ marginTop: "6px", fontSize: "12px", color: "rgba(255,255,255,0.5)" }}>
                                📍 Found at: {ds.result.detections[0].location} &nbsp;·&nbsp;
                                🕒 {new Date(ds.result.detections[0].timestamp).toLocaleString()}
                              </div>
                            )}
                          </div>
                        )}

                        {/* ── Action buttons ── */}
                        <div style={{ display: "flex", gap: "10px" }}>
                          <button
                            onClick={() => handleRunDetection(video)}
                            disabled={ds.running || !selRef}
                            style={{
                              flex: 1,
                              padding: "10px",
                              background: ds.running
                                ? "rgba(147,51,234,0.3)"
                                : selRef
                                ? "linear-gradient(135deg,#7c3aed,#1a56db)"
                                : "rgba(255,255,255,0.06)",
                              border: "none",
                              borderRadius: "8px",
                              color: selRef ? "#fff" : "rgba(255,255,255,0.3)",
                              fontWeight: "700",
                              fontSize: "13px",
                              cursor: ds.running || !selRef ? "not-allowed" : "pointer",
                              fontFamily: "inherit",
                              display: "flex",
                              alignItems: "center",
                              justifyContent: "center",
                              gap: "6px",
                            }}
                          >
                            {ds.running ? "⏳ Scanning..." : "🤖 Run Detection"}
                          </button>

                          <button
                            onClick={() => handleDelete(video.id)}
                            disabled={ds.running}
                            style={{
                              padding: "10px 16px",
                              background: "rgba(239,68,68,0.1)",
                              border: "1px solid rgba(239,68,68,0.3)",
                              borderRadius: "8px",
                              color: "#fca5a5",
                              cursor: "pointer",
                              fontFamily: "inherit",
                              fontSize: "13px",
                            }}
                          >
                            🗑️
                          </button>
                        </div>

                        {!selRef && (
                          <p style={{ margin: "6px 0 0", color: "#f97316", fontSize: "11px", textAlign: "center" }}>
                            ⚠️ Select a missing person above to enable detection
                          </p>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}