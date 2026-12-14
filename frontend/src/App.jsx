import React, { useEffect, useRef, useState } from "react";
import { NavLink, Route, Routes, useNavigate } from "react-router-dom";
import {
  ArcElement,
  BarController,
  BarElement,
  CategoryScale,
  Chart,
  Legend,
  LineController,
  LineElement,
  LinearScale,
  PieController,
  PointElement,
  Tooltip,
} from "chart.js";

Chart.register(ArcElement, BarController, BarElement, CategoryScale, Legend, LineController, LineElement, LinearScale, PieController, PointElement, Tooltip);

const API = "http://127.0.0.1:5000";

const pageNames = [
  ["Dashboard", "/dashboard", "bi-speedometer2"],
  ["URL Scanner", "/scan/url", "bi-link-45deg"],
  ["Email Scanner", "/scan/email", "bi-envelope-exclamation"],
  ["SMS Scanner", "/scan/sms", "bi-chat-left-text"],
  ["QR Scanner", "/scan/qr", "bi-qr-code-scan"],
  ["Scan History", "/history", "bi-clock-history"],
  ["Awareness", "/awareness", "bi-shield-check"],
  ["About", "/about", "bi-info-circle"],
];

function Brand() {
  return (
    <NavLink className="navbar-brand d-flex align-items-center gap-2" to="/">
      <span className="brand-mark"><i className="bi bi-shield-lock-fill"></i></span>
      <span>PhishGuard <strong>AI</strong></span>
    </NavLink>
  );
}

function PublicNav() {
  return (
    <nav className="navbar navbar-expand navbar-dark border-bottom border-secondary-subtle px-3 px-md-4">
      <Brand />
      <div className="ms-auto d-flex gap-2">
        <NavLink className="btn btn-outline-light btn-sm" to="/login">Login</NavLink>
        <NavLink className="btn btn-primary btn-sm" to="/register">Register</NavLink>
      </div>
    </nav>
  );
}

function AppShell({ children, title }) {
  const navigate = useNavigate();

  async function logout() {
    await fetch(`${API}/api/auth/logout`, { method: "POST", credentials: "include" });
    navigate("/login");
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <Brand />
        <nav className="sidebar-nav">
          {pageNames.map(([name, path, icon]) => (
            <NavLink key={path} to={path} className={({ isActive }) => `sidebar-link ${isActive ? "active" : ""}`}>
              <i className={`bi ${icon}`}></i><span>{name}</span>
            </NavLink>
          ))}
        </nav>
      </aside>
      <main className="app-main">
        <header className="app-header">
          <h1>{title}</h1>
          <div className="d-flex align-items-center gap-3">
            <span className="status-pill"><i className="bi bi-circle-fill"></i> System ready</span>
            <button className="btn btn-outline-light btn-sm" type="button" onClick={logout}>
              <i className="bi bi-box-arrow-right"></i> Logout
            </button>
          </div>
        </header>
        <div className="content-wrap">{children}</div>
      </main>
    </div>
  );
}

function Landing() {
  return (
    <>
      <PublicNav />
      <main className="landing">
        <section className="hero container">
          <div className="hero-copy">
            <span className="eyebrow">AI-POWERED CYBERSECURITY</span>
            <h1>Detect phishing threats before they detect you.</h1>
            <p>Analyse suspicious URLs, emails, SMS messages and QR codes with clear risk scores and practical safety guidance.</p>
            <div className="d-flex flex-wrap gap-3">
              <NavLink className="btn btn-primary btn-lg" to="/register">Start protecting</NavLink>
              <NavLink className="btn btn-outline-light btn-lg" to="/login">Sign in</NavLink>
            </div>
          </div>
          <div className="hero-grid">
            {[["bi-link-45deg", "URL", "01"], ["bi-envelope-exclamation", "Email", "02"], ["bi-chat-left-text", "SMS", "03"], ["bi-qr-code-scan", "QR Code", "04"]].map(([icon, label, number]) => (
              <div className="channel-card" key={label}>
                <span>{number}</span><i className={`bi ${icon}`}></i><strong>{label}</strong>
              </div>
            ))}
          </div>
        </section>
      </main>
    </>
  );
}

