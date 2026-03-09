import { useEffect, useState } from "react";
import axios from "axios";

export default function AdminDashboard() {
  const [missing, setMissing] = useState([]);

  // 🔐 Admin auth check
  useEffect(() => {
    if (!localStorage.getItem("admin")) {
      window.location.href = "/admin/login";
    }
  }, []);

  // 📡 Fetch missing persons
  useEffect(() => {
    axios
      .get("http://localhost:8000/api/admin/missing/")
      .then((res) => setMissing(res.data))
      .catch((err) => console.error(err));
  }, []);

  return (
    <div style={{ padding: 40 }}>
      <h1>Admin Dashboard</h1>

      <h2>Missing Persons</h2>

      {missing.length === 0 ? (
        <p>No records found</p>
      ) : (
        missing.map((m) => (
          <div key={m.id} style={{ marginBottom: 10 }}>
            <b>{m.name}</b> — {m.status}
          </div>
        ))
      )}
    </div>
  );
}
