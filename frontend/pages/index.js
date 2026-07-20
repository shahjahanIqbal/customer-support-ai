import { useState, useEffect } from "react";
import AuthForm from "../components/AuthForm";
import ChatWindow from "../components/ChatWindow";

function generateSessionId() {
  return "session-" + Math.random().toString(36).slice(2, 11);
}

export default function Home() {
  const [user, setUser] = useState(null);
  const [sessionId] = useState(generateSessionId);

  useEffect(() => {
    try {
      const name = window.localStorage.getItem("user_name");
      if (name) setUser({ user_name: name });
    } catch (_) {
      /* no-op */
    }
  }, []);

  const handleLogout = () => {
    try {
      window.localStorage.removeItem("access_token");
      window.localStorage.removeItem("user_name");
    } catch (_) {}
    setUser(null);
  };

  return (
    <main className="min-h-screen flex flex-col items-center justify-center gap-6 py-10 px-4">
      <div className="text-center">
        <h1 className="text-2xl font-bold text-slate-900">Multi-Agent AI Customer Support</h1>
        <p className="text-slate-500 text-sm mt-1">TechMart Electronics · Powered by RAG + specialized AI agents</p>
      </div>

      {user ? (
        <>
          <div className="w-full max-w-2xl flex justify-between items-center text-sm text-slate-500">
            <span>Signed in as <strong>{user.user_name}</strong></span>
            <button onClick={handleLogout} className="underline hover:text-slate-900">Log out</button>
          </div>
          <ChatWindow sessionId={sessionId} />
        </>
      ) : (
        <AuthForm onAuthenticated={(data) => setUser({ user_name: data.user_name })} />
      )}
    </main>
  );
}
