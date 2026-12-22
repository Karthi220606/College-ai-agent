import { useEffect, useRef, useState } from "react";
import { sendMessage } from "./api.js";

const SUGGESTIONS = {
  student: [
    "Which canteen is famous for egg puffs?",
    "Price of biriyani in Foodie",
    "How do I walk from Main Entrance to the CSE Lab?",
    "Where are first year classes held?",
    "Get Assignment 1 for Machine Learning",
    "What is the 4th year fee for CSE?",
  ],
  staff: [
    "Show the menu of Shoba canteen",
    "Where is the Principal's office?",
    "Who is the CSE HOD?",
    "How many canteens are there?",
    "Directions from Main Entrance to Abdul Kalam Auditorium",
    "Which departments are opposite N Block?",
  ],
};

// Turns **bold**, `code`, "* item" bullets and "### heading" into clean formatted text
function renderText(raw) {
  const text = raw
    .replace(/^\s*#{1,6}\s+(.+)$/gm, "**$1**")
    .replace(/^\s*[*-]\s+/gm, "\u2022 ");
  return text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g).map((part, i) => {
    if (part.startsWith("**") && part.endsWith("**") && part.length > 4)
      return <strong key={i}>{part.slice(2, -2)}</strong>;
    if (part.startsWith("`") && part.endsWith("`") && part.length > 2)
      return <code key={i}>{part.slice(1, -1)}</code>;
    return part;
  });
}

export default function Chat({ user, onLogout }) {
  const greeting = `Vanakkam, ${user.name}. I am the HICET campus assistant. How can I help you today?`;
  const [messages, setMessages] = useState([{ role: "bot", text: greeting }]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const endRef = useRef(null);

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages, loading]);

  const ask = async (text) => {
    const q = text.trim();
    if (!q || loading) return;
    setMessages((m) => [...m, { role: "user", text: q }]);
    setInput("");
    setLoading(true);
    try {
      const reply = await sendMessage(q);
      setMessages((m) => [...m, { role: "bot", text: reply || "I could not find an answer for that." }]);
    } catch (err) {
      setMessages((m) => [...m, {
        role: "bot", error: true,
        text: "Could not reach the server. Check that the backend is running on port 8000 and try again.",
      }]);
    } finally { setLoading(false); }
  };

  return (
    <div className="chat-shell">
      <aside className="side">
        <div className="side-head">
          <div className="crest small" aria-hidden="true">H</div>
          <div><strong>HICET</strong><span>Campus Assistant</span></div>
        </div>
        <h3>Try asking</h3>
        <ul>
          {SUGGESTIONS[user.role].map((s) => (
            <li key={s}><button onClick={() => ask(s)}>{s}</button></li>
          ))}
        </ul>
        <div className="side-foot">
          <div className="who">
            <span className={`badge ${user.role}`}>{user.role === "student" ? "Student" : "Staff"}</span>
            <small>{user.email}</small>
          </div>
          <button className="ghost" onClick={onLogout}>Sign out</button>
        </div>
      </aside>

      <main className="chat">
        <header><h2>Ask the campus assistant</h2></header>

        <div className="log" aria-live="polite">
          {messages.map((m, i) => (
            <div key={i} className={`row ${m.role}`}>
              <div className={`bubble ${m.role}${m.error ? " err" : ""}`}>{m.role === "bot" ? renderText(m.text) : m.text}</div>
            </div>
          ))}
          {loading && (
            <div className="row bot">
              <div className="bubble bot typing" aria-label="Assistant is typing"><i /><i /><i /></div>
            </div>
          )}
          <div ref={endRef} />
        </div>

        <form className="composer" onSubmit={(e) => { e.preventDefault(); ask(input); }}>
          <input value={input} onChange={(e) => setInput(e.target.value)}
            placeholder="Type your question" aria-label="Your question" />
          <button className="primary" type="submit" disabled={loading || !input.trim()}>Send</button>
        </form>
      </main>
    </div>
  );
}
