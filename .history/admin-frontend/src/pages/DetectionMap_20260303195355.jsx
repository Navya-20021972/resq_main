// pages/DetectionMap.jsx
import { useEffect, useState } from "react";
import { MapContainer, TileLayer, Marker, Popup, Circle, Polyline } from 'react-leaflet';
import L from 'leaflet';
import axios from "axios";
import { CAMPUS_LOCATIONS, CAMPUS_CENTER, getLocationById } from '../config/cctvLocations';
import 'leaflet/dist/leaflet.css';

const API = "http://localhost:8000/api";

// Fix Leaflet default icons
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

const cctvIcon = new L.Icon({
  iconUrl: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzIiIGhlaWdodD0iMzIiIHZpZXdCb3g9IjAgMCAzMiAzMiIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMTYiIGN5PSIxNiIgcj0iMTYiIGZpbGw9IiNGRjAwMDAiLz4KPHBhdGggZD0iTTE2IDhMMjAgMTJIMTJMMTYgOFoiIGZpbGw9IndoaXRlIi8+CjxyZWN0IHg9IjEyIiB5PSIxMiIgd2lkdGg9IjgiIGhlaWdodD0iMTIiIGZpbGw9IndoaXRlIi8+Cjwvc3ZnPg==',
  iconSize: [28, 28],
  iconAnchor: [14, 28],
  popupAnchor: [0, -28]
});

const detectionIcon = new L.DivIcon({
  className: 'detection-marker',
  html: '<div class="pulsing-dot"></div>',
  iconSize: [20, 20],
  iconAnchor: [10, 10]
});

