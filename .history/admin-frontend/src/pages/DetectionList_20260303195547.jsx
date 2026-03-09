// pages/DetectionList.jsx
import { useEffect, useState } from "react";
import axios from "axios";
import { getLocationById, getAllLocations } from '../config/cctvLocations';
import StatusBadge from '../components/StatusBadge';

const API = "http://localhost:8000/api";

export default function DetectionList() {
  const [reports, setReports] = useState([]);
  const [filteredReports, setFilteredReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');
  const [locationFilter, setLocationFilter] = useState('all');

  useEffect(() => {
    fetchReports();
    const interval = setInterval(fetchReports, 5000); // Auto-refresh every 5 seconds
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    applyFilters();
  }, [reports, filter, locationFilter]);

  const fetchReports = async () => {
    try {
      const response = await axios.get(`${API}/admin/get-reports/`);
      setReports(response.data || []);
    } catch (error) {
      console.error('Error fetching reports:', error);
    } finally {
      setLoading(false);
    }
  };

  const applyFilters = () => {
    let filtered = [...reports];

    if (filter !== 'all') {
      filtered = filtered.filter(r => {
        const status = (r.status || '').toLowerCase();
        return status.includes(filter);
      });
    }

    if (locationFilter !== 'all') {
      filtered = filtered.filter(r => {
        const locationId = r.last_seen_location_id || r.lastSeenLocationId;
        return locationId === locationFilter;
      });
    }

    setFilteredReports(filtered);
  };

  const getLocationFromReport = (report) => {
    const locationId = report.last_seen_location_id || report.lastSeenLocationId;
    const location = getLocationById(locationId);
    return location?.name || report.last_seen_location || 'Unknown';
  };

  const stats = {
    total: reports.length,
    pending: reports.filter(r => (r.status || '').toLowerCase().includes('pending')).length,
    processing: reports.filter(r => (r.status || '').toLowerCase().includes('processing')).length,
    found: reports.filter(r => (r.status || '').toLowerCase().includes('found')).length,
  };

  return (
    <div style={{ minHeight: "100vh", background: "#0f172a", padding: "32px", fontFamily: "'Segoe UI', sans-serif", color: "#fff" }}>
      
      <div style={{ marginBottom: "28px" }}>
        <h1 style={{ fontSize: "28px", fontWeight: "800", margin: "0 0 4px" }}>📋 Missing Person Reports</h1>
        <p style={{ color: "rgba