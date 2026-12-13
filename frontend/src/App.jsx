import { useState, useRef, useEffect } from "react";
import "./App.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

// Topic chips in the sidebar: label -> question to ask
const TOPICS = [
  { label: "Down payment", question: "How much should I put down on a house?" },
  { label: "Closing costs", question: "What are closing costs?" },
  { label: "Escrow", question: "What is escrow?" },
  { label: "Credit", question: "How does my credit score affect my mortgage?" },
  { label: "Loan types", question: "What is the difference between a fixed rate and an adjustable rate?" },
  { label: "Trouble paying", question: "What happens if I can't pay my mortgage?" },
];

function isOutsideToolkit(text) {
  const t = text.toLowerCase();
  return t.includes("couldn't find") || t.includes("could not find");
}

function Feedback({ chatId }) {
  const [choice, setChoice] = useState(null);

  async function send(value) {
    setChoice(value);
    await fetch(`${API_URL}/feedback`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chat_id: chatId, value }),
    });
  }

  return (
    <div className="feedback">
      <button className={choice === "up" ? "active" : ""} onClick={() => send("up")} disabled={choice !== null}>▲</button>
      <button className={choice === "down" ? "active" : ""} onClick={() => send("down")} disabled={choice !== null}>▼</button>
    </div>
  );
}

function Answer({ msg, onOpenSource }) {
  if (isOutsideToolkit(msg.text)) {
    return (
      <div className="outside">
        <div className="label outside-label">Outside the toolkit</div>
        <p>{msg.text}</p>
      </div>
    );
  }

  // One chip per page (the same page can appear in two chunks)
  const pages = [...new Set(msg.sources.map((s) => s.page))];

  return (
    <div className="answer">
      <div className="label">Answer{msg.topic && ` · ${msg.topic.replace("_", " ")}`}</div>
      <p>{msg.text}</p>
      <div className="answer-footer">
        <div className="sources">
          <span>Sources</span>
          {pages.map((page) => (
            <button key={page} className="page-chip" onClick={() => onOpenSource(msg, page)}>
              p. {page}
            </button>
          ))}
        </div>
        <Feedback chatId={msg.id} />
      </div>
    </div>
  );
}

function SourcePanel({ source, onClose }) {
  return (
    <aside className="source-panel">
      <div className="panel-header">
        <span className="label">Source · Page {source.page}</span>
        <button className="close" onClick={onClose}>✕</button>
      </div>
      <div className="label">Matched passage</div>
      {source.passages.map((text, i) => (
        <blockquote key={i}>{text}...</blockquote>
      ))}
      <p className="citation">CFPB, <em>Your Home Loan Toolkit</em></p>
    </aside>
  );
}

export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [openSource, setOpenSource] = useState(null);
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
      setMessages((prev) => [...prev, {
        role: "assistant", text: data.answer, sources: data.sources,
        id: data.id, topic: data.topic,
      }]);
    } catch {
      setMessages((prev) => [...prev, { role: "error", text: "Something went wrong. Is the API running?" }]);
    } finally {
      setLoading(false);
    }
  }

  function openPage(msg, page) {
    const passages = msg.sources.filter((s) => s.page === page).map((s) => s.text);
    setOpenSource({ page, passages });
  }

  function newQuestion() {
    setMessages([]);
    setOpenSource(null);
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <h1>Mortgage Doc Assistant</h1>
        <div className="label">CFPB Home Loan Toolkit</div>
        <button className="new-btn" onClick={newQuestion}>New question</button>
        <div className="label topics-label">Topics</div>
        <div className="chips">
          {TOPICS.map((t) => (
            <button key={t.label} className="chip" onClick={() => ask(t.question)}>{t.label}</button>
          ))}
        </div>
        <p className="disclaimer">
          Educational only. Answers come solely from the CFPB toolkit. This is not
          financial advice. Please don't share personal information.
        </p>
      </aside>

      <main className="chat">
        <header className="chat-header">
          <h2>Ask about your home loan</h2>
          <span className="grounded">● Grounded in 1 source · 28 pages</span>
        </header>

        <div className="messages">
          {messages.length === 0 && (
            <div className="empty">
              <h3>What would you like to know?</h3>
              <p>Pick a topic on the left or type a question below.</p>
            </div>
          )}
          {messages.map((m, i) =>
            m.role === "user" ? <div key={i} className="user-msg">{m.text}</div>
            : m.role === "error" ? <div key={i} className="error">{m.text}</div>
            : <Answer key={i} msg={m} onOpenSource={openPage} />
          )}
          {loading && <div className="label searching">Searching the toolkit…</div>}
          <div ref={bottomRef} />
        </div>

        <form className="input-bar" onSubmit={(e) => { e.preventDefault(); ask(input); }}>
          <input value={input} onChange={(e) => setInput(e.target.value)}
            placeholder="e.g. When do I get my Closing Disclosure?" />
          <button type="submit" disabled={loading}>Ask</button>
        </form>
      </main>

      {openSource && <SourcePanel source={openSource} onClose={() => setOpenSource(null)} />}
    </div>
  );
}
