import axios from "axios";
const api = axios.create({ baseURL: "http://localhost:8000/api" });
export function setAuthToken(token) {
  if (token) {
    api.defaults.headers.common.Authorization = `Bearer ${token}`;
    localStorage.setItem("token", token);
  } else {
    delete api.defaults.headers.common.Authorization;
    localStorage.removeItem("token");
  }
}
const t = localStorage.getItem("token");
if (t) api.defaults.headers.common.Authorization = `Bearer ${t}`;
export default api;
