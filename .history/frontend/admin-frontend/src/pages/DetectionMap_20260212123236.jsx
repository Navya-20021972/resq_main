import { useEffect, useState } from "react";
import axios from "axios";
import MapView from "../components/MapView";

const DetectionMap = () => {
  const [detections, setDetections] = useState([]);

  useEffect(() => {
    axios.get("http://127.0.0.1:8000/api/admin/detections/")
      .then(res => setDetections(res.data))
      .catch(() => alert("Error loading detections"));
  }, []);

  return (
    <div>
      <h2 className="text-xl font-bold">Live Detection Map</h2>
      <MapView detections={detections} />
    </div>
  );
};

export default DetectionMap;
