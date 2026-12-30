import { BrowserRouter, Routes, Route, Navigate, Link, Outlet, useLocation, useNavigate } from "react-router-dom";
import { useState, useEffect, useRef } from "react";
import axios from "axios";
import {
  ArrowRight,
  BookOpen,
  Bug,
  Check,
  Clock3,
  CloudSun,
  History as HistoryIcon,
  LayoutDashboard,
  Leaf,
  LogOut,
  Menu,
  MessageCircle,
  ScanLine,
  ShieldCheck,
  Sprout,
  Tractor,
  Users,
  X,
} from "lucide-react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const getToken = () => localStorage.getItem("token");
const api = () => {
  const token = getToken();
  const client = axios.create({ baseURL: API, headers: token ? { Authorization: `Bearer ${token}` } : {} });
  client.interceptors.response.use(response => response, error => {
    if (error.response?.status === 401 && token === getToken()) {
      localStorage.removeItem("token");
      localStorage.removeItem("user");
      if (window.location.pathname !== "/login") window.location.assign("/login");
    }
    return Promise.reject(error);
  });
  return client;
};
const getErrorMessage = (error, fallback) => {
  const detail = error.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) return detail.map(item=>item.msg).filter(Boolean).join(" ") || fallback;
  return fallback;
};
const symptomOptions = {
  Tomato: [
    ["concentric_spots", "Brown spots with concentric rings"],
    ["yellow_lower_leaves", "Yellowing that starts on lower leaves"],
    ["water_soaked_spots", "Dark, water-soaked leaf patches"],
    ["white_growth", "White growth on the underside of leaves"],
    ["rapid_spread", "Symptoms spreading quickly in cool, wet weather"],
  ],
  Potato: [
    ["concentric_spots", "Brown spots with concentric rings"],
    ["yellow_lower_leaves", "Yellowing that starts on lower leaves"],
    ["water_soaked_spots", "Dark, water-soaked leaf patches"],
    ["white_growth", "White growth on the underside of leaves"],
    ["rapid_spread", "Symptoms spreading quickly in cool, wet weather"],
  ],
  Corn: [
    ["orange_pustules", "Raised orange or brown powdery pustules"],
    ["long_gray_lesions", "Long gray or tan lesions on leaves"],
  ],
};

function Login({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const submit = async (e) => {
    e.preventDefault();
    setErr("");
    setLoading(true);
    try {
      const r = await axios.post(`${API}/api/auth/login`, { email, password });
      localStorage.setItem("token", r.data.access_token);
      onLogin(r.data.user);
      navigate("/dashboard", { replace: true });
    } catch (error) {
      setErr(getErrorMessage(error, "Unable to sign in. Please check your credentials and try again."));
    } finally {
      setLoading(false);
    }
  };
  return (
    <div className="auth-screen">
      <form onSubmit={submit} className="auth-card space-y-5">
        <div className="auth-mark" aria-hidden="true"><Sprout size={24} /></div>
        <div className="text-center">
          <p className="text-sm font-semibold uppercase tracking-widest text-green-700">Smart Crop</p>
          <h1 className="mt-2 text-2xl font-bold text-green-950">Welcome back</h1>
          <p className="mt-1 text-sm text-gray-600">Sign in to manage your crop workspace.</p>
        </div>
        <label className="block space-y-1.5 text-sm font-medium" htmlFor="login-email">
          Email address
          <input id="login-email" className="field-control" type="email" autoComplete="email" required value={email} onChange={e=>setEmail(e.target.value)} />
        </label>
        <label className="block space-y-1.5 text-sm font-medium" htmlFor="login-password">
          Password
          <input id="login-password" className="field-control" type="password" autoComplete="current-password" required value={password} onChange={e=>setPassword(e.target.value)} />
        </label>
        {err && <p role="alert" aria-live="polite" className="status-message status-error">{err}</p>}
        <button disabled={loading} className="primary-action w-full">{loading ? "Signing in..." : "Sign in"}</button>
        <p className="text-center text-sm text-gray-600">New to Smart Crop? <Link to="/register" className="font-semibold text-green-800 underline-offset-4 hover:underline">Create an account</Link></p>
      </form>
    </div>
  );
}

function Register() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const submit = async (e) => {
    e.preventDefault();
    setErr("");
    setLoading(true);
    try {
      await axios.post(`${API}/api/auth/register`, { email, password, full_name: name });
      navigate("/login", { replace: true });
    } catch (error) {
      setErr(getErrorMessage(error, "Unable to create the account. Please try again."));
    } finally {
      setLoading(false);
    }
  };
  return (
    <div className="auth-screen">
      <form onSubmit={submit} className="auth-card space-y-5">
        <div className="auth-mark" aria-hidden="true"><Sprout size={24} /></div>
        <div className="text-center">
          <p className="text-sm font-semibold uppercase tracking-widest text-green-700">Smart Crop</p>
          <h1 className="mt-2 text-2xl font-bold text-green-950">Create your account</h1>
          <p className="mt-1 text-sm text-gray-600">Get a clear view of your growing season.</p>
        </div>
        <label className="block space-y-1.5 text-sm font-medium" htmlFor="register-name">
          Full name
          <input id="register-name" className="field-control" autoComplete="name" required maxLength={120} value={name} onChange={e=>setName(e.target.value)} />
        </label>
        <label className="block space-y-1.5 text-sm font-medium" htmlFor="register-email">
          Email address
          <input id="register-email" className="field-control" type="email" autoComplete="email" required value={email} onChange={e=>setEmail(e.target.value)} />
        </label>
        <label className="block space-y-1.5 text-sm font-medium" htmlFor="register-password">
          Password
          <input id="register-password" className="field-control" type="password" autoComplete="new-password" required value={password} onChange={e=>setPassword(e.target.value)} />
        </label>
        {err && <p role="alert" aria-live="polite" className="status-message status-error">{err}</p>}
        <button disabled={loading} className="primary-action w-full">{loading ? "Creating account..." : "Create account"}</button>
        <p className="text-center text-sm text-gray-600">Already registered? <Link to="/login" className="font-semibold text-green-800 underline-offset-4 hover:underline">Sign in</Link></p>
      </form>
    </div>
  );
}

