import { useState, useRef, useEffect } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";
const EXAMPLES = [
  "What is escrow?",
  "How much should I put down on a house?",
  "What are closing costs?",
  "What happens if I can't pay my mortgage?",
];

function Sources({ sources }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="sources">
      <button className="link" onClick={() => setOpen(!open)}>
        {open ? "Hide sources" : `Show sources (${sources.length})`}
      </button>
      {open &&
        sources.map((s, i) => (
          <div key={i} className="source-card">
            <div className="source-top">
              <span className="badge">Page {s.page}</span>
              <span className="score">match {s.score}</span>
            </div>
            <p>{s.text}...</p>
          </div>
        ))}
    </div>
  );
}

function Feedback({ chatId }) {
  const [sent, setSent] = useState(false);

  async function send(value) {
    setSent(true);
    await fetch(`${API_URL}/feedback`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chat_id: chatId, value }),
    });
  }

  if (sent) return <p className="thanks">Thanks for the feedback!</p>;
  return (
    <div className="feedback">
      <span>Was this helpful?</span>
      <button onClick={() => send("up")}>👍</button>
      <button onClick={() => send("down")}>👎</button>
    </div>
  );
}

function Message({ msg }) {
  return (
    <div className={`message ${msg.role}`}>
      <div className="bubble">
        <p>{msg.text}</p>
        {msg.sources && <Sources sources={msg.sources} />}
        {msg.id && <Feedback chatId={msg.id} />}
      </div>
    </div>
  );
}

export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function ask(question) {
    if (question.trim().length < 3 || loading) return;
    setMessages((prev) => [...prev, { role: "user", text: question }]);
    setInput("");
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      if (!res.ok) throw new Error("Request failed");
      const data = await res.json();
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: data.answer, sources: data.sources, id: data.id },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: "Sorry, something went wrong. Is the API running?" },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(e) {
    e.preventDefault();
    ask(input);
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <h1>🏠 Mortgage Doc Assistant</h1>
        <p className="subtitle">
          Answers come only from the CFPB <em>Your Home Loan Toolkit</em>, with page citations.
        </p>
        <h2>Try asking</h2>
        {EXAMPLES.map((ex) => (
          <button key={ex} className="example" onClick={() => ask(ex)}>
            {ex}
          </button>
        ))}
        <p className="note">Demo only. Please don't enter personal information.</p>
      </aside>

      <main className="chat">
        <div className="messages">
          {messages.length === 0 && (
            <div className="empty">
              <h2>Ask anything about buying a home</h2>
              <p>Pick an example on the left or type your own question below.</p>
            </div>
          )}
          {messages.map((m, i) => (
            <Message key={i} msg={m} />
          ))}
          {loading && (
            <div className="message assistant">
              <div className="bubble typing">Searching the document…</div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <form className="input-bar" onSubmit={handleSubmit}>
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about home loans..."
          />
          <button type="submit" disabled={loading}>
            Send
          </button>
        </form>
      </main>
    </div>
  );
}
