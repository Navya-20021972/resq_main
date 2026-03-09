import { useEffect, useState } from "react";
import axios from "axios";

import { useEffect, useState } from "react";

export default function AdminDashboard() {
  const [missing, setMissing] = useState([]);

  useEffect(() => {
    axios
      .get("http://localhost:8000/api/admin/missing/")
      .then(res => setMissing(res.data));
  }, []);

  return (
    <div>
      <h1>Missing Persons</h1>

      {missing.map(m => (
        <div key={m.id}>
          <b>{m.name}</b> – {m.status}
        </div>
      ))}
    </div>
  );
}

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
        <li> Missing Persons</li>
        <li> Students</li>
        <li> CCTV Videos</li>
        <li> Detections</li>
      </ul>
    </div>
  );
}