function Layout() {
  const navigate = useNavigate();
  const location = useLocation();
  const [menuOpen, setMenuOpen] = useState(false);
  useEffect(() => {
    const closeOnEscape = (event) => {
      if (event.key === "Escape") setMenuOpen(false);
    };
    window.addEventListener("keydown", closeOnEscape);
    return () => window.removeEventListener("keydown", closeOnEscape);
  }, []);
  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    navigate("/login", { replace: true });
  };
  const links = [
    ["/dashboard", "Dashboard", LayoutDashboard],
    ["/detect", "Disease check", ScanLine],
    ["/recommend", "Find a crop", Sprout],
    ["/history", "Scan history", HistoryIcon],
    ["/crops", "Crop guide", BookOpen],
    ["/diseases", "Disease guide", Bug],
    ["/farms", "My farms", Tractor],
    ["/weather", "Weather", CloudSun],
    ["/assistant", "Farm assistant", MessageCircle],
    ["/community", "Community", Users],
    ["/admin", "Admin overview", ShieldCheck],
  ];
  return (
    <div className="app-shell">
      <button
        className={`mobile-menu-scrim ${menuOpen ? "is-visible" : ""}`}
        aria-label="Close navigation menu"
        aria-hidden={!menuOpen}
        tabIndex={menuOpen ? 0 : -1}
        onClick={() => setMenuOpen(false)}
      />
      <aside id="primary-navigation" className={`app-sidebar ${menuOpen ? "is-open" : ""}`} aria-label="Primary navigation">
        <Link to="/dashboard" className="app-brand" onClick={()=>setMenuOpen(false)}>
          <span className="app-brand-mark"><Sprout size={23} aria-hidden="true" /></span>
          <span><span className="app-brand-name">Smart Crop</span><span className="app-brand-caption">Grow with confidence</span></span>
        </Link>
        <p className="app-nav-label">Workspace</p>
        <nav className="app-nav">
          {links.map(([path, label, Icon])=>(
            <Link key={path} to={path} onClick={()=>setMenuOpen(false)} className={`app-nav-link ${location.pathname === path ? "active" : ""}`} aria-current={location.pathname === path ? "page" : undefined}>
              <Icon size={18} aria-hidden="true" /><span>{label}</span>
            </Link>
          ))}
        </nav>
        <div className="app-sidebar-bottom">
          <div className="app-user-card">
            <span className="app-user-avatar" aria-hidden="true"><Leaf size={17} /></span>
            <div className="app-user-copy"><div className="app-user-name">Your farm workspace</div><div className="app-user-caption">Connected and ready</div></div>
          </div>
          <button onClick={logout} className="app-logout"><LogOut size={18} aria-hidden="true" /><span>Sign out</span></button>
        </div>
      </aside>
      <div className="app-main-column">
        <header className="app-mobile-header">
          <Link to="/dashboard" className="app-brand" onClick={()=>setMenuOpen(false)}>
            <span className="app-brand-mark"><Sprout size={20} aria-hidden="true" /></span>
            <span><span className="app-brand-name">Smart Crop</span><span className="app-brand-caption">Farm workspace</span></span>
          </Link>
          <button className="mobile-nav-toggle" aria-label={menuOpen ? "Close menu" : "Open menu"} aria-controls="primary-navigation" aria-expanded={menuOpen} onClick={() => setMenuOpen((open) => !open)}>
            {menuOpen ? <X size={20} aria-hidden="true" /> : <Menu size={20} aria-hidden="true" />}
          </button>
        </header>
        <main className="app-main"><div className="page-container"><Outlet /></div></main>
        <footer className="app-footer">Smart Crop provides general farming guidance. Confirm important crop-health decisions with a local agricultural specialist.</footer>
      </div>
    </div>
  );
}

function Protected({ children }) {
  return getToken() ? children : <Navigate to="/login" replace />;
}

function Card({ title, value }) { return <div className="bg-white p-4 rounded-xl shadow border border-gray-100"><p className="text-gray-500 text-sm">{title}</p><p className="text-2xl font-bold text-green-800">{value}</p></div>; }

