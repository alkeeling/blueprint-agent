import { useState } from "react";
import "./App.css";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:9999";

function App() {
  const [message, setMessage] = useState("");
  const [chat, setChat] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [rawResponse, setRawResponse] = useState(null);

  const handleSend = async () => {
    if (!message.trim() || loading) return;

    const userMessage = message.trim();
    setMessage("");
    setError("");

    // show user message immediately
    setChat((prev) => [...prev, { role: "user", content: userMessage }]);
    setLoading(true);

    try {
      const res = await fetch(`${API_BASE_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: userMessage }),
      });

      let data;
      try {
        data = await res.json();
      } catch {
        data = null;
      }

      setRawResponse(data);

      // if backend is not ready yet, fake a reply so UI still works
      const replyText =
        data?.reply ||
        "⚠️ Backend not connected yet, but the UI is working. We'll hook this up to AWS Lambda next.";

      setChat((prev) => [...prev, { role: "assistant", content: replyText }]);
    } catch (err) {
      console.error(err);
      setError("Could not reach the API. This is expected until the backend is deployed.");
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="app">
      <div className="app-inner">
        <header className="app-header">
          <h1>Blueprint Agent</h1>
          <p>Local chat UI – backend coming soon</p>
        </header>

        <main className="app-main">
          <section className="chat-panel">
            <div className="chat-window">
              {chat.length === 0 && (
                <div className="chat-empty">
                  Type a message below and hit “Send”.
                </div>
              )}

              {chat.map((m, idx) => (
                <div
                  key={idx}
                  className={`chat-message chat-${m.role}`}
                >
                  <strong>{m.role === "user" ? "You" : "Agent"}</strong>
                  <p>{m.content}</p>
                </div>
              ))}

              {loading && (
                <div className="chat-message chat-assistant">
                  <strong>Agent</strong>
                  <p>Thinking…</p>
                </div>
              )}
            </div>

            <div className="input-row">
              <textarea
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask something or paste text here…"
              />
              <button onClick={handleSend} disabled={loading || !message.trim()}>
                {loading ? "Sending…" : "Send"}
              </button>
            </div>

            {error && <div className="error-banner">{error}</div>}
          </section>

          <section className="json-panel">
            <h2>Raw response JSON</h2>
            <pre>
              {rawResponse ? JSON.stringify(rawResponse, null, 2) : "No responses yet."}
            </pre>
          </section>
        </main>
      </div>
    </div>
  );
}

export default App;
