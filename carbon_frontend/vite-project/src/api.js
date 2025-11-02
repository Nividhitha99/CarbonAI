import axios from "axios";

const API_BASE = "http://127.0.0.1:5000";

export const fetchSnapshot = async () => {
  const response = await axios.get(`${API_BASE}/api/snapshot`);
  return response.data;
};