function Dashboard() {
  const [data, setData] = useState(null);
  const [err, setErr] = useState("");
  useEffect(() => { api().get("/api/dashboard").then(r=>setData(r.data)).catch(()=>setErr("Dashboard could not be loaded.")); }, []);
  if (err) return <p role="alert" className="text-red-700">{err}</p>;
  if (!data) return <div className="py-10 text-center text-gray-600" role="status">Loading your farm overview...</div>;
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="mb-1 text-sm font-semibold uppercase tracking-wider text-green-700">Farm overview</p>
          <h1 className="text-2xl font-bold text-green-900">Your dashboard</h1>
          <p className="mt-1 text-gray-600">A quick look at crop checks saved to your workspace.</p>
        </div>
        <Link to="/detect" className="inline-flex min-h-11 items-center gap-2 rounded-xl bg-green-800 px-4 py-2 font-semibold text-white no-underline hover:bg-green-900">
          <ScanLine size={18} aria-hidden="true" /> Check a leaf
        </Link>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <Card title="Total Scans" value={data.total_scans} />
        <Card title="Healthy" value={data.healthy} />
        <Card title="Infected" value={data.infected} />
        <Card title="Disease %" value={data.disease_percentage + "%"} />
      </div>
      <div className="mb-3 flex items-center justify-between gap-4">
        <div><h2 className="text-xl font-semibold text-green-950">Recent checks</h2><p className="mt-1 text-sm text-gray-600">Your latest saved image-screening results.</p></div>
        <Link to="/history" className="text-sm font-semibold text-green-800 underline-offset-4 hover:underline">View history</Link>
      </div>
      {data.recent.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-green-200 bg-white p-8 text-center">
          <div className="mx-auto grid h-12 w-12 place-items-center rounded-full bg-green-50 text-green-800"><Leaf size={22} aria-hidden="true" /></div>
          <h3 className="mt-3 font-semibold text-green-950">Your first crop check starts here</h3>
          <p className="mx-auto mt-1 max-w-md text-sm text-gray-600">Upload a clear leaf photo or use the symptom screen. Photo results are experimental until a trained model is configured.</p>
          <Link to="/detect" className="mt-4 inline-flex items-center gap-2 font-semibold text-green-800 underline-offset-4 hover:underline">Open disease check <ArrowRight size={16} aria-hidden="true" /></Link>
        </div>
      ) : <div className="space-y-2">
        {data.recent.map(r=>(
          <div key={r.id} className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-gray-100 bg-white p-4">
            <span className="min-w-0"><span className="font-semibold text-green-950">{r.crop}</span><span className="text-gray-500"> · </span><b>{r.disease}</b><span className="ml-2 rounded-full bg-gray-100 px-2 py-1 text-xs text-gray-700">{r.status}</span></span>
            <span className="text-xs text-gray-500">{new Date(r.created_at).toLocaleDateString()} · heuristic score {(r.confidence * 100).toFixed(1)}%</span>
          </div>
        ))}
      </div>}
    </div>
  );
}

function Detect() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");
  const [cropName, setCropName] = useState("Tomato");
  const [symptoms, setSymptoms] = useState([]);
  const [screenResult, setScreenResult] = useState(null);
  const [screenErr, setScreenErr] = useState("");
  const [screenLoading, setScreenLoading] = useState(false);
  const [previewUrl, setPreviewUrl] = useState("");
  const previewRef = useRef("");
  useEffect(() => {
    return () => {
      if (previewRef.current) URL.revokeObjectURL(previewRef.current);
    };
  }, []);
  const selectFile = (selectedFile) => {
    if (previewRef.current) URL.revokeObjectURL(previewRef.current);
    previewRef.current = selectedFile ? URL.createObjectURL(selectedFile) : "";
    setPreviewUrl(previewRef.current);
    setFile(selectedFile);
  };
  const submit = async (e) => {
    e.preventDefault();
    if (!file) { setErr("Choose a leaf photo to continue."); return; }
    if (!file.type.startsWith("image/")) { setErr("Choose an image file."); return; }
    if (file.size > 10 * 1024 * 1024) { setErr("Choose an image smaller than 10 MB."); return; }
    const fd = new FormData(); fd.append("file", file);
    setLoading(true);
    setErr("");
    setResult(null);
    try {
      const r = await api().post("/api/detection/predict", fd);
      setResult(r.data);
    } catch (error) {
      setErr(error.response?.data?.detail || "The image could not be analyzed. Please try again.");
    } finally {
      setLoading(false);
    }
  };
  const screen = async (event) => {
    event.preventDefault();
    setScreenLoading(true);
    setScreenErr("");
    setScreenResult(null);
    try {
      const response = await api().post("/api/detection/screen", { crop_name: cropName, symptoms });
      setScreenResult(response.data);
    } catch (error) {
      setScreenErr(error.response?.data?.detail || "The symptom screen could not be completed.");
    } finally {
      setScreenLoading(false);
    }
  };
  return (
    <div>
      <h1 className="text-2xl font-bold mb-2 text-green-900">Crop disease check</h1>
      <p className="mb-6 max-w-2xl text-gray-600">Upload a clear leaf photo. The experimental color-and-texture classifier supports tomato, potato, and corn only; it is not a trained or validated model, and its scores are not calibrated probabilities.</p>
      <form onSubmit={submit} className="bg-white p-6 rounded-xl shadow border border-gray-100 space-y-4 max-w-2xl">
        <label className="block font-medium" htmlFor="leaf-image">Leaf photo <span className="font-normal text-gray-500">(JPEG, PNG, or WebP; up to 10 MB)</span></label>
        <input id="leaf-image" type="file" accept="image/jpeg,image/png,image/webp" aria-describedby="leaf-image-help" className="block w-full text-sm file:mr-3 file:rounded-lg file:border-0 file:bg-green-50 file:px-3 file:py-2 file:font-semibold file:text-green-900" onChange={e=>{selectFile(e.target.files[0] || null); setErr(""); setResult(null);}} />
        <p id="leaf-image-help" className="text-sm text-gray-600">For a useful photo, include one leaf in focus with even light and minimal background.</p>
        {previewUrl && <div className="flex items-start gap-4 rounded-xl border border-gray-100 bg-gray-50 p-3">
          <img src={previewUrl} alt="Preview of the selected leaf photo" className="h-24 w-24 rounded-lg object-cover" />
          <div className="min-w-0 flex-1"><p className="break-all text-sm font-medium">{file.name}</p><p className="mt-1 text-xs text-gray-600">{(file.size / (1024 * 1024)).toFixed(2)} MB</p></div>
          <button type="button" onClick={()=>{selectFile(null); setResult(null);}} className="rounded-lg px-3 py-2 text-sm font-semibold text-red-700 hover:bg-red-50">Remove photo</button>
        </div>}
        <button className="primary-action w-full" disabled={loading}>{loading ? "Analyzing photo..." : "Analyze leaf photo"}</button>
      </form>
      {err && <p role="alert" aria-live="polite" className="status-message status-error mt-4 max-w-2xl">{err}</p>}
      {result && (
        <div className="mt-6 bg-white p-6 rounded-xl shadow border border-gray-100 max-w-2xl">
          <h2 className="text-xl font-bold text-green-900">{result.crop_name} - {result.disease_name}</h2>
          <p className="mb-2">Screening status: <b>{result.status}</b> | Experimental match score: <b>{(result.confidence * 100).toFixed(2)}%</b></p>
          <p className="status-message status-notice mb-3">This experimental color-and-texture result is not a confirmed diagnosis. The score is not a calibrated probability. Model version: {result.model_version}.</p>
          <p className="mb-2">{result.description}</p>
          <p className="mb-2"><b>Symptoms:</b> {result.symptoms}</p>
          <p className="mb-2"><b>Prevention:</b> {result.prevention}</p>
          <p className="mb-2"><b>Treatment:</b> {result.treatment}</p>
          {result.candidates?.length > 0 && <ul>{result.candidates.map(item=><li key={item.name}>{item.name}: {(item.confidence * 100).toFixed(2)}% heuristic score</li>)}</ul>}
          <img src={new URL(result.image_url, API).toString()} alt="Uploaded leaf photo analyzed by the experimental screening tool" className="mt-4 max-h-64 rounded-xl border border-gray-200" />
        </div>
      )}
      <section className="mt-8 max-w-2xl">
        <h2 className="text-xl font-bold text-green-900">Screen by observed symptoms</h2>
        <p className="mb-4 mt-1 text-gray-600">Choose signs you can see to compare them with common diseases. This is a symptom screen, not an AI photo diagnosis.</p>
        <form onSubmit={screen} className="space-y-4 rounded-xl border border-gray-100 bg-white p-6 shadow">
          <label className="block font-medium" htmlFor="screen-crop">Crop</label>
          <select id="screen-crop" value={cropName} onChange={event=>{setCropName(event.target.value); setSymptoms([]); setScreenResult(null);}} className="w-full rounded border p-2">
            {Object.keys(symptomOptions).map(crop=><option key={crop}>{crop}</option>)}
          </select>
          <fieldset className="space-y-2">
            <legend className="mb-2 font-medium">Visible signs</legend>
            {symptomOptions[cropName].map(([value, label])=><label key={value} className="flex items-start gap-2">
              <input type="checkbox" checked={symptoms.includes(value)} onChange={event=>setSymptoms(current=>event.target.checked ? [...current, value] : current.filter(item=>item!==value))} />
              <span>{label}</span>
            </label>)}
          </fieldset>
          <button className="w-full rounded-xl bg-green-700 py-3 font-semibold text-white disabled:opacity-60" disabled={screenLoading || symptoms.length === 0}>{screenLoading ? "Checking symptoms..." : "Check symptoms"}</button>
        </form>
        {screenErr && <p role="alert" className="mt-4 rounded-xl bg-red-50 p-4 text-red-800">{screenErr}</p>}
        {screenResult && <div className="mt-4 space-y-3 rounded-xl border border-gray-100 bg-white p-5 shadow">
          <h3 className="font-bold">Possible matches for {screenResult.crop_name}</h3>
          {screenResult.candidates.length === 0 ? <p>No matching signs were found in this screen.</p> : screenResult.candidates.map(candidate=><div key={candidate.name}>
            <p className="font-semibold">{candidate.name}</p>
            <ul className="list-inside list-disc text-sm text-gray-600">{candidate.matching_signs.map(sign=><li key={sign}>{sign}</li>)}</ul>
          </div>)}
          <p className="rounded bg-amber-50 p-3 text-sm text-amber-900">{screenResult.notice}</p>
        </div>}
      </section>
    </div>
  );
}

