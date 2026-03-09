import { useEffect } from "react";

export default function AdminDashboard() {
  useEffect(() => {
    if (!localStorage.getItem("admin")) {
      window.location.href = "/";
    }
  }, []);

  return (
    <div style={{ padding: 40 }}>
      <h1>Admin Dashboard</h1>

      <ul>
        <li>📋 Missing Persons</li>
        <li>🎓 Students</li>
        <li>📹 CCTV Videos</li>
        <li>🧠 Detections</li>
      </ul>
    </div>
  );
}
