import { useEffect, useMemo, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import "./App.css";

const API_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/, "");

async function request(path, options = {}) {
  const { timeoutMs = 60_000, ...fetchOptions } = options;
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), timeoutMs);

  let response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      ...fetchOptions,
      signal: controller.signal,
    });
  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error(
        `Request timed out after ${Math.round(timeoutMs / 1000)} seconds.`,
        { cause: error },
      );
    }
    throw error;
  } finally {
    window.clearTimeout(timeoutId);
  }

  if (response.status === 204) return null;

  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = body.detail;
    const message = typeof detail === "object"
      ? detail.error?.message || detail.message
      : detail;
    throw new Error(message || `Request failed (${response.status})`);
  }
  return body;
}

function Icon({ name, size = 20 }) {
  const paths = {
    chat: <><path d="M21 15a4 4 0 0 1-4 4H8l-5 3 1.7-5.1A8 8 0 0 1 3 12V7a4 4 0 0 1 4-4h10a4 4 0 0 1 4 4Z" /><path d="M8 10h8M8 14h5" /></>,
    code: <><path d="m8 9-4 3 4 3M16 9l4 3-4 3M14 5l-4 14" /></>,
    architecture: <><rect x="3" y="3" width="7" height="7" rx="1" /><rect x="14" y="3" width="7" height="7" rx="1" /><rect x="8.5" y="14" width="7" height="7" rx="1" /><path d="M6.5 10v2.5h5M17.5 10v2.5h-5" /></>,
    plus: <><path d="M12 5v14M5 12h14" /></>,
    search: <><circle cx="11" cy="11" r="7" /><path d="m20 20-4-4" /></>,
    send: <><path d="m22 2-7 20-4-9-9-4Z" /><path d="M22 2 11 13" /></>,
    close: <><path d="m6 6 12 12M18 6 6 18" /></>,
    menu: <><path d="M4 7h16M4 12h16M4 17h16" /></>,
    folder: <><path d="M3 6a2 2 0 0 1 2-2h5l2 3h7a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z" /></>,
    spark: <><path d="m12 3 1.4 4.1L17 9l-3.6 1.9L12 15l-1.4-4.1L7 9l3.6-1.9Z" /><path d="m5 15 .8 2.2L8 18l-2.2.8L5 21l-.8-2.2L2 18l2.2-.8ZM19 14l.6 1.4L21 16l-1.4.6L19 18l-.6-1.4L17 16l1.4-.6Z" /></>,
    chevron: <path d="m9 18 6-6-6-6" />,
    copy: <><rect x="8" y="8" width="12" height="12" rx="2" /><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2" /></>,
    refresh: <><path d="M20 11a8 8 0 1 0-2.3 5.7" /><path d="M20 4v7h-7" /></>,
    trash: <><path d="M4 7h16M9 7V4h6v3M7 7l1 14h8l1-14M10 11v6M14 11v6" /></>,
  };

  return (
    <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      {paths[name]}
    </svg>
  );
}