function CropFinder() {
  const [form, setForm] = useState({ soil_type: "loamy", average_temperature_c: 25, seasonal_rainfall_mm: 800, season: "Kharif" });
  const [results, setResults] = useState(null);
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(false);
  const update = (event) => setForm({ ...form, [event.target.name]: event.target.value });
  const submit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setErr("");
    setResults(null);
    try {
      const response = await api().post("/api/crops/recommend", {
        ...form,
        average_temperature_c: Number(form.average_temperature_c),
        seasonal_rainfall_mm: Number(form.seasonal_rainfall_mm),
      });
      setResults(response.data);
    } catch (error) {
      setErr(error.response?.data?.detail || "Crop recommendations could not be loaded.");
    } finally {
      setLoading(false);
    }
  };
  return (
    <div>
      <h1 className="text-2xl font-bold mb-2 text-green-900">Find a suitable crop</h1>
      <p className="mb-6 max-w-2xl text-gray-600">Compare common crop requirements with your soil and growing-season conditions.</p>
      <form onSubmit={submit} className="grid gap-4 rounded-xl border border-gray-100 bg-white p-6 shadow md:grid-cols-2 max-w-3xl">
        <label className="space-y-1">Soil type
          <select name="soil_type" value={form.soil_type} onChange={update} className="w-full rounded border p-2">
            <option value="loamy">Loamy</option><option value="clay">Clay</option><option value="sandy">Sandy</option><option value="black">Black</option>
          </select>
        </label>
        <label className="space-y-1">Growing season
          <select name="season" value={form.season} onChange={update} className="w-full rounded border p-2">
            <option>Kharif</option><option>Rabi</option><option>Summer</option>
          </select>
        </label>
        <label className="space-y-1">Average temperature (°C)
          <input required type="number" min="-5" max="50" name="average_temperature_c" value={form.average_temperature_c} onChange={update} className="w-full rounded border p-2" />
        </label>
        <label className="space-y-1">Expected seasonal rainfall (mm)
          <input required type="number" min="0" max="5000" name="seasonal_rainfall_mm" value={form.seasonal_rainfall_mm} onChange={update} className="w-full rounded border p-2" />
        </label>
        <button className="rounded-xl bg-green-700 py-3 font-semibold text-white md:col-span-2" disabled={loading}>{loading ? "Finding matches..." : "Find suitable crops"}</button>
      </form>
      {err && <p role="alert" className="mt-4 max-w-3xl rounded-xl bg-red-50 p-4 text-red-800">{err}</p>}
      {results && <section className="mt-6 max-w-3xl space-y-3">
        <h2 className="text-xl font-semibold text-green-900">Best matches</h2>
        {results.recommendations.map((crop, index)=><article key={crop.name} className="rounded-xl border border-gray-100 bg-white p-5 shadow">
          <div className="flex items-center justify-between gap-4"><h3 className="text-lg font-bold">{index + 1}. {crop.name}</h3><span className="rounded-full bg-green-50 px-3 py-1 font-semibold text-green-800">{crop.match_score}% match</span></div>
          <p className="mt-2 text-sm text-gray-600">Typical temperature: {crop.typical_temperature_c.join("–")}°C · Seasonal rainfall: {crop.typical_seasonal_rainfall_mm.join("–")} mm · Season: {crop.seasons.join(", ")}</p>
          {crop.reasons.length > 0 && <ul className="mt-2 list-inside list-disc text-sm">{crop.reasons.map(reason=><li key={reason}>{reason}</li>)}</ul>}
        </article>)}
        <p className="rounded-xl bg-amber-50 p-4 text-sm text-amber-900">{results.notice}</p>
      </section>}
    </div>
  );
}

