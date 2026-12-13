import { useState, useRef, useEffect } from "react";
import { sendChat } from "./api.js";

export default function Chatbot({ cvId }) {
  const [messages, setMessages] = useState([
    { from: "bot", text: "Hi! Upload your CV, then ask: 'my skills', 'recommend jobs', or 'what should I learn'." },
  ]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const endRef = useRef(null);

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  async function send() {
    const text = input.trim();
    if (!text || busy) return;
    setMessages((m) => [...m, { from: "me", text }]);
    setInput("");
    setBusy(true);
    try {
      const { reply } = await sendChat(text, cvId);
      setMessages((m) => [...m, { from: "bot", text: reply }]);
    } catch {
      setMessages((m) => [...m, { from: "bot", text: "Server error. Try again." }]);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="card">
      <h2>Chatbot</h2>
      <div className="chat">
        {messages.map((m, i) => (
          <div key={i} className={`bubble ${m.from}`}>{m.text}</div>
        ))}
        <div ref={endRef} />
      </div>
      <div className="row">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
          placeholder="Ask something..."
        />
        <button onClick={send} disabled={busy}>Send</button>
      </div>
    </div>
  );
}
