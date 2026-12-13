import { useEffect, useMemo, useState } from "react";
import "./App.css";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request(path, options) {
  const response = await fetch(`${API_URL}${path}`, options);
  if (response.status === 204) return null;
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.detail || "Request failed");
  return body;
}

function CitationList({ citations, onSelect }) {
  if (!citations?.length) return null;
  return <div className="citations">{citations.map((citation) => <button key={citation.chunk_id} onClick={() => onSelect(citation)}>{citation.file_path}:{citation.start_line}-{citation.end_line}</button>)}</div>;
}

function App() {
  const [repositories, setRepositories] = useState([]);
  const [selectedId, setSelectedId] = useState("");
  const [repositoryUrl, setRepositoryUrl] = useState("");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [sources, setSources] = useState([]);
  const [architecture, setArchitecture] = useState(null);
  const [activeTab, setActiveTab] = useState("chat");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const selectedRepository = useMemo(() => repositories.find((repository) => repository.id === selectedId), [repositories, selectedId]);

  async function refreshRepositories() {
    try {
      const items = await request("/repositories");
      setRepositories(items); setSelectedId((current) => current || items[0]?.id || "");
    } catch { setError("Backend is unavailable. Start Docker/Qdrant and the FastAPI service."); }
  }
  function selectRepository(repositoryId) {
    setSelectedId(repositoryId); setMessages([]); setSources([]); setArchitecture(null);
    if (repositoryId) void loadHistory(repositoryId);
  }
  async function loadHistory(repositoryId) {
    try {
      const history = await request(`/repositories/${repositoryId}/history`);
      setMessages(history.flatMap((entry) => [
        { role: "user", content: entry.question },
        { role: "assistant", content: entry.answer, citations: entry.citations, retrieval_mode: entry.retrieval_mode, generation_note: entry.generation_note },
      ]));
    } catch (err) { setError(err.message); }
  }
  useEffect(() => {
    let active = true;
    async function loadInitialRepositories() {
      try {
        const items = await request("/repositories");
        if (active) { setRepositories(items); setSelectedId((current) => current || items[0]?.id || ""); }
      } catch { if (active) setError("Backend is unavailable. Start Docker/Qdrant and the FastAPI service."); }
    }
    void loadInitialRepositories();
    return () => { active = false; };
  }, []);

  async function indexRepository(event) {
    event.preventDefault(); if (!repositoryUrl.trim()) return;
    setBusy(true); setError("");
    try {
      const repository = await request("/repositories", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ url: repositoryUrl }) });
      await refreshRepositories(); selectRepository(repository.id); setRepositoryUrl("");
      if (repository.status === "failed") setError(repository.error || "Indexing failed.");
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  }

  async function askQuestion(event) {
    event.preventDefault(); if (!question.trim() || !selectedId) return;
    const askedQuestion = question; setQuestion(""); setBusy(true); setError("");
    setMessages((items) => [...items, { role: "user", content: askedQuestion }]);
    try {
      const response = await request("/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ repository_id: selectedId, question: askedQuestion, use_graph_context: true }) });
      setMessages((items) => [...items, { role: "assistant", ...response }]);
    } catch (err) { setError(err.message); setMessages((items) => items.slice(0, -1)); } finally { setBusy(false); }
  }

  async function showSource(citation) {
    if (!selectedId) return; setBusy(true); setError("");
    try { setSources(await request(`/repositories/${selectedId}/sources?file_path=${encodeURIComponent(citation.file_path)}`)); setActiveTab("code"); }
    catch (err) { setError(err.message); } finally { setBusy(false); }
  }
  async function showArchitecture() {
    if (!selectedId || architecture) { setActiveTab("architecture"); return; }
    setBusy(true); setError("");
    try { setArchitecture(await request(`/repositories/${selectedId}/architecture`)); setActiveTab("architecture"); }
    catch (err) { setError(err.message); } finally { setBusy(false); }
  }

  return <main className="app-shell">
    <header><div><p className="eyebrow">REPOSITORY INTELLIGENCE</p><h1>AI Codebase Assistant</h1></div><span className={`status ${selectedRepository?.status || "offline"}`}>{selectedRepository?.status || "No repository"}</span></header>
    <section className="repository-bar"><form onSubmit={indexRepository}><input value={repositoryUrl} onChange={(event) => setRepositoryUrl(event.target.value)} placeholder="https://github.com/owner/repository" type="url" /><button disabled={busy}>{busy ? "Working…" : "Index repository"}</button></form><select value={selectedId} onChange={(event) => selectRepository(event.target.value)} aria-label="Active repository"><option value="">Select a repository</option>{repositories.map((repository) => <option key={repository.id} value={repository.id}>{repository.name} · {repository.status}</option>)}</select></section>
    {selectedRepository && <section className="stats"><span><b>{selectedRepository.total_files}</b> files</span><span><b>{selectedRepository.total_chunks}</b> chunks</span><span><b>{selectedRepository.total_imports}</b> imports</span><span><b>{selectedRepository.total_function_calls}</b> calls</span></section>}
    {error && <p className="error">{error}</p>}
    <nav><button className={activeTab === "chat" ? "active" : ""} onClick={() => setActiveTab("chat")}>Chat</button><button className={activeTab === "code" ? "active" : ""} onClick={() => setActiveTab("code")}>Code explorer</button><button className={activeTab === "architecture" ? "active" : ""} onClick={showArchitecture}>Architecture</button></nav>
    {activeTab === "chat" && <section className="panel chat-panel"><div className="conversation">{!messages.length && <div className="empty"><h2>Ask about this codebase</h2><p>Try “How does authentication work?” or “Which files handle API routes?”</p></div>}{messages.map((message, index) => <article className={`message ${message.role}`} key={`${message.role}-${index}`}><p className="message-label">{message.role === "user" ? "You" : `Assistant · ${message.retrieval_mode}`}</p><div className="message-content">{message.content}</div>{message.generation_note && <p className="generation-note">{message.generation_note}</p>}<CitationList citations={message.citations} onSelect={showSource} /></article>)}</div><form className="ask-form" onSubmit={askQuestion}><textarea value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Ask a question about the selected repository…" disabled={!selectedId || busy} /><button disabled={!selectedId || busy || !question.trim()}>Send</button></form></section>}
    {activeTab === "code" && <section className="panel code-panel">{sources.length ? sources.map((source) => <article className="source" key={`${source.file_path}-${source.start_line}`}><h2>{source.file_path} <small>lines {source.start_line}-{source.end_line}</small></h2><pre><code>{source.code}</code></pre></article>) : <div className="empty"><h2>No source selected</h2><p>Open a citation from a chat answer to inspect the retrieved code.</p></div>}</section>}
    {activeTab === "architecture" && <section className="panel architecture-panel">{!architecture ? <div className="empty"><h2>Architecture not loaded</h2><p>Select a repository, then open this view.</p></div> : <><div className="architecture-stats"><span>{architecture.total_files} files</span><span>{architecture.total_imports} dependency edges</span><span>{architecture.total_function_calls} resolved function calls</span></div><h2>File dependencies</h2><div className="edge-list">{architecture.dependency_edges.length ? architecture.dependency_edges.map((edge, index) => <p key={`${edge.source_file}-${index}`}><code>{edge.source_file}</code><i> imports </i><code>{edge.target_file}</code></p>) : <p>No internal dependencies were resolved.</p>}</div><h2>Function calls</h2><div className="edge-list">{architecture.function_edges.length ? architecture.function_edges.map((edge) => <p key={`${edge.source_chunk_id}-${edge.target_chunk_id}-${edge.line}`}><code>{edge.source_name}</code><i> calls </i><code>{edge.target_name}</code> <small>{edge.source_file}:{edge.line}</small></p>) : <p>No resolved internal calls were found.</p>}</div></>}</section>}
  </main>;
}
export default App;