function AuthPage({ mode }) {
  const isLogin = mode === "login";
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    const endpoint = isLogin ? "login" : "register";
    const body = isLogin ? { email, password } : { name, email, password };
    try {
      const response = await fetch(`${API}/api/auth/${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify(body),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Authentication failed");
      navigate("/dashboard");
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page">
      <PublicNav />
      <main className="auth-card card">
        <div className="card-body p-4 p-md-5">
          <span className="eyebrow">{isLogin ? "WELCOME BACK" : "CREATE ACCOUNT"}</span>
          <h2>{isLogin ? "Secure login" : "Join PhishGuard"}</h2>
          <p className="text-secondary mb-4">Access your private scan history and security dashboard.</p>
          <form onSubmit={submit}>
            {!isLogin && (
              <div className="mb-3">
                <label className="form-label" htmlFor="name">Full name</label>
                <input className="form-control" id="name" value={name} onChange={(event) => setName(event.target.value)} required />
              </div>
            )}
            <div className="mb-3">
              <label className="form-label" htmlFor="email">Email address</label>
              <input className="form-control" id="email" type="email" value={email} onChange={(event) => setEmail(event.target.value)} required />
            </div>
            <div className="mb-4">
              <label className="form-label" htmlFor="password">Password</label>
              <input className="form-control" id="password" type="password" value={password} onChange={(event) => setPassword(event.target.value)} minLength={8} required />
            </div>
            {error && <div className="alert alert-danger">{error}</div>}
            <button className="btn btn-primary w-100" type="submit" disabled={loading}>
              {loading ? <span className="spinner-border spinner-border-sm"></span> : (isLogin ? "Login" : "Create account")}
            </button>
          </form>
        </div>
      </main>
    </div>
  );
}

function PlaceholderPage({ title, icon, description }) {
  return (
    <AppShell title={title}>
      <section className="placeholder-card">
        <div className="placeholder-icon"><i className={`bi ${icon}`}></i></div>
        <h2>{title}</h2><p>{description}</p>
      </section>
    </AppShell>
  );
}

function UrlScanner() {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  async function submit(event) {
    event.preventDefault();
    setLoading(true); setError(""); setResult(null);
    try {
      const response = await fetch(`${API}/api/scan/url`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ url }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Unable to scan the URL");
      setResult(data);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  const riskClass = result?.risk_category?.toLowerCase().replace(" ", "-") || "";
  return (
    <AppShell title="URL Scanner">
      <div className="scanner-grid">
        <section className="scanner-card">
          <div className="scanner-heading">
            <span className="placeholder-icon small"><i className="bi bi-link-45deg"></i></span>
            <div><h2>Analyse a URL</h2><p>The application does not open or visit submitted URLs.</p></div>
          </div>
          <form onSubmit={submit}>
            <label className="form-label" htmlFor="url-input">URL or domain</label>
            <div className="input-group">
              <input id="url-input" className="form-control" value={url} onChange={(event) => setUrl(event.target.value)} placeholder="https://example.com/login" />
              <button className="btn btn-primary" type="submit" disabled={loading || !url.trim()}>
                {loading ? <span className="spinner-border spinner-border-sm"></span> : "Scan URL"}
              </button>
            </div>
          </form>
          {error && <div className="alert alert-danger mt-3 mb-0">{error}</div>}
        </section>
        {result && <ResultCard result={result} riskClass={riskClass} />}
      </div>
    </AppShell>
  );
}

function ResultCard({ result, riskClass }) {
  return (
    <section className={`result-card ${riskClass}`}>
      <div className="score-ring" style={{ "--score": `${result.risk_score * 3.6}deg` }}>
        <div><strong>{result.risk_score}</strong><span>/100</span></div>
      </div>
      <h2>{result.risk_category}</h2>
      {result.extracted_content && <div className="extracted-content"><span>Extracted content</span><code>{result.extracted_content}</code></div>}
      <h3>Detected indicators</h3>
      {result.indicators?.length ? (
        <ul className="indicator-list">{result.indicators.map((item) => <li key={item}>{item}</li>)}</ul>
      ) : <p className="muted-note">No rule-based indicators were detected.</p>}
      <h3>Safety recommendations</h3>
      <ul className="recommendation-list">{result.recommendations.map((item) => <li key={item}>{item}</li>)}</ul>
    </section>
  );
}

function TextScanner({ type }) {
  const isEmail = type === "email";
  const [sender, setSender] = useState("");
  const [subject, setSubject] = useState("");
  const [content, setContent] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  async function submit(event) {
    event.preventDefault();
    setLoading(true); setError(""); setResult(null);
    try {
      const body = isEmail ? { sender, subject, content } : { message };
      const response = await fetch(`${API}/api/scan/${type}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify(body),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Unable to analyse the message");
      setResult(data);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  const hasText = isEmail ? Boolean(subject.trim() || content.trim()) : Boolean(message.trim());
  const riskClass = result?.risk_category?.toLowerCase().replace(" ", "-") || "";

  return (
    <AppShell title={isEmail ? "Email Scanner" : "SMS Scanner"}>
      <div className="scanner-grid">
        <section className="scanner-card">
          <div className="scanner-heading">
            <span className="placeholder-icon small"><i className={`bi ${isEmail ? "bi-envelope-exclamation" : "bi-chat-left-text"}`}></i></span>
            <div><h2>{isEmail ? "Analyse an email" : "Analyse an SMS message"}</h2><p>Use harmless example content only.</p></div>
          </div>
          <form onSubmit={submit}>
            {isEmail ? (
              <>
                <div className="mb-3"><label className="form-label" htmlFor="sender">Sender address</label><input id="sender" className="form-control" value={sender} onChange={(event) => setSender(event.target.value)} /></div>
                <div className="mb-3"><label className="form-label" htmlFor="subject">Subject</label><input id="subject" className="form-control" value={subject} onChange={(event) => setSubject(event.target.value)} /></div>
                <div className="mb-3"><label className="form-label" htmlFor="email-content">Email content</label><textarea id="email-content" className="form-control" rows="8" value={content} onChange={(event) => setContent(event.target.value)}></textarea></div>
              </>
            ) : (
              <div className="mb-3"><label className="form-label" htmlFor="sms-content">SMS message</label><textarea id="sms-content" className="form-control" rows="8" value={message} onChange={(event) => setMessage(event.target.value)}></textarea></div>
            )}
            <button className="btn btn-primary w-100" type="submit" disabled={loading || !hasText}>
              {loading ? <span className="spinner-border spinner-border-sm"></span> : "Analyse message"}
            </button>
          </form>
          {error && <div className="alert alert-danger mt-3 mb-0">{error}</div>}
        </section>
        {result && <ResultCard result={result} riskClass={riskClass} />}
      </div>
    </AppShell>
  );
}

function QrScanner() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  function chooseFile(event) {
    const selected = event.target.files[0];
    setFile(selected || null); setPreview(selected ? URL.createObjectURL(selected) : "");
    setResult(null); setError("");
  }

  async function submit(event) {
    event.preventDefault();
    setLoading(true); setError(""); setResult(null);
    const formData = new FormData();
    formData.append("file", file);
    try {
      const response = await fetch(`${API}/api/scan/qr`, { method: "POST", credentials: "include", body: formData });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Unable to decode the QR code");
      setResult(data);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  const riskClass = result?.risk_category?.toLowerCase().replace(" ", "-") || "";
  return (
    <AppShell title="QR Code Scanner">
      <div className="scanner-grid">
        <section className="scanner-card">
          <div className="scanner-heading">
            <span className="placeholder-icon small"><i className="bi bi-qr-code-scan"></i></span>
            <div><h2>Scan a QR code image</h2><p>The extracted URL is never opened.</p></div>
          </div>
          <form onSubmit={submit}>
            <label className="form-label" htmlFor="qr-file">QR code image</label>
            <input id="qr-file" className="form-control" type="file" accept=".png,.jpg,.jpeg,image/png,image/jpeg" onChange={chooseFile} />
            {preview && <div className="qr-preview"><img src={preview} alt="Selected QR code" /></div>}
            <button className="btn btn-primary w-100 mt-3" type="submit" disabled={loading || !file}>
              {loading ? <span className="spinner-border spinner-border-sm"></span> : "Decode and analyse"}
            </button>
          </form>
          {error && <div className="alert alert-danger mt-3 mb-0">{error}</div>}
        </section>
        {result && <ResultCard result={result} riskClass={riskClass} />}
      </div>
    </AppShell>
  );
}

function Dashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const pieRef = useRef(null);
  const barRef = useRef(null);
  const lineRef = useRef(null);

  useEffect(() => {
    fetch(`${API}/api/dashboard`, { credentials: "include" })
      .then(async (response) => {
        const body = await response.json();
        if (!response.ok) throw new Error(body.error || "Unable to load dashboard");
        setData(body);
      })
      .catch((loadError) => setError(loadError.message));
  }, []);

  useEffect(() => {
    if (!data) return;
    const charts = [
      new Chart(pieRef.current, {
        type: "pie",
        data: { labels: ["Low Risk", "Suspicious", "High Risk"], datasets: [{ data: [data.low_risk, data.suspicious, data.high_risk], backgroundColor: ["#40d68d", "#f5a742", "#ef5b67"], borderWidth: 0 }] },
        options: { plugins: { legend: { labels: { color: "#bdc9d8" } } } },
      }),
      new Chart(barRef.current, {
        type: "bar",
        data: { labels: ["URL", "Email", "SMS", "QR"], datasets: [{ label: "Scans", data: [data.url_scans, data.email_scans, data.sms_scans, data.qr_scans], backgroundColor: "#168fd1", borderRadius: 6 }] },
        options: { scales: { x: { ticks: { color: "#bdc9d8" } }, y: { beginAtZero: true, ticks: { precision: 0, color: "#bdc9d8" } } }, plugins: { legend: { display: false } } },
      }),
      new Chart(lineRef.current, {
        type: "line",
        data: { labels: data.activity.map((item) => item.date), datasets: [{ label: "Scans", data: data.activity.map((item) => item.count), borderColor: "#50c8f5", backgroundColor: "rgba(80,200,245,.15)", fill: true, tension: 0.35 }] },
        options: { scales: { x: { ticks: { color: "#bdc9d8" } }, y: { beginAtZero: true, ticks: { precision: 0, color: "#bdc9d8" } } } },
      }),
    ];
    return () => charts.forEach((chart) => chart.destroy());
  }, [data]);

  if (error) return <AppShell title="Security Dashboard"><div className="alert alert-danger">{error}</div></AppShell>;
  if (!data) return <AppShell title="Security Dashboard"><div className="text-secondary">Loading dashboard...</div></AppShell>;

  const cards = [["Total scans", data.total_scans, "bi-speedometer2"], ["Low risk", data.low_risk, "bi-shield-check"], ["Suspicious", data.suspicious, "bi-exclamation-triangle"], ["High risk", data.high_risk, "bi-shield-x"]];
  return (
    <AppShell title="Security Dashboard">
      <div className="metric-grid">
        {cards.map(([label, value, icon]) => <section className="metric-card" key={label}><i className={`bi ${icon}`}></i><div><strong>{value}</strong><span>{label}</span></div></section>)}
      </div>
      <div className="chart-grid">
        <section className="chart-card"><h2>Risk distribution</h2><canvas ref={pieRef}></canvas></section>
        <section className="chart-card"><h2>Scan categories</h2><canvas ref={barRef}></canvas></section>
        <section className="chart-card chart-wide"><h2>Scanning activity</h2><canvas ref={lineRef}></canvas></section>
      </div>
      <section className="history-card mt-3"><h2>Recent scan activity</h2>
        {data.recent.length ? (
          <div className="table-responsive"><table className="table table-dark table-hover align-middle mb-0"><thead><tr><th>Type</th><th>Prediction</th><th>Risk</th><th>Date</th></tr></thead><tbody>{data.recent.map((row, index) => <tr key={index}><td>{row.scan_type}</td><td>{row.prediction}</td><td>{row.risk_score}</td><td>{row.created_at}</td></tr>)}</tbody></table></div>
        ) : <p className="text-secondary mb-0">No scan activity yet.</p>}
      </section>
    </AppShell>
  );
}

function ScanHistory() {
  const [rows, setRows] = useState([]);
  const [search, setSearch] = useState("");
  const [scanType, setScanType] = useState("");
  const [risk, setRisk] = useState("");
  const [sort, setSort] = useState("newest");
  const [error, setError] = useState("");

  async function load() {
    const params = new URLSearchParams({ search, type: scanType, risk, sort });
    try {
      const response = await fetch(`${API}/api/history?${params}`, { credentials: "include" });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Unable to load history");
      setRows(data);
    } catch (loadError) {
      setError(loadError.message);
    }
  }
  useEffect(() => { load(); }, [search, scanType, risk, sort]);

  async function removeRow(id) {
    await fetch(`${API}/api/history/${id}`, { method: "DELETE", credentials: "include" });
    load();
  }

  async function downloadCsv() {
    const response = await fetch(`${API}/api/history/csv`, { credentials: "include" });
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url; link.download = "phishguard_scan_history.csv"; link.click();
    URL.revokeObjectURL(url);
  }

  return (
    <AppShell title="Scan History">
      {error && <div className="alert alert-danger">{error}</div>}
      <div className="history-toolbar">
        <input className="form-control" value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search history" />
        <select className="form-select" value={scanType} onChange={(event) => setScanType(event.target.value)}><option value="">All types</option><option>URL</option><option>Email</option><option>SMS</option><option>QR</option></select>
        <select className="form-select" value={risk} onChange={(event) => setRisk(event.target.value)}><option value="">All risk levels</option><option>Low Risk</option><option>Suspicious</option><option>High Risk</option></select>
        <select className="form-select" value={sort} onChange={(event) => setSort(event.target.value)}><option value="newest">Newest</option><option value="oldest">Oldest</option><option value="risk-high">Highest risk</option><option value="risk-low">Lowest risk</option></select>
        <button className="btn btn-outline-light" type="button" onClick={downloadCsv}><i className="bi bi-download"></i> CSV</button>
      </div>
      <section className="history-card"><div className="table-responsive"><table className="table table-dark table-hover align-middle mb-0">
        <thead><tr><th>Type</th><th>Input</th><th>Prediction</th><th>Risk</th><th>Date</th><th></th></tr></thead>
        <tbody>{rows.map((row) => <tr key={row.id}><td>{row.scan_type}</td><td className="masked-cell">{row.masked_input}</td><td>{row.prediction}</td><td>{row.risk_score}</td><td>{row.created_at}</td><td><button className="btn btn-outline-danger btn-sm" type="button" onClick={() => removeRow(row.id)}><i className="bi bi-trash"></i></button></td></tr>)}
        {!rows.length && <tr><td colSpan="6" className="text-center text-secondary py-4">No matching scan records.</td></tr>}</tbody>
      </table></div></section>
    </AppShell>
  );
}

function Awareness() {
  return (
    <AppShell title="Cybersecurity Awareness">
      <section className="awareness-hero"><span className="eyebrow">THINK BEFORE YOU CLICK</span><h2>Recognize and reduce phishing risk.</h2><p>PhishGuard provides signals, not guarantees. Verify through a trusted channel.</p></section>
      <div className="awareness-grid">
        {[["What phishing is", "Messages try to trick people into revealing data, money or access.", "bi-fish"], ["Email phishing", "Urgency, password requests and mismatched links are warning signs.", "bi-envelope-exclamation"], ["SMS phishing", "Bank alerts, prize wins and delivery fees are common smishing patterns.", "bi-chat-left-text"], ["QR phishing", "Verify a decoded destination before visiting it.", "bi-qr-code-scan"]].map(([title, copy, icon]) => <section className="awareness-card" key={title}><i className={`bi ${icon}`}></i><h3>{title}</h3><p>{copy}</p></section>)}
      </div>
    </AppShell>
  );
}

function About() {
  return (
    <AppShell title="About Project">
      <section className="about-card"><span className="eyebrow">PHISHGUARD AI</span><h2>Intelligent multi-channel phishing detection</h2><p>A beginner-friendly React, Flask, SQLite and machine learning cybersecurity project.</p><div className="technology-list">{["React", "Vite", "Bootstrap", "Flask", "SQLite", "scikit-learn", "OpenCV", "Chart.js", "Joblib"].map((item) => <span key={item}>{item}</span>)}</div></section>
    </AppShell>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<AuthPage mode="login" />} />
      <Route path="/register" element={<AuthPage mode="register" />} />
      <Route path="/dashboard" element={<Dashboard />} />
      <Route path="/scan/url" element={<UrlScanner />} />
      <Route path="/scan/email" element={<TextScanner type="email" />} />
      <Route path="/scan/sms" element={<TextScanner type="sms" />} />
      <Route path="/scan/qr" element={<QrScanner />} />
      <Route path="/history" element={<ScanHistory />} />
      <Route path="/awareness" element={<Awareness />} />
      <Route path="/about" element={<About />} />
      <Route path="*" element={<PlaceholderPage title="Page Not Found" icon="bi-compass" description="The requested page does not exist." />} />
    </Routes>
  );
}
