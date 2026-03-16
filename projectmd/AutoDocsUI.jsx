import { useState, useEffect, useRef } from "react";

// ── Icons (inline SVG components) ───────────────────────────────────────────
const Icon = ({ d, size = 16, stroke = "currentColor", fill = "none", strokeWidth = 1.8 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill={fill} stroke={stroke} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round">
    {Array.isArray(d) ? d.map((path, i) => <path key={i} d={path} />) : <path d={d} />}
  </svg>
);
const GitIcon = () => <Icon size={15} d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4" />;
const AnalyzeIcon = () => <Icon size={15} d={["M12 20h9","M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"]} />;
const DocIcon = () => <Icon size={15} d={["M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z","M14 2v6h6","M16 13H8","M16 17H8","M10 9H8"]} />;
const ChatIcon = () => <Icon size={15} d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />;
const HomeIcon = () => <Icon size={15} d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" />;
const SettingsIcon = () => <Icon size={15} d={["M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z","M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"]} />;
const PlusIcon = () => <Icon size={14} d={["M12 5v14","M5 12h14"]} />;
const TrashIcon = () => <Icon size={13} d={["M3 6h18","M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"]} />;
const EditIcon = () => <Icon size={13} d={["M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7","M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"]} />;
const CheckIcon = () => <Icon size={14} d="M20 6L9 17l-5-5" strokeWidth={2.5} />;
const XIcon = () => <Icon size={14} d={["M18 6L6 18","M6 6l12 12"]} strokeWidth={2.5} />;
const RefreshIcon = () => <Icon size={14} d="M23 4v6h-6M1 20v-6h6M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15" />;
const ChevronRight = () => <Icon size={13} d="M9 18l6-6-6-6" strokeWidth={2} />;
const ChevronDown = () => <Icon size={13} d="M6 9l6 6 6-6" strokeWidth={2} />;
const SendIcon = () => <Icon size={15} d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z" />;
const SearchIcon = () => <Icon size={14} d={["M11 17.25a6.25 6.25 0 1 1 0-12.5 6.25 6.25 0 0 1 0 12.5z","M16 16l4.5 4.5"]} />;
const FlowIcon = () => <Icon size={15} d={["M3 3h7v7H3z","M14 3h7v7h-7z","M14 14h7v7h-7z","M3 14h7v7H3z"]} />;
const CodeIcon = () => <Icon size={14} d={["M16 18l6-6-6-6","M8 6l-6 6 6 6"]} />;
const LayersIcon = () => <Icon size={14} d={["M12 2L2 7l10 5 10-5-10-5z","M2 17l10 5 10-5","M2 12l10 5 10-5"]} />;
const ZapIcon = () => <Icon size={13} d="M13 2L3 14h9l-1 8 10-12h-9l1-8z" fill="currentColor" stroke="none" />;

// ── Fake data ────────────────────────────────────────────────────────────────
const REPOS = [
  { id: 1, name: "UB4R", url: "http://사내git/UB4R.git", branch: "main", lastSync: "2026-03-09 10:23", status: "synced", files: 42, forms: 8 },
  { id: 2, name: "WaterMgmt", url: "http://사내git/WaterMgmt.git", branch: "develop", lastSync: "2026-03-08 15:11", status: "pending", files: 87, forms: 21 },
];

const DOCS = [
  { id: 1, repo: "UB4R", name: "frmMain", type: "Form", summary: "메인 대시보드 화면. 시작/중지/복구 제어 및 이중화 상태 모니터링.", updatedAt: "2026-03-09", lines: 4800, events: 14 },
  { id: 2, repo: "UB4R", name: "frmSetTag", type: "Form", summary: "태그 설정 화면. OPC 태그 등록 및 수집 조건 관리.", updatedAt: "2026-03-09", lines: 1230, events: 7 },
  { id: 3, repo: "UB4R", name: "TxService", type: "Class", summary: "데이터 전송 서비스. TCP 소켓 기반 실시간 전송 처리.", updatedAt: "2026-03-08", lines: 680, events: 0 },
  { id: 4, repo: "UB4R", name: "RecoverySettingForm", type: "Form", summary: "복구 설정 다이얼로그. 복구 주기 및 미전송 건수 임계값 설정.", updatedAt: "2026-03-08", lines: 340, events: 5 },
  { id: 5, repo: "WaterMgmt", name: "frmLogin", type: "Form", summary: "로그인 화면. 사용자 인증 및 권한 레벨 관리.", updatedAt: "2026-03-07", lines: 520, events: 4 },
  { id: 6, repo: "WaterMgmt", name: "frmDashboard", type: "Form", summary: "수처리 현황 대시보드. 실시간 센서 데이터 모니터링.", updatedAt: "2026-03-07", lines: 2100, events: 18 },
];

const CHAT_INITIAL = [
  { role: "assistant", text: "안녕하세요! AutoDocs AI입니다. WinForms 코드베이스에 대해 자연어로 질문하세요. 예: \"frmMain에서 데이터 저장 로직이 어디에 있나요?\"" },
];

const FLOW_NODES = [
  { id: "login", label: "frmLogin", x: 80, y: 160, color: "#3b82f6" },
  { id: "main", label: "frmMain", x: 280, y: 160, color: "#10b981" },
  { id: "tag", label: "frmSetTag", x: 480, y: 80, color: "#8b5cf6" },
  { id: "recovery", label: "RecoverySettingForm", x: 480, y: 160, color: "#f59e0b" },
  { id: "alarm", label: "AlarmViewForm", x: 480, y: 240, color: "#ef4444" },
  { id: "log", label: "LogViewForm", x: 680, y: 200, color: "#6366f1" },
];
const FLOW_EDGES = [
  { from: "login", to: "main", label: "로그인 성공" },
  { from: "main", to: "tag", label: "태그설정 클릭" },
  { from: "main", to: "recovery", label: "복구 클릭" },
  { from: "main", to: "alarm", label: "알람조회" },
  { from: "alarm", to: "log", label: "로그 열기" },
];

// ── Styles ───────────────────────────────────────────────────────────────────
const S = {
  wrap: { display: "flex", height: "100vh", background: "#0d0f14", color: "#e2e8f0", fontFamily: "'DM Mono', 'Fira Code', monospace", fontSize: 13, overflow: "hidden" },
  sidebar: { width: 220, background: "#111318", borderRight: "1px solid #1e2330", display: "flex", flexDirection: "column", flexShrink: 0 },
  sidebarTop: { padding: "20px 16px 12px", borderBottom: "1px solid #1e2330" },
  logo: { fontSize: 15, fontWeight: 700, color: "#f8fafc", letterSpacing: "0.05em", display: "flex", alignItems: "center", gap: 8 },
  logoDot: { width: 8, height: 8, borderRadius: "50%", background: "linear-gradient(135deg,#3b82f6,#8b5cf6)", boxShadow: "0 0 8px #3b82f680" },
  logoSub: { fontSize: 10, color: "#475569", marginTop: 2, letterSpacing: "0.12em" },
  nav: { flex: 1, padding: "10px 8px", display: "flex", flexDirection: "column", gap: 2 },
  navItem: (active) => ({ display: "flex", alignItems: "center", gap: 9, padding: "8px 10px", borderRadius: 7, cursor: "pointer", transition: "all .15s", background: active ? "#1d2535" : "transparent", color: active ? "#93c5fd" : "#64748b", fontWeight: active ? 600 : 400, fontSize: 12, border: active ? "1px solid #2d3a52" : "1px solid transparent" }),
  navSection: { fontSize: 10, color: "#334155", padding: "12px 10px 4px", letterSpacing: "0.1em", textTransform: "uppercase" },
  main: { flex: 1, display: "flex", flexDirection: "column", overflow: "hidden" },
  header: { background: "#111318", borderBottom: "1px solid #1e2330", padding: "12px 24px", display: "flex", alignItems: "center", justifyContent: "space-between" },
  headerTitle: { fontSize: 14, fontWeight: 700, color: "#f1f5f9" },
  headerSub: { fontSize: 11, color: "#475569", marginTop: 2 },
  badge: (c) => ({ fontSize: 10, padding: "2px 7px", borderRadius: 4, background: c + "22", color: c, border: `1px solid ${c}44`, fontWeight: 600 }),
  content: { flex: 1, overflow: "auto", padding: 24 },
  card: { background: "#111318", border: "1px solid #1e2330", borderRadius: 10, padding: 20, marginBottom: 16 },
  cardTitle: { fontSize: 12, fontWeight: 700, color: "#94a3b8", marginBottom: 14, letterSpacing: "0.08em", textTransform: "uppercase", display: "flex", alignItems: "center", gap: 8 },
  grid2: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 },
  grid3: { display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 12 },
  input: { background: "#0d0f14", border: "1px solid #1e2330", borderRadius: 6, padding: "8px 12px", color: "#e2e8f0", fontSize: 12, width: "100%", outline: "none", fontFamily: "inherit", transition: "border .15s" },
  btn: (variant = "default") => {
    const map = {
      default: { background: "#1e2330", border: "1px solid #2d3a52", color: "#94a3b8" },
      primary: { background: "linear-gradient(135deg,#3b82f6,#6366f1)", border: "none", color: "#fff" },
      success: { background: "#10b98122", border: "1px solid #10b98144", color: "#10b981" },
      danger: { background: "#ef444422", border: "1px solid #ef444444", color: "#ef4444" },
      warning: { background: "#f59e0b22", border: "1px solid #f59e0b44", color: "#f59e0b" },
    };
    return { ...map[variant], padding: "7px 14px", borderRadius: 6, cursor: "pointer", fontSize: 12, fontFamily: "inherit", fontWeight: 600, display: "inline-flex", alignItems: "center", gap: 6, transition: "all .15s", whiteSpace: "nowrap" };
  },
  tag: (c = "#3b82f6") => ({ background: c + "18", color: c, border: `1px solid ${c}33`, borderRadius: 4, padding: "2px 8px", fontSize: 11, fontWeight: 600 }),
  table: { width: "100%", borderCollapse: "collapse" },
  th: { textAlign: "left", fontSize: 10, color: "#475569", padding: "8px 12px", borderBottom: "1px solid #1e2330", textTransform: "uppercase", letterSpacing: "0.08em" },
  td: { padding: "10px 12px", borderBottom: "1px solid #13161d", fontSize: 12, color: "#94a3b8", verticalAlign: "middle" },
  statBox: { background: "#0d0f14", border: "1px solid #1e2330", borderRadius: 8, padding: "14px 18px", textAlign: "center" },
  statNum: { fontSize: 26, fontWeight: 800, color: "#f1f5f9", lineHeight: 1 },
  statLabel: { fontSize: 10, color: "#475569", marginTop: 5, letterSpacing: "0.08em" },
  progressBar: (pct, c = "#3b82f6") => ({ height: 4, background: "#1e2330", borderRadius: 2, overflow: "hidden", position: "relative", "::after": {} }),
  progressFill: (pct, c = "#3b82f6") => ({ height: "100%", width: `${pct}%`, background: c, borderRadius: 2, transition: "width 1s ease" }),
  chatWrap: { display: "flex", flexDirection: "column", height: "100%", overflow: "hidden" },
  chatMessages: { flex: 1, overflowY: "auto", padding: "16px 20px", display: "flex", flexDirection: "column", gap: 12 },
  chatBubble: (role) => ({ maxWidth: "78%", padding: "10px 14px", borderRadius: role === "user" ? "12px 12px 2px 12px" : "12px 12px 12px 2px", background: role === "user" ? "linear-gradient(135deg,#3b82f6,#6366f1)" : "#1a1f2e", color: role === "user" ? "#fff" : "#cbd5e1", fontSize: 12.5, lineHeight: 1.6, alignSelf: role === "user" ? "flex-end" : "flex-start", border: role === "user" ? "none" : "1px solid #1e2330" }),
  chatInput: { display: "flex", gap: 8, padding: "14px 20px", borderTop: "1px solid #1e2330", background: "#111318" },
  codeBlock: { background: "#0d0f14", border: "1px solid #1e2330", borderRadius: 6, padding: "10px 14px", fontSize: 11, color: "#86efac", fontFamily: "'DM Mono', monospace", overflowX: "auto", marginTop: 8, lineHeight: 1.7 },
  dot: (c) => ({ width: 7, height: 7, borderRadius: "50%", background: c, boxShadow: `0 0 6px ${c}88`, display: "inline-block", flexShrink: 0 }),
  divider: { height: 1, background: "#1e2330", margin: "16px 0" },
  flowSvg: { width: "100%", overflow: "visible" },
};

