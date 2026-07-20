import { useState, useCallback } from "react";
import { sendMessage } from "../services/api";

export default function useChat(sessionId) {
  const [messages, setMessages] = useState([]);
  const [isTyping, setIsTyping] = useState(false);

  const send = useCallback(
    async (text) => {
      if (!text.trim()) return;
      setMessages((prev) => [...prev, { role: "user", text }]);
      setIsTyping(true);
      try {
        const data = await sendMessage(sessionId, text);
        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            text: data.response,
            intents: data.intents,
            agents: data.agents_invoked,
            sources: data.retrieved_sources,
            escalated: data.escalated,
          },
        ]);
      } catch (err) {
        setMessages((prev) => [
          ...prev,
          { role: "assistant", text: "Sorry, something went wrong reaching the support assistant." },
        ]);
      } finally {
        setIsTyping(false);
      }
    },
    [sessionId]
  );

  return { messages, isTyping, send };
}
