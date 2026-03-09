import { useEffect, useState } from "react";
import axios from "axios";

export default function AdminDashboard() {
  const [missing, setMissing] = useState([]);
  const [loading, setLoading] = useState(true);

  // 🔐 Admin auth check
  useEffect(() => {
    const admin = localStorage.getItem("admin");
    if (!admin) {
      window.location.href = "/admin/login";
    }
  }, []);

  // 📡 Fetch missing persons
  useEffect(() => {
    axios
      .get("http://127.0.0.1:8000/api/missing-persons/")
      .then((res) => {
        setMissing(res.data);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Error fetching missing persons:", err);
        setLoading(false);
      });
  }, []);

  return (
    <div style={{ padding: 40 }}>
      <h1>Admin Dashboard</h1>

      <h2>Missing Persons</h2>

      {loading ? (
        <p>Loading...</p>
      ) : missing.length === 0 ? (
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
