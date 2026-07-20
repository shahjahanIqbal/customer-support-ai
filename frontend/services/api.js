import axios from "axios";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000",
});

export const registerUser = (name, email, password) =>
  api.post("/api/auth/register", { name, email, password }).then((r) => r.data);

export const loginUser = (email, password) =>
  api.post("/api/auth/login", { email, password }).then((r) => r.data);

export const sendMessage = (sessionId, message) =>
  api.post("/api/chat/message", { session_id: sessionId, message }).then((r) => r.data);

export const getHistory = (sessionId) =>
  api.get(`/api/chat/history/${sessionId}`).then((r) => r.data);

export default api;
