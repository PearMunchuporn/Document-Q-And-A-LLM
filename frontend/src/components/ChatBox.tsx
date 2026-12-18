import { useState } from "react";
import { askQuestion } from "../lib/api";
import type { Source } from "../types";
import Sources from "./Sources";

type Props = { documentId: string };

export default function ChatBox({ documentId }: Props) {
  const [question, setQuestion] = useState("");
  const [topK, setTopK] = useState(2);
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState<Source[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    if (!question.trim() || loading) return;

    setLoading(true);
    setError("");
    setAnswer("");
    setSources([]);

    try {
      await askQuestion(
        { document_id: documentId, question, top_k: topK },
        (streamEvent) => {
          if (streamEvent.type === "sources") {
            setSources(streamEvent.sources);
          } else if (streamEvent.type === "token") {
            setAnswer((previous) => previous + streamEvent.text);
          } else {
            setError(streamEvent.message);
          }
        },
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="card">
      <h2>2. Ask a question</h2>

      <form onSubmit={handleSubmit}>
        <input
          type="text"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask about information on Document"
        />
        <label className="muted">
          Pages sent to the LLM:{" "}
          <select value={topK} onChange={(event) => setTopK(Number(event.target.value))}>
            {[1, 2, 3, 4].map((n) => (
              <option key={n} value={n}>{n}</option>
            ))}
          </select>
        </label>
        <button type="submit" disabled={loading || !question.trim()}>
          {loading ? "Thinking..." : "Ask"}
        </button>
      </form>

      {error && <p className="error">{error}</p>}

      {(answer || loading) && (
        <div>
          <h3>Answer</h3>
          <p className="answer">{answer || "..."}</p>
        </div>
      )}

      <Sources sources={sources} />
    </section>
  );
}