function History() {
  const [items, setItems] = useState([]);
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(true);
  const [deletingId, setDeletingId] = useState(null);
  useEffect(() => {
    api().get("/api/detection/history")
      .then(r=>setItems(r.data))
      .catch(()=>setErr("Detection history could not be loaded. Please try again."))
      .finally(()=>setLoading(false));
  }, []);
  const del = async (id) => {
    setDeletingId(id);
    setErr("");
    try { await api().delete(`/api/detection/${id}`); setItems(current=>current.filter(x=>x.id!==id)); }
    catch { setErr("This detection could not be deleted. Please try again."); }
    finally { setDeletingId(null); }
  };
  return (
    <div>
      <p className="mb-1 text-sm font-semibold uppercase tracking-wider text-green-700">Your records</p>
      <h1 className="mb-2 text-2xl font-bold text-green-900">Scan history</h1>
      <p className="mb-6 text-gray-600">Review or remove saved leaf-screening results. Experimental scores are not confirmed diagnoses.</p>
      {err && <p role="alert" aria-live="polite" className="status-message status-error mb-4">{err}</p>}
      {loading && <p role="status" className="text-gray-600">Loading scan history...</p>}
      {!loading && items.length === 0 && !err && <div className="rounded-2xl border border-dashed border-green-200 bg-white p-8 text-center">
        <Clock3 size={26} className="mx-auto text-green-800" aria-hidden="true" />
        <h2 className="mt-3 font-semibold text-green-950">No saved scans yet</h2>
        <p className="mt-1 text-sm text-gray-600">Your completed photo checks will appear here.</p>
        <Link to="/detect" className="mt-4 inline-flex items-center gap-2 font-semibold text-green-800">Start a check <ArrowRight size={16} aria-hidden="true" /></Link>
      </div>}
      <div className="space-y-3">
        {items.map(i=>(<article key={i.id} className="flex flex-wrap items-center gap-4 rounded-xl border border-gray-100 bg-white p-4 shadow-sm">
          {i.image_url && <img src={new URL(i.image_url, API).toString()} alt="" className="h-16 w-16 rounded-lg object-cover" loading="lazy" />}
          <div className="min-w-[180px] flex-1">
            <p className="font-semibold text-green-950">{i.crop} <span className="font-normal text-gray-500">·</span> {i.disease}</p>
            <p className="mt-1 text-sm text-gray-600">{i.status} · heuristic score {(i.confidence * 100).toFixed(1)}% · {new Date(i.created_at).toLocaleString()}</p>
          </div>
          <button type="button" aria-label={`Delete ${i.crop} ${i.disease} scan`} disabled={deletingId === i.id} onClick={()=>del(i.id)} className="rounded-lg px-3 py-2 text-sm font-semibold text-red-700 hover:bg-red-50 disabled:opacity-60">
            {deletingId === i.id ? "Deleting..." : "Delete"}
          </button>
        </article>))}
      </div>
    </div>
  );
}

