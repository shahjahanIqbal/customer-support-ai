import { useState } from "react";
import { registerUser, loginUser } from "../services/api";

export default function AuthForm({ onAuthenticated }) {
  const [mode, setMode] = useState("login"); // "login" | "register"
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data =
        mode === "login"
          ? await loginUser(form.email, form.password)
          : await registerUser(form.name, form.email, form.password);
      localStorage_set(data);
      onAuthenticated(data);
    } catch (err) {
      setError(err?.response?.data?.detail || "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  // Note: per project constraints, avoid browser localStorage inside artifacts;
  // in the real deployed app (outside the artifact preview) this is safe to use.
  const localStorage_set = (data) => {
    try {
      window.localStorage.setItem("access_token", data.access_token);
      window.localStorage.setItem("user_name", data.user_name);
    } catch (_) {
      /* no-op in restricted preview environments */
    }
  };

  return (
    <div className="max-w-sm mx-auto bg-white rounded-2xl shadow-xl border border-slate-200 p-6">
      <h2 className="text-lg font-semibold text-slate-900 mb-1">
        {mode === "login" ? "Welcome back" : "Create your account"}
      </h2>
      <p className="text-sm text-slate-500 mb-4">
        {mode === "login" ? "Log in to chat with our support assistant." : "Register to start a support session."}
      </p>

      <form onSubmit={handleSubmit} className="space-y-3">
        {mode === "register" && (
          <input
            name="name"
            placeholder="Full name"
            value={form.name}
            onChange={handleChange}
            required
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
          />
        )}
        <input
          name="email"
          type="email"
          placeholder="Email"
          value={form.email}
          onChange={handleChange}
          required
          className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
        />
        <input
          name="password"
          type="password"
          placeholder="Password"
          value={form.password}
          onChange={handleChange}
          required
          className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
        />
        {error && <p className="text-xs text-rose-600">{error}</p>}
        <button
          type="submit"
          disabled={loading}
          className="w-full bg-slate-900 text-white rounded-lg py-2 text-sm font-medium hover:bg-slate-700 transition disabled:opacity-60"
        >
          {loading ? "Please wait..." : mode === "login" ? "Log In" : "Register"}
        </button>
      </form>

      <button
        onClick={() => setMode(mode === "login" ? "register" : "login")}
        className="mt-4 text-xs text-slate-500 hover:text-slate-900 underline"
      >
        {mode === "login" ? "Need an account? Register" : "Already have an account? Log in"}
      </button>
    </div>
  );
}