// ── Sub-components ────────────────────────────────────────────────────────────
function StatusDot({ status }) {
  const map = { synced: "#10b981", pending: "#f59e0b", error: "#ef4444", analyzing: "#3b82f6" };
  return <span style={S.dot(map[status] || "#475569")} />;
}

function ProgressBar({ pct, color = "#3b82f6" }) {
  return (
    <div style={{ height: 4, background: "#1e2330", borderRadius: 2, overflow: "hidden", marginTop: 6 }}>
      <div style={{ height: "100%", width: `${pct}%`, background: color, borderRadius: 2, transition: "width 0.8s ease" }} />
    </div>
  );
}

function StatCard({ num, label, color = "#3b82f6", icon }) {
  return (
    <div style={S.statBox}>
      <div style={{ color, fontSize: 22, marginBottom: 4 }}>{icon}</div>
      <div style={{ ...S.statNum, color }}>{num}</div>
      <div style={S.statLabel}>{label}</div>
    </div>
  );
}

// ── Pages ─────────────────────────────────────────────────────────────────────

// Dashboard
function PageDashboard({ repos, docs, onNavigate }) {
  const totalForms = repos.reduce((s, r) => s + r.forms, 0);
  const totalFiles = repos.reduce((s, r) => s + r.files, 0);
  return (
    <div>
      <div style={S.grid3} className="mb16">
        <StatCard num={repos.length} label="연동 저장소" color="#3b82f6" icon={<GitIcon />} />
        <StatCard num={totalFiles} label="분석된 파일" color="#10b981" icon={<CodeIcon />} />
        <StatCard num={totalForms} label="WinForms Form" color="#8b5cf6" icon={<LayersIcon />} />
      </div>

      <div style={S.grid2}>
        {/* Recent Repos */}
        <div style={S.card}>
          <div style={S.cardTitle}><GitIcon /> 저장소 현황</div>
          {repos.map(r => (
            <div key={r.id} style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "10px 0", borderBottom: "1px solid #13161d" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <StatusDot status={r.status} />
                <div>
                  <div style={{ fontSize: 12, fontWeight: 700, color: "#e2e8f0" }}>{r.name}</div>
                  <div style={{ fontSize: 10, color: "#475569" }}>{r.branch} · {r.lastSync}</div>
                </div>
              </div>
              <div style={{ display: "flex", gap: 6 }}>
                <span style={S.tag("#10b981")}>{r.files} files</span>
                <span style={S.tag("#8b5cf6")}>{r.forms} forms</span>
              </div>
            </div>
          ))}
          <div style={{ marginTop: 12 }}>
            <button style={S.btn("primary")} onClick={() => onNavigate("repos")}>
              <GitIcon /> 저장소 관리
            </button>
          </div>
        </div>

        {/* Recent Docs */}
        <div style={S.card}>
          <div style={S.cardTitle}><DocIcon /> 최근 생성 문서</div>
          {docs.slice(0, 5).map(d => (
            <div key={d.id} style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "8px 0", borderBottom: "1px solid #13161d", cursor: "pointer" }} onClick={() => onNavigate("docs")}>
              <div>
                <span style={{ fontSize: 12, fontWeight: 700, color: "#93c5fd" }}>{d.name}</span>
                <span style={{ fontSize: 10, color: "#475569", marginLeft: 6 }}>{d.repo}</span>
              </div>
              <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
                <span style={S.tag(d.type === "Form" ? "#8b5cf6" : "#f59e0b")}>{d.type}</span>
                <span style={{ fontSize: 10, color: "#334155" }}>{d.updatedAt}</span>
              </div>
            </div>
          ))}
          <div style={{ marginTop: 12 }}>
            <button style={S.btn("default")} onClick={() => onNavigate("docs")}>
              <DocIcon /> 문서 전체 보기
            </button>
          </div>
        </div>
      </div>

      {/* Analysis Pipeline Status */}
      <div style={S.card}>
        <div style={S.cardTitle}><ZapIcon /> 파이프라인 단계별 현황</div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(5,1fr)", gap: 12 }}>
          {[
            { label: "Git 수집", pct: 100, color: "#10b981", status: "완료" },
            { label: "C# 파싱", pct: 100, color: "#10b981", status: "완료" },
            { label: "AI 분석", pct: 78, color: "#3b82f6", status: "진행중" },
            { label: "임베딩", pct: 61, color: "#8b5cf6", status: "진행중" },
            { label: "문서 생성", pct: 45, color: "#f59e0b", status: "대기" },
          ].map(s => (
            <div key={s.label} style={{ background: "#0d0f14", border: "1px solid #1e2330", borderRadius: 8, padding: 14 }}>
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                <span style={{ fontSize: 11, color: "#94a3b8", fontWeight: 600 }}>{s.label}</span>
                <span style={{ fontSize: 10, color: s.color, fontWeight: 700 }}>{s.pct}%</span>
              </div>
              <ProgressBar pct={s.pct} color={s.color} />
              <div style={{ fontSize: 10, color: "#334155", marginTop: 5 }}>{s.status}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

// Repositories
function PageRepos({ repos, setRepos }) {
  const [showAdd, setShowAdd] = useState(false);
  const [form, setForm] = useState({ name: "", url: "", branch: "main", authType: "http", token: "" });
  const [editId, setEditId] = useState(null);
  const [analyzing, setAnalyzing] = useState(null);
  const [progress, setProgress] = useState({});

  const handleAdd = () => {
    if (!form.name || !form.url) return;
    const newRepo = { id: Date.now(), ...form, lastSync: "미동기화", status: "pending", files: 0, forms: 0 };
    setRepos(prev => [...prev, newRepo]);
    setForm({ name: "", url: "", branch: "main", authType: "http", token: "" });
    setShowAdd(false);
  };

  const handleDelete = (id) => setRepos(prev => prev.filter(r => r.id !== id));

  const handleAnalyze = (id, mode) => {
    setAnalyzing({ id, mode });
    setProgress(prev => ({ ...prev, [id]: 0 }));
    const timer = setInterval(() => {
      setProgress(prev => {
        const cur = (prev[id] || 0) + Math.random() * 12;
        if (cur >= 100) {
          clearInterval(timer);
          setAnalyzing(null);
          setRepos(rp => rp.map(r => r.id === id ? { ...r, status: "synced", lastSync: new Date().toLocaleString("ko"), files: r.files || 42, forms: r.forms || 8 } : r));
          return { ...prev, [id]: 100 };
        }
        return { ...prev, [id]: Math.min(cur, 99) };
      });
    }, 200);
  };

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
        <div style={{ fontSize: 13, color: "#64748b" }}>연동된 Git 저장소를 관리하고 분석을 실행합니다.</div>
        <button style={S.btn("primary")} onClick={() => setShowAdd(v => !v)}>
          <PlusIcon /> 저장소 추가
        </button>
      </div>

      {/* Add Form */}
      {showAdd && (
        <div style={{ ...S.card, border: "1px solid #3b82f644", marginBottom: 20 }}>
          <div style={S.cardTitle}><PlusIcon /> 새 저장소 연동</div>
          <div style={S.grid2}>
            <div>
              <div style={{ fontSize: 11, color: "#475569", marginBottom: 5 }}>저장소 이름</div>
              <input style={S.input} placeholder="ex) UB4R" value={form.name} onChange={e => setForm(p => ({ ...p, name: e.target.value }))} />
            </div>
            <div>
              <div style={{ fontSize: 11, color: "#475569", marginBottom: 5 }}>Branch</div>
              <input style={S.input} placeholder="main" value={form.branch} onChange={e => setForm(p => ({ ...p, branch: e.target.value }))} />
            </div>
          </div>
          <div style={{ marginTop: 12 }}>
            <div style={{ fontSize: 11, color: "#475569", marginBottom: 5 }}>Git URL</div>
            <input style={S.input} placeholder="http://사내git/myproject.git" value={form.url} onChange={e => setForm(p => ({ ...p, url: e.target.value }))} />
          </div>
          <div style={{ marginTop: 12 }}>
            <div style={{ fontSize: 11, color: "#475569", marginBottom: 5 }}>인증 방식</div>
            <div style={{ display: "flex", gap: 8 }}>
              {["http", "ssh", "token"].map(t => (
                <button key={t} style={{ ...S.btn(form.authType === t ? "primary" : "default"), fontSize: 11 }} onClick={() => setForm(p => ({ ...p, authType: t }))}>
                  {t.toUpperCase()}
                </button>
              ))}
            </div>
          </div>
          {form.authType === "token" && (
            <div style={{ marginTop: 12 }}>
              <div style={{ fontSize: 11, color: "#475569", marginBottom: 5 }}>Access Token</div>
              <input style={S.input} type="password" placeholder="Personal Access Token" value={form.token} onChange={e => setForm(p => ({ ...p, token: e.target.value }))} />
            </div>
          )}
          <div style={{ display: "flex", gap: 8, marginTop: 16 }}>
            <button style={S.btn("primary")} onClick={handleAdd}><CheckIcon /> 저장소 등록</button>
            <button style={S.btn("default")} onClick={() => setShowAdd(false)}><XIcon /> 취소</button>
          </div>
        </div>
      )}

      {/* Repo Cards */}
      {repos.map(repo => (
        <div key={repo.id} style={{ ...S.card, position: "relative", overflow: "hidden" }}>
          {/* header */}
          <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", marginBottom: 14 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <StatusDot status={analyzing?.id === repo.id ? "analyzing" : repo.status} />
              <div>
                <div style={{ fontSize: 14, fontWeight: 700, color: "#f1f5f9" }}>{repo.name}</div>
                <div style={{ fontSize: 10, color: "#475569", marginTop: 2, fontFamily: "monospace" }}>{repo.url}</div>
              </div>
            </div>
            <div style={{ display: "flex", gap: 6 }}>
              <span style={S.tag("#3b82f6")}>{repo.branch}</span>
              <span style={S.tag(repo.status === "synced" ? "#10b981" : "#f59e0b")}>
                {analyzing?.id === repo.id ? "분석중..." : repo.status === "synced" ? "동기화됨" : "대기"}
              </span>
            </div>
          </div>

          {/* Stats */}
          <div style={{ display: "flex", gap: 20, marginBottom: 14 }}>
            <div style={{ fontSize: 11, color: "#64748b" }}>📁 {repo.files} files</div>
            <div style={{ fontSize: 11, color: "#64748b" }}>🪟 {repo.forms} forms</div>
            <div style={{ fontSize: 11, color: "#64748b" }}>🕒 {repo.lastSync}</div>
          </div>

          {/* Progress */}
          {analyzing?.id === repo.id && (
            <div style={{ marginBottom: 14 }}>
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4 }}>
                <span style={{ fontSize: 10, color: "#94a3b8" }}>{analyzing.mode === "full" ? "전체 분석" : analyzing.mode === "incremental" ? "증분 분석" : "XML 주석 삽입"} 진행 중...</span>
                <span style={{ fontSize: 10, color: "#3b82f6", fontWeight: 700 }}>{Math.round(progress[repo.id] || 0)}%</span>
              </div>
              <ProgressBar pct={progress[repo.id] || 0} color="#3b82f6" />
            </div>
          )}

          {/* Actions */}
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <button style={S.btn("primary")} onClick={() => handleAnalyze(repo.id, "full")} disabled={!!analyzing}>
              <AnalyzeIcon /> 전체 분석
            </button>
            <button style={S.btn("success")} onClick={() => handleAnalyze(repo.id, "incremental")} disabled={!!analyzing}>
              <RefreshIcon /> 증분 분석
            </button>
            <button style={S.btn("warning")} onClick={() => handleAnalyze(repo.id, "xml")} disabled={!!analyzing}>
              <CodeIcon /> XML 주석 삽입
            </button>
            <button style={{ ...S.btn("default"), marginLeft: "auto" }} onClick={() => handleDelete(repo.id)}>
              <TrashIcon /> 삭제
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}

// Docs Browser
function PageDocs({ docs }) {
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState(null);

  const filtered = docs.filter(d => {
    const matchFilter = filter === "all" || d.type === filter || d.repo === filter;
    const matchSearch = !search || d.name.toLowerCase().includes(search.toLowerCase()) || d.summary.toLowerCase().includes(search.toLowerCase());
    return matchFilter && matchSearch;
  });

  const repos = [...new Set(docs.map(d => d.repo))];

  if (selected) {
    const d = docs.find(doc => doc.id === selected);
    return (
      <div>
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 20 }}>
          <button style={S.btn("default")} onClick={() => setSelected(null)}>← 목록</button>
          <span style={{ fontSize: 14, fontWeight: 700, color: "#f1f5f9" }}>{d.name}</span>
          <span style={S.tag(d.type === "Form" ? "#8b5cf6" : "#f59e0b")}>{d.type}</span>
          <span style={{ ...S.tag("#3b82f6"), marginLeft: 4 }}>{d.repo}</span>
        </div>

        <div style={S.grid2}>
          <div>
            <div style={S.card}>
              <div style={S.cardTitle}>📋 개요</div>
              <p style={{ fontSize: 12.5, color: "#94a3b8", lineHeight: 1.7 }}>{d.summary}</p>
              <div style={{ ...S.divider }} />
              <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                {[["라인 수", d.lines.toLocaleString()], ["이벤트 핸들러", d.events + "개"], ["마지막 분석", d.updatedAt]].map(([k, v]) => (
                  <div key={k} style={{ display: "flex", justifyContent: "space-between" }}>
                    <span style={{ fontSize: 11, color: "#475569" }}>{k}</span>
                    <span style={{ fontSize: 11, color: "#94a3b8", fontWeight: 600 }}>{v}</span>
                  </div>
                ))}
              </div>
            </div>

            <div style={S.card}>
              <div style={S.cardTitle}>⚡ 이벤트 핸들러</div>
              <table style={S.table}>
                <thead>
                  <tr>
                    <th style={S.th}>핸들러</th>
                    <th style={S.th}>트리거</th>
                    <th style={S.th}>동작</th>
                  </tr>
                </thead>
                <tbody>
                  {[
                    ["btnStart_Click", "시작 버튼", "프로그램 수집 시작"],
                    ["btnStop_Click", "중지 버튼", "수집 중지 및 상태 갱신"],
                    ["timer_Sec_Tick", "1초 타이머", "현재 시각 갱신"],
                    ["frmMain_Load", "폼 로드", "초기 데이터 및 설정 로드"],
                  ].slice(0, d.events > 0 ? 4 : 0).map(([h, t, a]) => (
                    <tr key={h}>
                      <td style={{ ...S.td, color: "#93c5fd", fontFamily: "monospace", fontSize: 11 }}>{h}</td>
                      <td style={S.td}>{t}</td>
                      <td style={{ ...S.td, color: "#64748b" }}>{a}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div>
            <div style={S.card}>
              <div style={S.cardTitle}>📝 XML 주석 미리보기</div>
              <div style={S.codeBlock}>
{`/// <summary>
/// ${d.summary}
/// </summary>
/// <remarks>
/// Repository: ${d.repo}
/// Type: ${d.type}
/// Last analyzed: ${d.updatedAt}
/// </remarks>
public partial class ${d.name} : MetroForm
{
    // ...
}`}
              </div>
            </div>

            <div style={S.card}>
              <div style={S.cardTitle}>🔗 연결 화면</div>
              {["RecoverySettingForm", "TagSettingForm", "LogViewForm"].slice(0, 3).map(f => (
                <div key={f} style={{ display: "flex", alignItems: "center", gap: 8, padding: "7px 0", borderBottom: "1px solid #13161d" }}>
                  <ChevronRight />
                  <span style={{ fontSize: 12, color: "#93c5fd" }}>{f}</span>
                  <span style={{ fontSize: 10, color: "#334155", marginLeft: "auto" }}>ShowDialog()</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div>
      {/* Filters */}
      <div style={{ display: "flex", gap: 8, marginBottom: 16, flexWrap: "wrap", alignItems: "center" }}>
        <div style={{ position: "relative", flex: 1, minWidth: 200 }}>
          <div style={{ position: "absolute", left: 10, top: "50%", transform: "translateY(-50%)", color: "#475569" }}><SearchIcon /></div>
          <input style={{ ...S.input, paddingLeft: 32 }} placeholder="클래스명 또는 설명 검색..." value={search} onChange={e => setSearch(e.target.value)} />
        </div>
        <div style={{ display: "flex", gap: 6 }}>
          {["all", "Form", "Class", ...repos].map(f => (
            <button key={f} style={{ ...S.btn(filter === f ? "primary" : "default"), fontSize: 11 }} onClick={() => setFilter(f)}>
              {f === "all" ? "전체" : f}
            </button>
          ))}
        </div>
      </div>

      {/* Table */}
      <div style={S.card}>
        <table style={S.table}>
          <thead>
            <tr>
              <th style={S.th}>클래스명</th>
              <th style={S.th}>저장소</th>
              <th style={S.th}>유형</th>
              <th style={S.th}>설명</th>
              <th style={S.th}>라인</th>
              <th style={S.th}>이벤트</th>
              <th style={S.th}>분석일</th>
              <th style={S.th}></th>
            </tr>
          </thead>
          <tbody>
            {filtered.map(d => (
              <tr key={d.id} style={{ cursor: "pointer" }} onClick={() => setSelected(d.id)}>
                <td style={{ ...S.td, color: "#93c5fd", fontWeight: 700 }}>{d.name}</td>
                <td style={S.td}><span style={S.tag("#3b82f6")}>{d.repo}</span></td>
                <td style={S.td}><span style={S.tag(d.type === "Form" ? "#8b5cf6" : "#f59e0b")}>{d.type}</span></td>
                <td style={{ ...S.td, maxWidth: 260, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", color: "#64748b" }}>{d.summary}</td>
                <td style={{ ...S.td, color: "#64748b" }}>{d.lines.toLocaleString()}</td>
                <td style={{ ...S.td, color: "#64748b" }}>{d.events}</td>
                <td style={{ ...S.td, color: "#334155" }}>{d.updatedAt}</td>
                <td style={S.td}><button style={{ ...S.btn("default"), padding: "4px 10px", fontSize: 11 }}>보기</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// Flow Diagram
function PageFlow() {
  const svgRef = useRef();
  const W = 780, H = 340;

  const getEdgePos = (from, to) => {
    const f = FLOW_NODES.find(n => n.id === from);
    const t = FLOW_NODES.find(n => n.id === to);
    if (!f || !t) return null;
    return { x1: f.x + 70, y1: f.y + 20, x2: t.x, y2: t.y + 20, mx: (f.x + 70 + t.x) / 2, my: (f.y + 20 + t.y + 20) / 2 };
  };

  return (
    <div>
      <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
        {["UB4R", "WaterMgmt"].map(r => (
          <button key={r} style={S.btn("default")}>{r}</button>
        ))}
        <div style={{ marginLeft: "auto", display: "flex", gap: 6 }}>
          <button style={S.btn("default")}><SearchIcon /> Mermaid 보기</button>
        </div>
      </div>

      <div style={S.card}>
        <div style={S.cardTitle}><FlowIcon /> 화면 흐름 다이어그램 · UB4R</div>
        <div style={{ overflowX: "auto" }}>
          <svg ref={svgRef} width={W} height={H} style={{ display: "block" }}>
            <defs>
              <marker id="arrow" markerWidth="8" markerHeight="6" refX="8" refY="3" orient="auto">
                <polygon points="0 0, 8 3, 0 6" fill="#2d3a52" />
              </marker>
            </defs>
            {/* Edges */}
            {FLOW_EDGES.map((e, i) => {
              const pos = getEdgePos(e.from, e.to);
              if (!pos) return null;
              return (
                <g key={i}>
                  <line x1={pos.x1} y1={pos.y1} x2={pos.x2} y2={pos.y2} stroke="#2d3a52" strokeWidth={1.5} markerEnd="url(#arrow)" />
                  <rect x={pos.mx - 38} y={pos.my - 9} width={76} height={18} rx={4} fill="#0d0f14" stroke="#1e2330" />
                  <text x={pos.mx} y={pos.my + 4} textAnchor="middle" fill="#475569" fontSize={9} fontFamily="monospace">{e.label}</text>
                </g>
              );
            })}
            {/* Nodes */}
            {FLOW_NODES.map(n => (
              <g key={n.id}>
                <rect x={n.x} y={n.y} width={140} height={40} rx={8} fill={n.color + "18"} stroke={n.color + "66"} strokeWidth={1.5} />
                <text x={n.x + 70} y={n.y + 15} textAnchor="middle" fill={n.color} fontSize={11} fontWeight="700" fontFamily="monospace">{n.label}</text>
                <text x={n.x + 70} y={n.y + 29} textAnchor="middle" fill="#475569" fontSize={9} fontFamily="monospace">Form</text>
              </g>
            ))}
          </svg>
        </div>
      </div>

      {/* Mermaid Source */}
      <div style={S.card}>
        <div style={S.cardTitle}><CodeIcon /> Mermaid 소스</div>
        <div style={S.codeBlock}>
{`flowchart TD
  frmLogin -->|로그인 성공| frmMain
  frmMain -->|태그설정 클릭| frmSetTag
  frmMain -->|복구 클릭| RecoverySettingForm
  frmMain -->|알람조회| AlarmViewForm
  AlarmViewForm -->|로그 열기| LogViewForm`}
        </div>
      </div>
    </div>
  );
}

// Chatbot
function PageChat() {
  const [messages, setMessages] = useState(CHAT_INITIAL);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef();

  const EXAMPLES = [
    "frmMain에서 이중화 상태를 체크하는 로직은?",
    "복구 기능 관련 이벤트 핸들러 목록",
    "TCP 전송 실패 시 처리 흐름",
    "태그 설정 화면에서 DB 저장하는 메서드",
  ];

  const ANSWERS = {
    default: [
      { text: "관련 코드를 검색했습니다. `frmMain.cs` 내 `timer_Sec_Tick` 이벤트 핸들러에서 이중화 상태를 주기적으로 확인합니다.", code: `// frmMain.cs:328\nprivate void timer_Sec_Tick(object sender, EventArgs e)\n{\n    UpdateDualStatus();\n    cardDual.UpdateRow(0, toolStatus_Active.Text,\n        toolStatus_Active.Text == "Primary"\n        ? StatusType.Green : StatusType.Orange);\n}` },
      { text: "`TxService.cs`에서 TCP 연결 실패 처리를 담당합니다. 연결 실패 시 `recoveryQueue`에 데이터를 적재하고 재시도합니다.", code: `// TxService.cs:145\nprivate void HandleSendFailure(DataTable dt)\n{\n    recoveryQueue.Enqueue(dt);\n    LogService.Warn("TCP 전송 실패 - 복구 큐 적재");\n    StartRecoveryTimer();\n}` },
    ]
  };

  const send = () => {
    if (!input.trim() || loading) return;
    const userMsg = { role: "user", text: input };
    setMessages(p => [...p, userMsg]);
    setInput("");
    setLoading(true);

    setTimeout(() => {
      const pool = ANSWERS.default;
      const ans = pool[messages.length % pool.length];
      setMessages(p => [...p, { role: "assistant", text: ans.text, code: ans.code, sources: ["frmMain.cs:328", "TxService.cs:145"] }]);
      setLoading(false);
    }, 1200 + Math.random() * 600);
  };

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  return (
    <div style={{ ...S.chatWrap, height: "calc(100vh - 130px)" }}>
      {/* Suggestions */}
      <div style={{ padding: "12px 20px", borderBottom: "1px solid #1e2330", display: "flex", gap: 6, flexWrap: "wrap" }}>
        <span style={{ fontSize: 10, color: "#334155", marginRight: 4, lineHeight: "26px" }}>예시 질문</span>
        {EXAMPLES.map(e => (
          <button key={e} style={{ ...S.btn("default"), fontSize: 10.5, padding: "3px 10px" }} onClick={() => setInput(e)}>
            {e}
          </button>
        ))}
      </div>

      {/* Messages */}
      <div style={S.chatMessages}>
        {messages.map((m, i) => (
          <div key={i}>
            <div style={S.chatBubble(m.role)}>
              {m.text}
              {m.code && <div style={S.codeBlock}>{m.code}</div>}
              {m.sources && (
                <div style={{ marginTop: 8, display: "flex", gap: 6, flexWrap: "wrap" }}>
                  {m.sources.map(s => <span key={s} style={{ ...S.tag("#10b981"), fontSize: 10 }}>📄 {s}</span>)}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div style={S.chatBubble("assistant")}>
            <span style={{ color: "#3b82f6" }}>● </span>
            <span style={{ color: "#3b82f699" }}>분석 중...</span>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div style={S.chatInput}>
        <input
          style={{ ...S.input, flex: 1 }}
          placeholder="코드베이스에 대해 자연어로 질문하세요..."
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === "Enter" && send()}
        />
        <button style={{ ...S.btn("primary"), padding: "8px 14px" }} onClick={send} disabled={loading}>
          <SendIcon />
        </button>
      </div>
    </div>
  );
}

// Analysis Control
function PageAnalysis({ repos }) {
  const [selectedRepo, setSelectedRepo] = useState(repos[0]?.id || null);
  const [mode, setMode] = useState("full");
  const [options, setOptions] = useState({ skipDesigner: true, generateEmbedding: true, xmlInsert: false, dryRun: false, batchSize: 10 });
  const [running, setRunning] = useState(false);
  const [log, setLog] = useState([]);
  const [pct, setPct] = useState(0);

  const LOGS_MOCK = [
    "[INFO] Git pull 완료 → 변경 파일 12개 감지",
    "[INFO] Designer.cs 3개 제외",
    "[PARSE] frmMain.cs → 클래스 1개, 메서드 47개",
    "[PARSE] TxService.cs → 클래스 1개, 메서드 12개",
    "[AI] Gemini 분석 시작 (batch=10)",
    "[AI] frmMain 분석 완료 → 캐시 저장",
    "[EMBED] 임베딩 생성 중 (768차원)",
    "[DOC] frmMain.md 생성",
    "[DOC] flowchart.md 생성",
    "[XML] XML 주석 삽입 대기 중...",
    "[DONE] 분석 완료",
  ];

  const start = () => {
    setRunning(true);
    setLog([]);
    setPct(0);
    let i = 0;
    const timer = setInterval(() => {
      if (i < LOGS_MOCK.length) {
        setLog(p => [...p, LOGS_MOCK[i]]);
        setPct(Math.round(((i + 1) / LOGS_MOCK.length) * 100));
        i++;
      } else {
        clearInterval(timer);
        setRunning(false);
      }
    }, 400);
  };

  return (
    <div>
      <div style={S.grid2}>
        {/* Config */}
        <div>
          <div style={S.card}>
            <div style={S.cardTitle}><SettingsIcon /> 분석 설정</div>

            <div style={{ marginBottom: 14 }}>
              <div style={{ fontSize: 11, color: "#475569", marginBottom: 6 }}>대상 저장소</div>
              <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                {repos.map(r => (
                  <div key={r.id} style={{ display: "flex", alignItems: "center", gap: 8, padding: "8px 12px", borderRadius: 6, border: `1px solid ${selectedRepo === r.id ? "#3b82f644" : "#1e2330"}`, background: selectedRepo === r.id ? "#1d253522" : "transparent", cursor: "pointer" }} onClick={() => setSelectedRepo(r.id)}>
                    <StatusDot status={r.status} />
                    <span style={{ fontSize: 12, color: selectedRepo === r.id ? "#93c5fd" : "#64748b", fontWeight: selectedRepo === r.id ? 700 : 400 }}>{r.name}</span>
                    <span style={{ marginLeft: "auto", fontSize: 10, color: "#334155" }}>{r.branch}</span>
                  </div>
                ))}
              </div>
            </div>

            <div style={S.divider} />

            <div style={{ marginBottom: 14 }}>
              <div style={{ fontSize: 11, color: "#475569", marginBottom: 6 }}>분석 모드</div>
              <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                {[
                  { id: "full", label: "전체 분석", desc: "모든 .cs 파일을 재분석합니다." },
                  { id: "incremental", label: "증분 분석", desc: "마지막 커밋 이후 변경 파일만 분석합니다." },
                  { id: "xml", label: "XML 주석 삽입만", desc: "문서 생성 없이 주석만 삽입합니다." },
                ].map(m => (
                  <div key={m.id} style={{ display: "flex", alignItems: "flex-start", gap: 10, padding: "8px 12px", borderRadius: 6, border: `1px solid ${mode === m.id ? "#3b82f644" : "#1e2330"}`, background: mode === m.id ? "#1d2535" : "transparent", cursor: "pointer" }} onClick={() => setMode(m.id)}>
                    <div style={{ width: 14, height: 14, borderRadius: "50%", border: `2px solid ${mode === m.id ? "#3b82f6" : "#334155"}`, background: mode === m.id ? "#3b82f6" : "transparent", flexShrink: 0, marginTop: 1 }} />
                    <div>
                      <div style={{ fontSize: 12, color: mode === m.id ? "#93c5fd" : "#64748b", fontWeight: 600 }}>{m.label}</div>
                      <div style={{ fontSize: 10, color: "#334155", marginTop: 2 }}>{m.desc}</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div style={S.divider} />

            <div style={{ marginBottom: 14 }}>
              <div style={{ fontSize: 11, color: "#475569", marginBottom: 8 }}>옵션</div>
              {[
                { key: "skipDesigner", label: "Designer.cs 제외" },
                { key: "generateEmbedding", label: "임베딩 생성 (pgvector)" },
                { key: "xmlInsert", label: "XML 주석 자동 삽입" },
                { key: "dryRun", label: "Dry-run (미리보기만)" },
              ].map(o => (
                <div key={o.key} style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "6px 0" }}>
                  <span style={{ fontSize: 12, color: "#94a3b8" }}>{o.label}</span>
                  <div style={{ width: 36, height: 20, borderRadius: 10, background: options[o.key] ? "#3b82f6" : "#1e2330", cursor: "pointer", position: "relative", transition: "background .2s" }} onClick={() => setOptions(p => ({ ...p, [o.key]: !p[o.key] }))}>
                    <div style={{ width: 14, height: 14, borderRadius: "50%", background: "#fff", position: "absolute", top: 3, left: options[o.key] ? 19 : 3, transition: "left .2s" }} />
                  </div>
                </div>
              ))}
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "6px 0" }}>
                <span style={{ fontSize: 12, color: "#94a3b8" }}>Batch 크기</span>
                <input style={{ ...S.input, width: 60, textAlign: "center", padding: "4px 8px" }} type="number" value={options.batchSize} onChange={e => setOptions(p => ({ ...p, batchSize: +e.target.value }))} min={1} max={20} />
              </div>
            </div>

            <button style={{ ...S.btn("primary"), width: "100%", justifyContent: "center", padding: "10px" }} onClick={start} disabled={running}>
              {running ? <><RefreshIcon /> 분석 진행 중...</> : <><AnalyzeIcon /> 분석 시작</>}
            </button>
          </div>
        </div>

        {/* Log */}
        <div>
          <div style={S.card}>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 14 }}>
              <div style={S.cardTitle}><CodeIcon /> 실행 로그</div>
              {running && <span style={{ fontSize: 10, color: "#3b82f6", fontWeight: 700 }}>{pct}%</span>}
            </div>
            {running && <ProgressBar pct={pct} color="#3b82f6" />}
            <div style={{ marginTop: 12, background: "#0d0f14", border: "1px solid #1e2330", borderRadius: 6, padding: "12px 14px", minHeight: 360, maxHeight: 480, overflowY: "auto" }}>
              {log.length === 0 ? (
                <div style={{ color: "#334155", fontSize: 11 }}>분석을 시작하면 여기에 로그가 표시됩니다.</div>
              ) : log.map((l, i) => {
                const c = l.startsWith("[INFO]") ? "#93c5fd" : l.startsWith("[PARSE]") ? "#a78bfa" : l.startsWith("[AI]") ? "#f59e0b" : l.startsWith("[EMBED]") ? "#6366f1" : l.startsWith("[DOC]") ? "#10b981" : l.startsWith("[XML]") ? "#e879f9" : l.startsWith("[DONE]") ? "#34d399" : "#64748b";
                return <div key={i} style={{ fontSize: 11, color: c, lineHeight: 1.8, fontFamily: "monospace" }}>{l}</div>;
              })}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// ── Main App ──────────────────────────────────────────────────────────────────
export default function App() {
  const [page, setPage] = useState("dashboard");
  const [repos, setRepos] = useState(REPOS);

  const NAV = [
    { id: "dashboard", label: "대시보드", icon: <HomeIcon /> },
    { section: "소스 관리" },
    { id: "repos", label: "저장소 관리", icon: <GitIcon /> },
    { id: "analysis", label: "분석 실행", icon: <AnalyzeIcon /> },
    { section: "문서" },
    { id: "docs", label: "문서 브라우저", icon: <DocIcon /> },
    { id: "flow", label: "화면 흐름도", icon: <FlowIcon /> },
    { section: "AI" },
    { id: "chat", label: "AI 챗봇", icon: <ChatIcon /> },
  ];

  const PAGE_TITLES = {
    dashboard: { title: "대시보드", sub: "AutoDocs · WinForms C# 자동 문서화" },
    repos: { title: "저장소 관리", sub: "Git 저장소 연동 및 동기화 관리" },
    analysis: { title: "분석 실행", sub: "전체 / 증분 / XML 주석 삽입 실행" },
    docs: { title: "문서 브라우저", sub: "생성된 Form / Class 문서 탐색" },
    flow: { title: "화면 흐름도", sub: "Form 간 ShowDialog 호출 관계 시각화" },
    chat: { title: "AI 챗봇", sub: "RAG 기반 코드베이스 자연어 질의" },
  };

  const renderPage = () => {
    switch (page) {
      case "dashboard": return <PageDashboard repos={repos} docs={DOCS} onNavigate={setPage} />;
      case "repos": return <PageRepos repos={repos} setRepos={setRepos} />;
      case "analysis": return <PageAnalysis repos={repos} />;
      case "docs": return <PageDocs docs={DOCS} />;
      case "flow": return <PageFlow />;
      case "chat": return <PageChat />;
      default: return null;
    }
  };

  const pt = PAGE_TITLES[page] || { title: page, sub: "" };

  return (
    <div style={S.wrap}>
      {/* Sidebar */}
      <div style={S.sidebar}>
        <div style={S.sidebarTop}>
          <div style={S.logo}>
            <div style={S.logoDot} />
            AutoDocs
          </div>
          <div style={S.logoSub}>WINFORMS ANALYZER</div>
        </div>
        <nav style={S.nav}>
          {NAV.map((item, i) =>
            item.section ? (
              <div key={i} style={S.navSection}>{item.section}</div>
            ) : (
              <div key={item.id} style={S.navItem(page === item.id)} onClick={() => setPage(item.id)}>
                {item.icon}
                {item.label}
                {item.id === "chat" && <span style={{ marginLeft: "auto", ...S.badge("#a855f7") }}>AI</span>}
              </div>
            )
          )}
        </nav>
        <div style={{ padding: "12px 16px", borderTop: "1px solid #1e2330" }}>
          <div style={{ fontSize: 10, color: "#334155" }}>gemini-2.5-flash</div>
          <div style={{ fontSize: 10, color: "#1e3a2f", marginTop: 2 }}>● pgvector 연결됨</div>
        </div>
      </div>

      {/* Main */}
      <div style={S.main}>
        <div style={S.header}>
          <div>
            <div style={S.headerTitle}>{pt.title}</div>
            <div style={S.headerSub}>{pt.sub}</div>
          </div>
          <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
            <span style={S.badge("#10b981")}>v2.0</span>
            <span style={S.badge("#3b82f6")}>Phase 1 완료</span>
          </div>
        </div>
        <div style={S.content}>
          {renderPage()}
        </div>
      </div>
    </div>
  );
}