function SimpleList({ endpoint, title, itemKey = "id" }) {
  const [items, setItems] = useState([]);
  const [request, setRequest] = useState({ endpoint: "", loading: true, error: "" });
  const loading = request.endpoint !== endpoint || request.loading;
  const err = request.endpoint === endpoint ? request.error : "";
  useEffect(() => {
    let active = true;
    api().get(endpoint)
      .then(response => {
        if (!active) return;
        setItems(response.data);
        setRequest({ endpoint, loading: false, error: "" });
      })
      .catch(() => {
        if (active) setRequest({ endpoint, loading: false, error: `${title} could not be loaded. Please try again.` });
      });
    return () => { active = false; };
  }, [endpoint, title]);
  const fields = [
    ["description", "Overview"],
    ["scientific_name", "Scientific name"],
    ["affected_crops", "Affected crops"],
    ["growing_conditions", "Growing conditions"],
    ["soil_requirements", "Soil requirements"],
    ["irrigation", "Water"],
    ["common_diseases", "Common diseases"],
    ["pests", "Common pests"],
    ["symptoms", "Symptoms"],
    ["causes", "Causes"],
    ["spread", "How it spreads"],
    ["prevention", "Prevention"],
    ["harvesting", "Harvesting"],
    ["treatment", "Treatment"],
  ];
  return (
    <div>
      <h1 className="text-2xl font-bold mb-6 text-green-900">{title}</h1>
      <p className="mb-4 text-sm text-gray-600">General reference information. Local varieties, climate, and approved treatments may differ; verify decisions with a local agricultural specialist.</p>
      {err && <p role="alert" aria-live="polite" className="status-message status-error">{err}</p>}
      {loading && <p role="status" className="text-gray-600">Loading guide...</p>}
      {!loading && items.length === 0 && !err && <p className="text-gray-600">No information available yet.</p>}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {!loading && !err && items.map(i=>(
          <article key={i[itemKey]} className="space-y-2 bg-white p-4 rounded-xl shadow border border-gray-100">
            <h2 className="font-semibold text-green-900">{i.name || i.content || "Information"}</h2>
            {fields.filter(([field])=>i[field]).map(([field,label])=><p key={field} className="text-sm text-gray-700"><b>{label}:</b> {i[field]}</p>)}
          </article>
        ))}
      </div>
    </div>
  );
}

function Farms() {
  const [items, setItems] = useState([]);
  const [name, setName] = useState("");
  const [crop, setCrop] = useState("");
  const [location, setLocation] = useState("");
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [deletingId, setDeletingId] = useState(null);
  useEffect(() => {
    let active = true;
    api().get("/api/farms")
      .then(response => { if (active) setItems(response.data); })
      .catch(()=>{ if (active) setErr("Your farms could not be loaded. Please try again."); })
      .finally(()=>{ if (active) setLoading(false); });
    return () => { active = false; };
  }, []);
  const add = async (e) => {
    e.preventDefault();
    setErr("");
    setSaving(true);
    try {
      const farm = { name: name.trim(), crop: crop.trim(), location: location.trim() || null };
      const response = await api().post("/api/farms", farm);
      setItems(current=>[{ id: response.data.id, ...farm, growth_stage: null }, ...current]);
      setName("");
      setCrop("");
      setLocation("");
    } catch (error) {
      setErr(getErrorMessage(error, "The farm could not be saved. Please try again."));
    } finally {
      setSaving(false);
    }
  };
  const remove = async (id) => {
    setErr("");
    setDeletingId(id);
    try {
      await api().delete(`/api/farms/${id}`);
      setItems(current => current.filter(item=>item.id!==id));
    } catch (error) {
      setErr(getErrorMessage(error, "This farm could not be removed. Please try again."));
    } finally {
      setDeletingId(null);
    }
  };
  return (
    <div>
      <p className="mb-1 text-sm font-semibold uppercase tracking-wider text-green-700">Your operation</p>
      <h1 className="text-2xl font-bold text-green-900">My farms</h1>
      <p className="mb-6 mt-2 max-w-2xl text-gray-600">Keep your fields and current crops organized in one place.</p>
      <form onSubmit={add} className="mb-6 grid max-w-3xl gap-4 rounded-xl border border-gray-100 bg-white p-5 shadow-sm sm:grid-cols-2">
        <label className="space-y-1.5 text-sm font-medium" htmlFor="farm-name">Farm name
          <input id="farm-name" required maxLength={120} className="field-control" placeholder="e.g. North field" value={name} onChange={e=>setName(e.target.value)} />
        </label>
        <label className="space-y-1.5 text-sm font-medium" htmlFor="farm-crop">Main crop
          <input id="farm-crop" maxLength={120} className="field-control" placeholder="e.g. Tomato" value={crop} onChange={e=>setCrop(e.target.value)} />
        </label>
        <label className="space-y-1.5 text-sm font-medium sm:col-span-2" htmlFor="farm-location">Location <span className="font-normal text-gray-500">(optional)</span>
          <input id="farm-location" maxLength={200} className="field-control" placeholder="Village, district, or region" value={location} onChange={e=>setLocation(e.target.value)} />
        </label>
        <button disabled={saving} className="primary-action sm:col-span-2">{saving ? "Saving farm..." : "Add farm"}</button>
      </form>
      {err && <p role="alert" aria-live="polite" className="status-message status-error mb-4 max-w-3xl">{err}</p>}
      {loading && <p role="status" className="text-gray-600">Loading your farms...</p>}
      {!loading && items.length === 0 && !err && <div className="max-w-3xl rounded-xl border border-dashed border-green-200 bg-white p-7 text-center text-gray-600">No farms added yet. Add one above to get started.</div>}
      <div className="grid max-w-3xl gap-3 sm:grid-cols-2">
        {items.map(i=>(<article key={i.id} className="rounded-xl border border-gray-100 bg-white p-4 shadow-sm">
          <div className="flex items-start justify-between gap-3">
            <div className="min-w-0"><h2 className="break-words font-semibold text-green-950">{i.name}</h2><p className="mt-1 text-sm text-gray-600">{i.crop || "Crop not specified"} · {i.growth_stage || "Growth stage not set"}</p>{i.location && <p className="mt-1 text-sm text-gray-500">{i.location}</p>}</div>
            <button type="button" aria-label={`Remove farm ${i.name}`} disabled={deletingId === i.id} onClick={()=>remove(i.id)} className="rounded-lg px-2 py-1 text-sm font-semibold text-red-700 hover:bg-red-50 disabled:opacity-60">{deletingId === i.id ? "Removing..." : "Remove"}</button>
          </div>
        </article>))}
      </div>
    </div>
  );
}