function HighlightedCode({ code }) {
  const tokenPattern = /(\/\/.*|#.*|"(?:\\.|[^"])*"|'(?:\\.|[^'])*'|`(?:\\.|[^`])*`|\b(?:async|await|break|class|const|continue|def|else|export|extends|for|from|function|if|import|interface|let|new|return|try|while|with|yield)\b|\b\d+(?:\.\d+)?\b)/g;
  const parts = code.split(tokenPattern);

  function tokenClass(token) {
    if (/^\/\/|^#/.test(token)) return "token-comment";
    if (/^["'`]/.test(token)) return "token-string";
    if (/^\d/.test(token)) return "token-number";
    return "token-keyword";
  }

  return (
    <code>
      {parts.map((part, index) => {
        tokenPattern.lastIndex = 0;
        return part && tokenPattern.test(part)
          ? <span className={tokenClass(part)} key={`${part}-${index}`}>{part}</span>
          : <span key={`${part}-${index}`}>{part}</span>;
      })}
    </code>
  );
}

function ArchitectureGraph({ architecture }) {
  const [selectedNode, setSelectedNode] = useState(null);
  const graph = useMemo(() => {
    const nodeMap = new Map();
    const edges = [];
    const addNode = (key, label, kind) => {
      if (!nodeMap.has(key)) nodeMap.set(key, { key, label, kind });
    };

    for (const edge of architecture.dependency_edges) {
      const sourceKey = `file:${edge.source_file}`;
      const targetKey = `file:${edge.target_file}`;
      addNode(sourceKey, edge.source_file, "file");
      addNode(targetKey, edge.target_file, "file");
      edges.push({ sourceKey, targetKey, kind: "imports" });
    }

    for (const edge of architecture.function_edges) {
      const sourceKey = `function:${edge.source_name}`;
      const targetKey = `function:${edge.target_name}`;
      addNode(sourceKey, edge.source_name, "function");
      addNode(targetKey, edge.target_name, "function");
      edges.push({ sourceKey, targetKey, kind: "calls" });
    }

    const nodes = [...nodeMap.values()];
    const columns = 5;
    const positions = {};
    nodes.forEach((node, index) => {
      positions[node.key] = {
        x: 90 + (index % columns) * 155,
        y: 65 + Math.floor(index / columns) * 90,
      };
    });

    return {
      nodes,
      edges,
      positions,
      height: Math.max(390, Math.ceil(nodes.length / columns) * 90 + 80),
    };
  }, [architecture]);

  const selected = selectedNode
    ? graph.nodes.find((node) => node.key === selectedNode)
    : null;

  return (
    <div className="graph-workspace">
      <div className="graph-toolbar">
        <span>Interactive dependency graph</span>
        {selected && <b>{selected.kind}: {selected.label}</b>}
      </div>
      <div className="graph-scroll">
        <svg viewBox={`0 0 780 ${graph.height}`} role="img" aria-label="Repository dependency graph">
          {graph.edges.map((edge, index) => {
            const source = graph.positions[edge.sourceKey];
            const target = graph.positions[edge.targetKey];
            if (!source || !target) return null;
            return (
              <line
                key={`${edge.sourceKey}-${edge.targetKey}-${index}`}
                x1={source.x}
                y1={source.y}
                x2={target.x}
                y2={target.y}
                className={`graph-edge ${edge.kind}`}
              />
            );
          })}
          {graph.nodes.map((node) => {
            const position = graph.positions[node.key];
            const active = selectedNode === node.key;
            return (
              <g
                key={node.key}
                className={`graph-node ${node.kind} ${active ? "active" : ""}`}
                transform={`translate(${position.x},${position.y})`}
                onClick={() => setSelectedNode(node.key)}
                onKeyDown={(event) => {
                  if (event.key === "Enter" || event.key === " ") setSelectedNode(node.key);
                }}
                role="button"
                tabIndex="0"
              >
                <circle r="24" />
                <text textAnchor="middle" y="4">{node.kind === "file" ? "F" : "C"}</text>
                <title>{node.label}</title>
              </g>
            );
          })}
        </svg>
      </div>
      <div className="graph-legend">
        <span><i className="file" /> File dependency</span>
        <span><i className="function" /> Function call</span>
        <small>Click a node to inspect it.</small>
      </div>
    </div>
  );
}

function StatusDot({ status }) {
  return <span className={`status-dot ${status || "offline"}`} aria-label={`Status: ${status || "offline"}`} />;
}

function CitationList({ citations, onSelect }) {
  if (!citations?.length) return null;
  return (
    <div className="citation-list">
      {citations.map((citation) => (
        <button key={citation.chunk_id} type="button" onClick={() => onSelect(citation)} title={`Open ${citation.file_path}`}>
          <Icon name="code" size={14} />
          <span>{citation.file_path}</span>
          <small>{citation.start_line}-{citation.end_line}</small>
        </button>
      ))}
    </div>
  );
}

function MarkdownContent({ content }) {
  return (
    <ReactMarkdown
      components={{
        a: ({ node, ...props }) => {
          void node;
          return <a {...props} target="_blank" rel="noreferrer" />;
        },
      }}
    >
      {content}
    </ReactMarkdown>
  );
}

function RepositoryPicker({ repositories, selectedId, onSelect, onAdd }) {
  const [query, setQuery] = useState("");
  const filtered = repositories.filter((repository) =>
    repository.name.toLowerCase().includes(query.toLowerCase()),
  );

  return (
    <div className="repository-picker">
      <div className="sidebar-heading">
        <span>Repositories</span>
        <button type="button" className="icon-button" onClick={onAdd} aria-label="Add repository"><Icon name="plus" size={18} /></button>
      </div>
      <label className="search-box">
        <Icon name="search" size={16} />
        <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search repositories" />
      </label>
      <div className="repository-list">
        {filtered.map((repository) => (
          <button
            type="button"
            className={`repository-item ${selectedId === repository.id ? "active" : ""}`}
            key={repository.id}
            onClick={() => onSelect(repository.id)}
          >
            <span className="repo-icon"><Icon name="folder" size={17} /></span>
            <span className="repo-copy"><b>{repository.name}</b><small>{repository.total_files} files · {repository.status}</small></span>
            <StatusDot status={repository.status} />
          </button>
        ))}
        {!filtered.length && <p className="sidebar-empty">No repositories found.</p>}
      </div>
    </div>
  );
}

function App() {
  const [repositories, setRepositories] = useState([]);
  const [selectedId, setSelectedId] = useState("");
  const [repositoryUrl, setRepositoryUrl] = useState("");
  const [question, setQuestion] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState([]);
  const [messages, setMessages] = useState([]);
  const [sources, setSources] = useState([]);
  const [architecture, setArchitecture] = useState(null);
  const [activeTab, setActiveTab] = useState("chat");
  const [chatBusy, setChatBusy] = useState(false);
  const [indexBusy, setIndexBusy] = useState(false);
  const [sourceBusy, setSourceBusy] = useState(false);
  const [architectureBusy, setArchitectureBusy] = useState(false);
  const [searchBusy, setSearchBusy] = useState(false);
  const [error, setError] = useState("");
  const [apiAvailable, setApiAvailable] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [showIndexForm, setShowIndexForm] = useState(false);
  const conversationRef = useRef(null);
  const selectedIdRef = useRef("");
  const historyRequestRef = useRef(0);
  const chatRequestRef = useRef(0);
  const chatInFlightRef = useRef(false);

  const selectedRepository = useMemo(
    () => repositories.find((repository) => repository.id === selectedId),
    [repositories, selectedId],
  );

  async function refreshRepositories(preferredId) {
    const items = await request("/repositories");
    setRepositories(items);
    setSelectedId((current) => {
      if (preferredId) return preferredId;
      return items.some((item) => item.id === current)
        ? current
        : items[0]?.id || "";
    });
    return items;
  }

  async function loadHistory(repositoryId) {
    const requestId = ++historyRequestRef.current;
    try {
      const history = await request(`/repositories/${repositoryId}/history`);
      if (
        requestId !== historyRequestRef.current
        || selectedIdRef.current !== repositoryId
      ) return;
      setMessages(history.flatMap((entry) => [
        { role: "user", content: entry.question },
        {
          role: "assistant",
          content: entry.answer,
          citations: entry.citations,
          retrieval_mode: entry.retrieval_mode,
          generation_note: entry.generation_note,
          provider: entry.provider,
          model: entry.model,
          generation_status: entry.generation_status,
          latency_ms: entry.latency_ms,
        },
      ]));
    } catch (err) {
      if (
        requestId === historyRequestRef.current
        && selectedIdRef.current === repositoryId
      ) {
        setError(err.message);
      }
    }
  }

  useEffect(() => {
    let active = true;
    async function loadInitialRepositories() {
      try {
        const items = await request("/repositories");
        if (!active) return;
        setRepositories(items);
        setSelectedId(items[0]?.id || "");
        selectedIdRef.current = items[0]?.id || "";
        setApiAvailable(true);
        if (items[0]?.id) void loadHistory(items[0].id);
      } catch (err) {
        if (active) {
          setApiAvailable(false);
          setError(err.message || "Backend is unavailable.");
        }
      }
    }
    void loadInitialRepositories();
    return () => { active = false; };
  }, []);

  useEffect(() => {
    if (conversationRef.current) {
      conversationRef.current.scrollTop = conversationRef.current.scrollHeight;
    }
  }, [messages]);

  function selectRepository(repositoryId) {
    historyRequestRef.current += 1;
    chatRequestRef.current += 1;
    selectedIdRef.current = repositoryId;
    setSelectedId(repositoryId);
    setChatBusy(false);
    setSourceBusy(false);
    setArchitectureBusy(false);
    setSearchBusy(false);
    chatInFlightRef.current = false;
    setMessages([]);
    setSources([]);
    setArchitecture(null);
    setSearchResults([]);
    setSearchQuery("");
    setError("");
    setSidebarOpen(false);
    if (repositoryId) void loadHistory(repositoryId);
  }

  async function indexRepository(event) {
    event.preventDefault();
    if (!repositoryUrl.trim()) return;
    setIndexBusy(true);
    setError("");
    try {
      const repository = await request("/repositories", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: repositoryUrl }),
        timeoutMs: 300_000,
      });
      await refreshRepositories(repository.id);
      selectRepository(repository.id);
      setRepositoryUrl("");
      setShowIndexForm(false);
      if (repository.status === "failed") setError(repository.error || "Indexing failed.");
    } catch (err) {
      setError(err.message);
    } finally {
      setIndexBusy(false);
    }
  }

  async function askQuestion(event) {
    event?.preventDefault?.();
    if (!question.trim() || !selectedId || chatInFlightRef.current) return;
    const askedQuestion = question.trim();
    const repositoryId = selectedId;
    const requestId = ++chatRequestRef.current;
    historyRequestRef.current += 1;
    const messageId = `${Date.now()}-${requestId}`;
    chatInFlightRef.current = true;
    setQuestion("");
    setChatBusy(true);
    setError("");
    setMessages((items) => [
      ...items,
      { id: messageId, role: "user", content: askedQuestion },
    ]);
    try {
      const response = await request("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ repository_id: repositoryId, question: askedQuestion, use_graph_context: true }),
        timeoutMs: 180_000,
      });
      if (
        requestId !== chatRequestRef.current
        || selectedIdRef.current !== repositoryId
      ) return;
      setMessages((items) => [
        ...items,
        { id: `${messageId}-answer`, role: "assistant", ...response },
      ]);
    } catch (err) {
      if (
        requestId === chatRequestRef.current
        && selectedIdRef.current === repositoryId
      ) {
        setError(err.message);
        setMessages((items) => items.filter((item) => item.id !== messageId));
      }

    } finally {
      if (
        requestId === chatRequestRef.current
        && selectedIdRef.current === repositoryId
      ) {
        setChatBusy(false);
        chatInFlightRef.current = false;
      }
    }
  }

  async function performSearch(event) {
    event.preventDefault();
    if (!selectedId || !searchQuery.trim()) return;
    const repositoryId = selectedId;
    setSearchBusy(true);
    setError("");
    try {
      const results = await request(
        `/repositories/${repositoryId}/search?q=${encodeURIComponent(searchQuery.trim())}&limit=50`,
      );
      if (selectedIdRef.current === repositoryId) setSearchResults(results);
    } catch (err) {
      if (selectedIdRef.current === repositoryId) setError(err.message);
    } finally {
      if (selectedIdRef.current === repositoryId) setSearchBusy(false);
    }
  }

  function openSearchResult(result) {
    setSources([result]);
    setActiveTab("code");
  }

  async function reindexSelectedRepository() {
    if (!selectedId) return;
    const repositoryId = selectedId;
    setIndexBusy(true);
    setError("");
    try {
      const repository = await request(
        `/repositories/${repositoryId}/reindex`,
        { method: "POST", timeoutMs: 300_000 },
      );
      await refreshRepositories(repository.id);
      selectRepository(repository.id);
      if (repository.status === "failed") {
        setError(repository.error || "Reindexing failed.");
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setIndexBusy(false);
    }
  }

  async function deleteSelectedRepository() {
    if (!selectedId) return;
    const repositoryId = selectedId;
    if (!window.confirm("Delete this repository and its indexed vectors?")) return;
    setIndexBusy(true);
    setError("");
    try {
      await request(`/repositories/${repositoryId}`, { method: "DELETE" });
      const items = await refreshRepositories();
      const nextId = items[0]?.id || "";
      selectRepository(nextId);
    } catch (err) {
      setError(err.message);
    } finally {
      setIndexBusy(false);
    }
  }

  async function showSource(citation) {
    if (!selectedId) return;
    const repositoryId = selectedId;
    setSourceBusy(true);
    setError("");
    setActiveTab("code");
    try {
      const sourceItems = await request(`/repositories/${repositoryId}/sources?file_path=${encodeURIComponent(citation.file_path)}`);
      if (selectedIdRef.current !== repositoryId) return;
      setSources(sourceItems);
    } catch (err) {
      if (selectedIdRef.current === repositoryId) setError(err.message);
    } finally {
      if (selectedIdRef.current === repositoryId) setSourceBusy(false);
    }
  }

  async function showArchitecture() {
    setActiveTab("architecture");
    if (!selectedId || architecture) return;
    const repositoryId = selectedId;
    setArchitectureBusy(true);
    setError("");
    try {
      const architectureData = await request(`/repositories/${repositoryId}/architecture`);
      if (selectedIdRef.current !== repositoryId) return;
      setArchitecture(architectureData);
    } catch (err) {
      if (selectedIdRef.current === repositoryId) setError(err.message);
    } finally {
      if (selectedIdRef.current === repositoryId) setArchitectureBusy(false);
    }
  }

  function handleQuestionKeyDown(event) {
    if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
      event.preventDefault();
      void askQuestion();
    }
  }

  const ready = selectedRepository?.status === "ready";

  return (
    <div className="app">
      <aside className={`sidebar ${sidebarOpen ? "open" : ""}`}>
        <div className="brand">
          <span className="brand-mark"><Icon name="spark" size={22} /></span>
          <span><b>Codebase AI</b><small>Repository intelligence</small></span>
          <button type="button" className="icon-button close-sidebar" onClick={() => setSidebarOpen(false)} aria-label="Close menu"><Icon name="close" /></button>
        </div>
        <RepositoryPicker
          repositories={repositories}
          selectedId={selectedId}
          onSelect={selectRepository}
          onAdd={() => setShowIndexForm(true)}
        />
        <div className="sidebar-footer">
          <span className={`api-indicator ${apiAvailable ? "" : "offline"}`}><i /> {apiAvailable ? "API connected" : "API offline"}</span>
          <small>Frontend v2.0</small>
        </div>
      </aside>

      {sidebarOpen && <button type="button" className="sidebar-backdrop" onClick={() => setSidebarOpen(false)} aria-label="Close menu" />}

      <main className="workspace">
        <header className="topbar">
          <button type="button" className="icon-button menu-button" onClick={() => setSidebarOpen(true)} aria-label="Open menu"><Icon name="menu" /></button>
          <div className="current-repository">
            <span className="repo-symbol"><Icon name="folder" size={18} /></span>
            <div>
              <small>Current repository</small>
              <b>{selectedRepository?.name || "Select a repository"}</b>
            </div>
            {selectedRepository && <StatusDot status={selectedRepository.status} />}
          </div>
          <div className="topbar-actions">
            {selectedRepository && (
              <>
                <button type="button" className="icon-button" onClick={reindexSelectedRepository} disabled={indexBusy} title="Reindex repository" aria-label="Reindex repository"><Icon name="refresh" size={18} /></button>
                <button type="button" className="icon-button danger" onClick={deleteSelectedRepository} disabled={indexBusy} title="Delete repository" aria-label="Delete repository"><Icon name="trash" size={18} /></button>
              </>
            )}
            <button type="button" className="primary-button" onClick={() => setShowIndexForm(true)}><Icon name="plus" size={17} /> Add repository</button>
          </div>
        </header>

        {showIndexForm && (
          <section className="index-banner">
            <div>
              <b>Index a new repository</b>
              <small>Paste a public GitHub repository URL to start analysis.</small>
            </div>
            <form onSubmit={indexRepository}>
              <input value={repositoryUrl} onChange={(event) => setRepositoryUrl(event.target.value)} type="url" required placeholder="https://github.com/owner/repository" />
              <button type="submit" className="primary-button" disabled={indexBusy}>{indexBusy ? "Indexing…" : "Start indexing"}</button>
              <button type="button" className="icon-button" onClick={() => setShowIndexForm(false)} aria-label="Cancel"><Icon name="close" /></button>
            </form>
          </section>
        )}

        {error && (
          <div className="error-banner">
            <span>{error}</span>
            <button type="button" onClick={() => setError("")} aria-label="Dismiss error"><Icon name="close" size={16} /></button>
          </div>
        )}

        {selectedRepository && (
          <section className="repository-summary">
            <div>
              <span className="summary-label">Repository overview</span>
              <h1>{selectedRepository.name}</h1>
              <p>{selectedRepository.url}</p>
            </div>
            <div className="summary-stats">
              <span><b>{selectedRepository.total_files}</b><small>Files</small></span>
              <span><b>{selectedRepository.total_chunks}</b><small>Chunks</small></span>
              <span><b>{selectedRepository.total_imports}</b><small>Imports</small></span>
              <span><b>{selectedRepository.total_function_calls}</b><small>Calls</small></span>
            </div>
          </section>
        )}

        <nav className="tabs" aria-label="Workspace views">
          <button type="button" className={activeTab === "chat" ? "active" : ""} onClick={() => setActiveTab("chat")}><Icon name="chat" size={18} /> Chat</button>
          <button type="button" className={activeTab === "search" ? "active" : ""} onClick={() => setActiveTab("search")}><Icon name="search" size={18} /> Code search</button>
          <button type="button" className={activeTab === "code" ? "active" : ""} onClick={() => setActiveTab("code")}><Icon name="code" size={18} /> Code explorer</button>
          <button type="button" className={activeTab === "architecture" ? "active" : ""} onClick={showArchitecture}><Icon name="architecture" size={18} /> Architecture</button>
        </nav>

        {activeTab === "chat" && (
          <section className="content-panel chat-panel">
            <div className="conversation" ref={conversationRef}>
              {!messages.length && (
                <div className="welcome">
                  <span className="welcome-icon"><Icon name="spark" size={28} /></span>
                  <h2>Explore your codebase</h2>
                  <p>Ask grounded questions and jump directly to the source files behind every answer.</p>
                  <div className="suggestions">
                    {["How does the application start?", "Where are API routes defined?", "Explain the main data flow"].map((suggestion) => (
                      <button type="button" key={suggestion} onClick={() => setQuestion(suggestion)}>{suggestion}<Icon name="chevron" size={16} /></button>
                    ))}
                  </div>
                </div>
              )}

              {messages.map((message, index) => (
                <article className={`message ${message.role}`} key={`${message.role}-${index}`}>
                  <div className="message-avatar">{message.role === "user" ? "Y" : <Icon name="spark" size={17} />}</div>
                  <div className="message-body">
                    <div className="message-meta"><b>{message.role === "user" ? "You" : "Codebase AI"}</b>{message.retrieval_mode && <span>{message.retrieval_mode}</span>}</div>
                    <div className="message-content">
                      {message.role === "assistant"
                        ? <MarkdownContent content={message.content} />
                        : message.content}
                    </div>
                    {message.role === "assistant" && message.provider && (
                      <p className="generation-note">
                        Generated by {message.provider} · {message.model}
                        {message.latency_ms != null && ` · ${message.latency_ms} ms`}
                        {message.generation_status && ` · ${message.generation_status}`}
                      </p>
                    )}
                    {message.generation_note && <p className="generation-note">{message.generation_note}</p>}
                    <CitationList citations={message.citations} onSelect={showSource} />
                  </div>
                </article>
              ))}
              {chatBusy && messages[messages.length - 1]?.role === "user" && (
                <div className="thinking"><span /><span /><span />Analyzing repository</div>
              )}
            </div>
            <form className="ask-form" onSubmit={askQuestion}>
              <textarea
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                onKeyDown={handleQuestionKeyDown}
                placeholder={selectedId ? "Ask a question about this repository…" : "Select or add a repository first"}
                disabled={!selectedId || chatBusy || !ready}
                rows={2}
              />
              <div className="ask-footer">
                <small><kbd>Ctrl</kbd> + <kbd>Enter</kbd> to send</small>
                <button type="submit" className="send-button" disabled={!selectedId || chatBusy || !ready || !question.trim()} aria-label="Send question"><Icon name="send" size={18} /></button>
              </div>
            </form>
          </section>
        )}

        {activeTab === "search" && (
          <section className="content-panel search-panel">
            <form className="code-search-form" onSubmit={performSearch}>
              <Icon name="search" size={20} />
              <input
                value={searchQuery}
                onChange={(event) => setSearchQuery(event.target.value)}
                placeholder="Search functions, files, classes, or code..."
                disabled={!selectedId || !ready}
              />
              <button type="submit" className="primary-button" disabled={!selectedId || !ready || searchBusy || !searchQuery.trim()}>
                {searchBusy ? "Searching…" : "Search"}
              </button>
            </form>
            {searchBusy ? (
              <div className="empty-state"><span><Icon name="search" size={28} /></span><h2>Searching repository…</h2><p>Ranking code chunks by name, file path, and source text.</p></div>
            ) : searchResults.length ? (
              <div className="search-results">
                <div className="search-summary"><b>{searchResults.length} matches</b><span>Click a result to open its source.</span></div>
                {searchResults.map((result, index) => (
                  <button type="button" key={`${result.file_path}-${result.start_line}-${index}`} onClick={() => openSearchResult(result)}>
                    <span className="result-icon"><Icon name="code" size={17} /></span>
                    <span><b>{result.name}</b><small>{result.file_path} · lines {result.start_line}-{result.end_line}</small></span>
                    <Icon name="chevron" size={17} />
                  </button>
                ))}
              </div>
            ) : (
              <div className="empty-state"><span><Icon name="search" size={28} /></span><h2>Search this repository</h2><p>Find relevant functions, classes, and source files without leaving the workspace.</p></div>
            )}
          </section>
        )}

        {activeTab === "code" && (
          <section className="content-panel code-panel">
            {sourceBusy ? (
              <div className="empty-state"><span><Icon name="code" size={28} /></span><h2>Loading source…</h2><p>Retrieving the cited code from the selected repository.</p></div>
            ) : sources.length ? (
              <div className="source-layout">
                <div className="source-list">
                  <span className="section-label">Retrieved source</span>
                  {sources.map((source, index) => (
                    <button type="button" key={`${source.file_path}-${source.start_line}-${index}`} className={index === 0 ? "active" : ""}>
                      <Icon name="code" size={16} /><span>{source.file_path}<small>{source.name} · lines {source.start_line}-{source.end_line}</small></span>
                    </button>
                  ))}
                </div>
                <div className="source-code">
                  {sources.map((source, index) => (
                    <article key={`${source.file_path}-${source.start_line}-${index}`}>
                      <header><div><b>{source.file_path}</b><small>{source.name} · lines {source.start_line}-{source.end_line}</small></div><button type="button" onClick={() => navigator.clipboard?.writeText(source.code)} aria-label="Copy code"><Icon name="copy" size={16} /></button></header>
                      <pre><HighlightedCode code={source.code} /></pre>
                    </article>
                  ))}
                </div>
              </div>
            ) : (
              <div className="empty-state"><span><Icon name="code" size={28} /></span><h2>No source selected</h2><p>Open a citation from a chat answer to inspect the retrieved code.</p></div>
            )}
          </section>
        )}

        {activeTab === "architecture" && (
          <section className="content-panel architecture-panel">
            {!architecture ? (
              <div className="empty-state"><span><Icon name="architecture" size={28} /></span><h2>{architectureBusy ? "Mapping the architecture…" : "Architecture is not loaded"}</h2><p>{selectedId ? "Select this view to build a dependency map." : "Select a repository to begin."}</p></div>
            ) : (
              <>
                <div className="architecture-header"><div><span className="section-label">Dependency map</span><h2>Architecture overview</h2></div><div className="arch-stats"><span><b>{architecture.total_files}</b> files</span><span><b>{architecture.total_imports}</b> imports</span><span><b>{architecture.total_function_calls}</b> calls</span></div></div>
                <ArchitectureGraph architecture={architecture} />
                <div className="architecture-grid">
                  <article><h3>File dependencies</h3>{architecture.dependency_edges.length ? architecture.dependency_edges.map((edge, index) => <p key={`${edge.source_file}-${index}`}><code>{edge.source_file}</code><span>imports</span><code>{edge.target_file}</code></p>) : <p className="no-data">No internal dependencies were resolved.</p>}</article>
                  <article><h3>Function calls</h3>{architecture.function_edges.length ? architecture.function_edges.map((edge, index) => <p key={`${edge.source_chunk_id}-${edge.target_chunk_id}-${index}`}><code>{edge.source_name}</code><span>calls</span><code>{edge.target_name}</code><small>{edge.source_file}:{edge.line}</small></p>) : <p className="no-data">No resolved internal calls were found.</p>}</article>
                </div>
              </>
            )}
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