export default function DetectionMap() {
  const [reports, setReports] = useState([]);
  const [selectedReport, setSelectedReport] = useState(null);
  const [scanning, setScanning] = useState(false);
  const [scanProgress, setScanProgress] = useState({ cctv: '', progress: 0, status: '' });
  const [matchedLocation, setMatchedLocation] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchReports();
    // Auto-refresh every 10 seconds to check for new reports
    const interval = setInterval(fetchReports, 10000);
    return () => clearInterval(interval);
  }, []);

  const fetchReports = async () => {
    try {
      const response = await axios.get(`${API}/admin/get-reports/`);
      const reportsList = response.data || [];
      setReports(reportsList);
      
      // Auto-start detection for new pending reports
      const pendingReports = reportsList.filter(r => 
        r.status?.toLowerCase().includes('pending') && 
        r.last_seen_location_id
      );
      
      if (pendingReports.length > 0 && !scanning && !selectedReport) {
        // Auto-select first pending report
        setSelectedReport(pendingReports[0]);
        await runDetection(pendingReports[0]);
      }
    } catch (error) {
      console.error('Error fetching reports:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleReportSelect = async (report) => {
    setSelectedReport(report);
    setMatchedLocation(null);
    
    if (report.status?.toLowerCase().includes('pending')) {
      await runDetection(report);
    }
  };

  const runDetection = async (report) => {
    setScanning(true);
    setScanProgress({ cctv: '', progress: 0, status: 'Initializing AI detection...' });

    // Update status to "Processing"
    await updateReportStatus(report.reference_id || report.id, 'processing', null);

    const locationId = report.last_seen_location_id || report.lastSeenLocationId;
    const locationData = getLocationById(locationId);

    if (!locationData) {
      setScanProgress({ cctv: '', progress: 100, status: '❌ Location not found in system' });
      setScanning(false);
      return;
    }

    const cctvCameras = locationData.cctvCameras;

    // Step 1: Scan primary location CCTVs
    setScanProgress({
      cctv: locationData.name,
      progress: 10,
      status: `🔍 Scanning ${cctvCameras.length} CCTV cameras at ${locationData.name}...`
    });

    for (let i = 0; i < cctvCameras.length; i++) {
      const cctv = cctvCameras[i];
      const progress = 10 + ((i + 1) / cctvCameras.length) * 40;
      
      setScanProgress({
        cctv: cctv.name,
        progress: Math.round(progress),
        status: `📹 Analyzing ${cctv.name} (${i + 1}/${cctvCameras.length})...`
      });

      await new Promise(resolve => setTimeout(resolve, 1500));

      // Call your detection API here
      try {
        const detectionResult = await axios.post(`${API}/admin/run-detection/`, {
          report_id: report.reference_id || report.id,
          cctv_id: cctv.id,
          location_id: locationId,
          photo_path: report.photo
        });

        if (detectionResult.data.match_found) {
          setScanProgress({
            cctv: cctv.name,
            progress: 100,
            status: `✅ Match found at ${locationData.name}! Confidence: ${detectionResult.data.confidence}%`
          });
          
          await updateReportStatus(report.reference_id || report.id, 'found', locationData);
          setMatchedLocation(locationData);
          setScanning(false);
          fetchReports(); // Refresh reports
          return;
        }
      } catch (error) {
        console.error('Detection error:', error);
      }
    }

    // Step 2: No match at primary location, scan other locations
    setScanProgress({
      cctv: '',
      progress: 50,
      status: '❌ No match at primary location. Expanding search to nearby areas...'
    });

    await new Promise(resolve => setTimeout(resolve, 1000));

    const otherLocations = Object.values(CAMPUS_LOCATIONS).filter(
      loc => loc.id !== locationId
    );

    for (let i = 0; i < otherLocations.length; i++) {
      const location = otherLocations[i];
      const baseProgress = 50 + ((i / otherLocations.length) * 50);

      setScanProgress({
        cctv: location.name,
        progress: Math.round(baseProgress),
        status: `🔍 Checking ${location.name}...`
      });

      const firstCCTV = location.cctvCameras[0];
      
      try {
        const detectionResult = await axios.post(`${API}/admin/run-detection/`, {
          report_id: report.reference_id || report.id,
          cctv_id: firstCCTV.id,
          location_id: location.id,
          photo_path: report.photo
        });

        if (detectionResult.data.match_found) {
          setScanProgress({
            cctv: location.name,
            progress: 100,
            status: `✅ Match found at ${location.name}! (Moved from ${locationData.name})`
          });
          
          await updateReportStatus(report.reference_id || report.id, 'found', location);
          setMatchedLocation(location);
          setScanning(false);
          fetchReports(); // Refresh reports
          return;
        }
      } catch (error) {
        console.error('Detection error:', error);
      }

      await new Promise(resolve => setTimeout(resolve, 1000));
    }

    // No match found anywhere
    setScanProgress({
      cctv: '',
      progress: 100,
      status: '❌ No match found across all campus locations. Will continue monitoring...'
    });
    
    setTimeout(() => setScanning(false), 2000);
  };

  const updateReportStatus = async (reportId, status, location) => {
    try {
      await axios.post(`${API}/admin/update-report-status/`, {
        report_id: reportId,
        status: status,
        found_location: location?.name,
        found_location_id: location?.id,
        found_at: new Date().toISOString()
      });
    } catch (error) {
      console.error('Error updating status:', error);
    }
  };

  const getLocationFromReport = (report) => {
    const locationId = report.last_seen_location_id || report.lastSeenLocationId;
    return getLocationById(locationId);
  };

  return (
    <div style={{ minHeight: "100vh", background: "#0f172a", padding: "32px", fontFamily: "'Segoe UI', sans-serif", color: "#fff" }}>
      
      <div style={{ marginBottom: "28px" }}>
        <h1 style={{ fontSize: "28px", fontWeight: "800", margin: "0 0 4px" }}>
          🗺️ AI Detection & Campus Map
        </h1>
        <p style={{ color: "rgba(255,255,255,0.4)", margin: 0, fontSize: "14px" }}>
          Automated CCTV scanning with real-time campus tracking
        </p>
      </div>

      {/* Reports Selector */}
      <div style={{ background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.08)", borderRadius: "16px", padding: "20px", marginBottom: "24px" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "16px" }}>
          <h3 style={{ margin: 0, fontSize: "16px", fontWeight: "700" }}>Active Reports</h3>
          <span style={{ background: "rgba(59,130,246,0.2)", padding: "4px 12px", borderRadius: "12px", fontSize: "12px", fontWeight: "600", color: "#60a5fa" }}>
            {reports.length} reports
          </span>
        </div>

        {loading ? (
          <p style={{ color: "rgba(255,255,255,0.4)", textAlign: "center", padding: "20px" }}>Loading reports...</p>
        ) : reports.length === 0 ? (
          <p style={{ color: "rgba(255,255,255,0.4)", textAlign: "center", padding: "20px" }}>No reports to scan</p>
        ) : (
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: "12px" }}>
            {reports.map(report => {
              const location = getLocationFromReport(report);
              return (
                <div
                  key={report.reference_id || report.id}
                  onClick={() => handleReportSelect(report)}
                  style={{
                    padding: "16px",
                    background: selectedReport?.reference_id === report.reference_id ? "rgba(59,130,246,0.15)" : "rgba(255,255,255,0.05)",
                    border: `2px solid ${selectedReport?.reference_id === report.reference_id ? "#3b82f6" : "rgba(255,255,255,0.1)"}`,
                    borderRadius: "12px",
                    cursor: "pointer",
                    transition: "all 0.2s"
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: "10px", marginBottom: "8px" }}>
                    {report.photo && (
                      <img 
                        src={report.photo.startsWith('http') ? report.photo : `http://localhost:8000${report.photo}`}
                        style={{ width: "40px", height: "40px", borderRadius: "8px", objectFit: "cover" }}
                        alt={report.name}
                      />
                    )}
                    <div style={{ flex: 1 }}>
                      <h4 style={{ margin: "0 0 2px", fontSize: "14px", fontWeight: "700" }}>{report.name}</h4>
                      <p style={{ margin: 0, fontSize: "11px", color: "rgba(255,255,255,0.5)", fontFamily: "monospace" }}>
                        {report.reference_id?.substring(0, 12) || report.id}
                      </p>
                    </div>
                  </div>
                  <div style={{ fontSize: "12px", color: "rgba(255,255,255,0.6)", marginBottom: "8px" }}>
                    📍 {location?.name || report.last_seen_location || 'Unknown'}
                  </div>
                  <span style={{
                    display: "inline-block",
                    padding: "3px 10px",
                    borderRadius: "12px",
                    fontSize: "11px",
                    fontWeight: "700",
                    background: report.status?.toLowerCase().includes('found') ? "rgba(16,185,129,0.2)" : report.status?.toLowerCase().includes('processing') ? "rgba(147,51,234,0.2)" : "rgba(234,179,8,0.2)",
                    color: report.status?.toLowerCase().includes('found') ? "#34d399" : report.status?.toLowerCase().includes('processing') ? "#a78bfa" : "#fbbf24"
                  }}>
                    {report.status || 'Pending'}
                  </span>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Scanning Progress */}
      {scanning && (
        <div style={{ background: "linear-gradient(135deg, rgba(59,130,246,0.15), rgba(147,51,234,0.15))", border: "2px solid rgba(59,130,246,0.4)", borderRadius: "16px", padding: "24px", marginBottom: "20px" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "12px", marginBottom: "16px" }}>
            <span style={{ fontSize: "28px", animation: "spin 2s linear infinite" }}>🔍</span>
            <h3 style={{ margin: 0, fontSize: "18px", fontWeight: "700", color: "#60a5fa" }}>AI Detection in Progress</h3>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: "12px", marginBottom: "12px" }}>
            <div style={{ flex: 1, height: "12px", background: "rgba(255,255,255,0.1)", borderRadius: "10px", overflow: "hidden" }}>
              <div style={{ height: "100%", width: `${scanProgress.progress}%`, background: "linear-gradient(90deg,#3b82f6,#8b5cf6)", borderRadius: "10px", transition: "width 0.3s" }} />
            </div>
            <span style={{ fontSize: "14px", fontWeight: "700", color: "#60a5fa", minWidth: "45px" }}>{scanProgress.progress}%</span>
          </div>
          <p style={{ margin: "0 0 6px", fontSize: "14px", color: "rgba(255,255,255,0.8)", fontWeight: "500" }}>{scanProgress.status}</p>
          {scanProgress.cctv && (
            <p style={{ margin: 0, fontSize: "13px", color: "rgba(255,255,255,0.6)", fontStyle: "italic" }}>📹 {scanProgress.cctv}</p>
          )}
        </div>
      )}

      {/* Campus Map */}
      {selectedReport && (
        <div style={{ height: "600px", borderRadius: "16px", overflow: "hidden", boxShadow: "0 8px 32px rgba(0,0,0,0.3)", marginBottom: "20px", border: "2px solid rgba(255,255,255,0.08)" }}>
          <MapContainer
            center={[CAMPUS_CENTER.lat, CAMPUS_CENTER.lng]}
            zoom={CAMPUS_CENTER.zoom}
            style={{ height: '100%', width: '100%' }}
          >
            <TileLayer
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
              attribution='&copy; OpenStreetMap contributors'
            />

            {Object.values(CAMPUS_LOCATIONS).map(location => (
              <Marker key={location.id} position={[location.lat, location.lng]} icon={cctvIcon}>
                <Popup>
                  <div style={{ fontFamily: "'Segoe UI', sans-serif" }}>
                    <strong style={{ fontSize: "14px", color: "#1e293b" }}>📹 {location.name}</strong><br />
                    <span style={{ fontSize: "12px", color: "#64748b" }}>
                      {location.cctvCameras.length} CCTV cameras
                    </span><br />
                    <div style={{ marginTop: "4px", fontSize: "11px", color: "#94a3b8" }}>
                      {location.cctvCameras.map(cam => <div key={cam.id}>• {cam.name}</div>)}
                    </div>
                  </div>
                </Popup>
              </Marker>
            ))}

            {selectedReport && getLocationFromReport(selectedReport) && (
              <>
                <Marker
                  position={[
                    getLocationFromReport(selectedReport).lat,
                    getLocationFromReport(selectedReport).lng
                  ]}
                >
                  <Popup>
                    <div style={{ fontFamily: "'Segoe UI', sans-serif" }}>
                      <strong style={{ fontSize: "14px", color: "#dc2626" }}>🔴 Last Seen</strong><br />
                      <span style={{ fontSize: "13px", color: "#1e293b" }}>{selectedReport.name}</span><br />
                      <span style={{ fontSize: "12px", color: "#64748b" }}>
                        {getLocationFromReport(selectedReport).name}
                      </span>
                    </div>
                  </Popup>
                </Marker>

                <Circle
                  center={[
                    getLocationFromReport(selectedReport).lat,
                    getLocationFromReport(selectedReport).lng
                  ]}
                  radius={50}
                  pathOptions={{ 
                    color: '#ef4444', 
                    fillColor: '#ef4444', 
                    fillOpacity: 0.2,
                    weight: 2
                  }}
                />
              </>
            )}

            {matchedLocation && (
              <>
                <Marker
                  position={[matchedLocation.lat, matchedLocation.lng]}
                  icon={detectionIcon}
                >
                  <Popup>
                    <div style={{ fontFamily: "'Segoe UI', sans-serif", textAlign: "center" }}>
                      <strong style={{ fontSize: "15px", color: "#10b981" }}>✅ MATCH FOUND!</strong><br />
                      <span style={{ fontSize: "13px", color: "#1e293b" }}>{matchedLocation.name}</span><br />
                      <span style={{ fontSize: "11px", color: "#64748b" }}>
                        {new Date().toLocaleString()}
                      </span>
                    </div>
                  </Popup>
                </Marker>

                {getLocationFromReport(selectedReport) && 
                 getLocationFromReport(selectedReport).id !== matchedLocation.id && (
                  <Polyline
                    positions={[
                      [getLocationFromReport(selectedReport).lat, getLocationFromReport(selectedReport).lng],
                      [matchedLocation.lat, matchedLocation.lng]
                    ]}
                    pathOptions={{ 
                      color: '#10b981', 
                      weight: 3, 
                      dashArray: '10, 10' 
                    }}
                  />
                )}
              </>
            )}
          </MapContainer>
        </div>
      )}

      {matchedLocation && selectedReport && (
        <div style={{ background: "linear-gradient(135deg, rgba(16,185,129,0.2), rgba(5,150,105,0.1))", border: "2px solid #10b981", borderRadius: "16px", padding: "24px", display: "flex", alignItems: "flex-start", gap: "20px" }}>
          <div style={{ fontSize: "48px", flexShrink: 0 }}>✅</div>
          <div style={{ flex: 1 }}>
            <h3 style={{ margin: "0 0 8px", fontSize: "20px", fontWeight: "700", color: "#10b981" }}>Person Found!</h3>
            <p style={{ margin: "0 0 6px", fontSize: "14px", color: "rgba(255,255,255,0.9)" }}>
              <strong>{selectedReport.name}</strong> detected at <strong>{matchedLocation.name}</strong>
            </p>
            <p style={{ margin: "0 0 6px", fontSize: "12px", color: "rgba(255,255,255,0.5)", fontStyle: "italic" }}>
              {new Date().toLocaleString()}
            </p>
            {matchedLocation.id !== getLocationFromReport(selectedReport)?.id && (
              <p style={{ margin: "12px 0 0", padding: "8px 12px", background: "rgba(234,179,8,0.2)", borderLeft: "3px solid #fbbf24", borderRadius: "6px", fontSize: "13px", color: "#fbbf24" }}>
                ⚠️ Person moved from {getLocationFromReport(selectedReport)?.name} to {matchedLocation.name}
              </p>
            )}
          </div>
        </div>
      )}

      <style>{`
        @keyframes pulse {
          0%, 100% { box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.4); }
          50% { box-shadow: 0 0 0 10px rgba(59, 130, 246, 0); }
        }
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
        .pulsing-dot {
          position: relative;
          width: 20px;
          height: 20px;
        }
        .pulsing-dot::before {
          content: '';
          position: absolute;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          width: 16px;
          height: 16px;
          background: #10b981;
          border-radius: 50%;
          animation: pulse-grow 2s ease-out infinite;
        }
        .pulsing-dot::after {
          content: '';
          position: absolute;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          width: 12px;
          height: 12px;
          background: #fff;
          border-radius: 50%;
          z-index: 1;
        }
        @keyframes pulse-grow {
          0% { transform: translate(-50%, -50%) scale(1); opacity: 1; }
          100% { transform: translate(-50%, -50%) scale(3); opacity: 0; }
        }
        .detection-marker { background: transparent !important; border: none !important; }
      `}</style>
    </div>
  );
}