function Weather() {
  const [w, setW] = useState(null);
  const [forecast, setForecast] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [location, setLocation] = useState("Delhi");
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(true);
  const loadWeather = async (place) => {
    setErr("");
    setW(null);
    setLoading(true);
    try {
      const response = await api().get("/api/weather/overview", { params: { location: place } });
      setW(response.data);
      setForecast(response.data.days);
      setAlerts(response.data.alerts);
      setLocation(place);
    } catch (error) {
      setErr(error.response?.data?.detail || "Live weather data could not be loaded. Check the location and try again.");
    } finally {
      setLoading(false);
    }
  };
  useEffect(() => {
    const controller = new AbortController();
    let active = true;
    api().get("/api/weather/overview", { params: { location: "Delhi" }, signal: controller.signal })
      .then(response => {
        if (!active) return;
        setW(response.data);
        setForecast(response.data.days);
        setAlerts(response.data.alerts);
      })
      .catch(error => {
        if (active && error.code !== "ERR_CANCELED") {
          setErr(error.response?.data?.detail || "Live weather data could not be loaded. Check the location and try again.");
        }
      })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; controller.abort(); };
  }, []);
  const search = (event) => { event.preventDefault(); loadWeather(location); };
  return (
    <div>
      <h1 className="text-2xl font-bold mb-2 text-green-900">Live weather</h1>
      <form onSubmit={search} className="mb-6 flex max-w-lg gap-2">
        <label className="sr-only" htmlFor="weather-location">City or town</label>
        <input id="weather-location" required minLength="2" maxLength="100" className="flex-1 rounded border p-2" value={location} onChange={event=>setLocation(event.target.value)} placeholder="City or town" />
        <button className="rounded-xl bg-green-700 px-4 font-semibold text-white disabled:opacity-60" disabled={loading}>{loading ? "Loading..." : "Search"}</button>
      </form>
      {err && <p role="alert" className="mb-4 text-red-700">{err}</p>}
      {!w && loading && <div className="text-center py-10">Loading live weather...</div>}
      {w && <>
        <div className="bg-white p-8 rounded-xl shadow border border-gray-100 text-center">
          <h2 className="text-4xl font-bold text-green-800">{w.temp}°C</h2>
          <p>{w.location} - {w.condition}</p>
          <p className="mt-2">Humidity: {w.humidity}% | Wind: {w.wind} km/h | Rain: {w.rainfall} mm</p>
          <p className="mt-2 text-sm text-gray-500">Updated {new Date(w.observed_at).toLocaleString()} · Data from <a className="underline" href="https://open-meteo.com/" target="_blank" rel="noreferrer">Open-Meteo</a></p>
        </div>
        {alerts.length > 0 && <section className="mt-6 rounded-xl border border-amber-200 bg-amber-50 p-4">
          <h2 className="font-semibold text-amber-900">Weather alerts</h2>
          {alerts.map(alert=><p key={`${alert.date}-${alert.message}`} className="mt-1 text-sm text-amber-900">{alert.message}</p>)}
        </section>}
        <section className="mt-6">
          <h2 className="mb-3 text-xl font-semibold text-green-900">7-day forecast</h2>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {forecast.map(day=><article key={day.date} className="rounded-xl border border-gray-100 bg-white p-4 shadow">
              <h3 className="font-semibold">{new Date(`${day.date}T12:00:00`).toLocaleDateString(undefined,{weekday:"short",month:"short",day:"numeric"})}</h3>
              <p>{day.condition}</p>
              <p>{day.high_c}° / {day.low_c}°C</p>
              <p className="text-sm text-gray-600">Rain chance: {day.rain_probability}%</p>
            </article>)}
          </div>
        </section>
      </>}
    </div>
  );
}

function Assistant() {
  const [msg, setMsg] = useState("");
  const [reply, setReply] = useState("");
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(false);
  const send = async (e) => {
    e.preventDefault();
    setErr("");
    setLoading(true);
    try {
      const r = await api().post("/api/assistant/chat", { message: msg });
      setReply(r.data.reply);
    } catch (error) {
      setErr(error.response?.data?.detail || "The farming guide could not respond. Please try again.");
    } finally {
      setLoading(false);
    }
  };
  return (
    <div>
      <h1 className="text-2xl font-bold mb-2 text-green-900">Farming assistant</h1>
      <p className="mb-6 max-w-2xl text-sm text-gray-600">Local farming guidance for crop choice, soil, irrigation, and common symptoms. It does not diagnose disease; confirm important decisions with a local specialist.</p>
      <form onSubmit={send} className="flex gap-2 max-w-2xl">
        <input required minLength="2" maxLength="2000" className="flex-1 border rounded p-2" placeholder="Ask about crops, soil, irrigation, or symptoms..." value={msg} onChange={e=>setMsg(e.target.value)} />
        <button disabled={loading} className="bg-green-700 text-white px-4 rounded-xl font-semibold disabled:opacity-60">{loading ? "Thinking..." : "Ask"}</button>
      </form>
      {err && <p role="alert" className="mt-4 text-red-700">{err}</p>}
      {reply && <div className="mt-4 max-w-2xl bg-white p-4 rounded-xl shadow border border-gray-100">{reply}<p className="mt-3 text-xs text-gray-500">General guidance; not a substitute for local agricultural advice.</p></div>}
    </div>
  );
}

function Community() {
  const [items, setItems] = useState([]);
  const [content, setContent] = useState("");
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(true);
  const [posting, setPosting] = useState(false);
  useEffect(() => {
    let active = true;
    api().get("/api/community/posts")
      .then(response => { if (active) setItems(response.data); })
      .catch(()=>{ if (active) setErr("Community posts could not be loaded. Please try again."); })
      .finally(()=>{ if (active) setLoading(false); });
    return () => { active = false; };
  }, []);
  const add = async (e) => {
    e.preventDefault();
    setErr("");
    setPosting(true);
    try {
      const postContent = content.trim();
      const response = await api().post("/api/community/posts", { content: postContent });
      setItems(current=>[{ id: response.data.id, content: postContent, likes: 0, created_at: new Date().toISOString() }, ...current]);
      setContent("");
    } catch (error) {
      setErr(getErrorMessage(error, "Your post could not be published. Please try again."));
    } finally {
      setPosting(false);
    }
  };
  return (
    <div>
      <p className="mb-1 text-sm font-semibold uppercase tracking-wider text-green-700">Learn together</p>
      <h1 className="mb-2 text-2xl font-bold text-green-900">Farming community</h1>
      <p className="mb-6 max-w-2xl text-gray-600">Share a useful observation or ask other growers what worked for them.</p>
      <form onSubmit={add} className="mb-6 flex max-w-2xl flex-col gap-3 rounded-xl border border-gray-100 bg-white p-4 shadow-sm sm:flex-row">
        <label className="sr-only" htmlFor="community-post">Share with the community</label>
        <input id="community-post" required minLength={2} maxLength={2000} className="field-control flex-1" placeholder="Share something useful..." value={content} onChange={e=>setContent(e.target.value)} />
        <button disabled={posting} className="primary-action px-5">{posting ? "Publishing..." : "Share post"}</button>
      </form>
      {err && <p role="alert" aria-live="polite" className="status-message status-error mb-4 max-w-2xl">{err}</p>}
      {loading && <p role="status" className="text-gray-600">Loading community posts...</p>}
      {!loading && items.length === 0 && !err && <p className="max-w-2xl rounded-xl border border-dashed border-green-200 bg-white p-6 text-center text-gray-600">No posts yet. Start the conversation with a growing tip or question.</p>}
      <div className="max-w-2xl space-y-3">{items.map(i=>(<article key={i.id} className="rounded-xl border border-gray-100 bg-white p-4 shadow-sm">
        <p className="whitespace-pre-wrap break-words leading-relaxed text-gray-800">{i.content}</p>
        <p className="mt-3 text-xs text-gray-500">{new Date(i.created_at).toLocaleString()} · {i.likes} likes</p>
      </article>))}</div>
    </div>
  );
}

function Admin() {
  const [data, setData] = useState(null);
  const [err, setErr] = useState("");
  useEffect(() => { api().get("/api/admin/overview").then(r=>setData(r.data)).catch(error=>setErr(error.response?.status === 403 ? "Admin access is required to view this page." : "Admin overview could not be loaded.")); }, []);
  if (err) return <p role="alert" className="text-red-700">{err}</p>;
  if (!data) return <div className="text-center py-10">Loading admin...</div>;
  return (
    <div>
      <h1 className="text-2xl font-bold mb-6 text-green-900">Admin Overview</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card title="Users" value={data.users} />
        <Card title="Detections" value={data.detections} />
        <Card title="Crops" value={data.crops} />
        <Card title="Diseases" value={data.diseases} />
      </div>
    </div>
  );
}

function Landing() {
  return (
    <div className="landing-page">
      <nav className="landing-nav" aria-label="Main navigation">
        <Link to="/" className="landing-brand"><Sprout size={24} aria-hidden="true" /> Smart Crop</Link>
        <div className="landing-links">
          <Link to="/login" className="landing-link">Sign in</Link>
          <Link to="/register" className="primary-action inline-flex items-center px-4 text-sm no-underline">Create account</Link>
        </div>
      </nav>
      <section className="landing-hero">
        <div className="landing-copy">
          <div className="landing-eyebrow"><Leaf size={15} aria-hidden="true" /> PRACTICAL TOOLS FOR EVERY GROWING SEASON</div>
          <h1 className="landing-title">Make thoughtful decisions for every field.</h1>
          <p className="landing-description">Plan crops, keep farm notes, check local weather, and learn about common leaf symptoms—all in one calm, simple workspace.</p>
          <Link to="/register" className="landing-cta">Start your farm workspace <ArrowRight size={18} aria-hidden="true" /></Link>
          <p className="landing-note">Free to get started · Your farm notes stay in your account</p>
        </div>
        <div className="landing-visual" aria-label="A preview of Smart Crop tools">
          <div className="landing-visual-orbit" aria-hidden="true" />
          <div className="landing-feature-card">
            <div className="landing-feature-icon"><Sprout size={27} aria-hidden="true" /></div>
            <h2>One place to grow with clarity</h2>
            <p>Helpful references and planning tools for everyday decisions on your farm.</p>
            <div className="landing-feature-list">
              <div className="landing-feature-item"><Check size={16} aria-hidden="true" /> Compare suitable crops</div>
              <div className="landing-feature-item"><Check size={16} aria-hidden="true" /> Track fields and crop checks</div>
              <div className="landing-feature-item"><Check size={16} aria-hidden="true" /> Review live local weather</div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}

export default function App() {
  const handleLogin = (user) => localStorage.setItem("user", JSON.stringify(user));
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login onLogin={handleLogin} />} />
        <Route path="/register" element={<Register />} />
        <Route element={<Protected><Layout /></Protected>}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/detect" element={<Detect />} />
          <Route path="/recommend" element={<CropFinder />} />
          <Route path="/history" element={<History />} />
          <Route path="/crops" element={<SimpleList endpoint="/api/crops" title="Crop guide" />} />
          <Route path="/diseases" element={<SimpleList endpoint="/api/diseases" title="Disease guide" />} />
          <Route path="/farms" element={<Farms />} />
          <Route path="/weather" element={<Weather />} />
          <Route path="/assistant" element={<Assistant />} />
          <Route path="/community" element={<Community />} />
          <Route path="/admin" element={<Admin />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
