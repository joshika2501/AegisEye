import { useEffect, useState } from "react";
import "./App.css";
import Dashboard from "./pages/Dashboard/Dashboard";
import Login from "./pages/Login/Login";
import OperationsPage from "./pages/Operations/OperationsPage";
import LiveWorkspace from "./pages/LiveWorkspace";
import { signIn } from "./api";

export { DEMO_STORAGE_KEY } from "./demoData";

function App() {
  const initialPath = window.location.pathname;
  const hasDemoSession = sessionStorage.getItem("aegissight.demo") === "true";
  const [liveSession, setLiveSession] = useState(() => {
    try { return JSON.parse(sessionStorage.getItem("aegissight.live-session") || "null"); } catch { return null; }
  });
  const [theme, setTheme] = useState(() => localStorage.getItem("aegissight.theme") || "dark");
  const [demo, setDemo] = useState(hasDemoSession);
  const [page, setPage] = useState(() => initialPath.startsWith("/dashboard") && (hasDemoSession || sessionStorage.getItem("aegissight.live-session")) ? (initialPath.split("/")[2] || "dashboard") : "login");

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("aegissight.theme", theme);
  }, [theme]);

  useEffect(() => {
    const handlePop = () => setPage(window.location.pathname.startsWith("/dashboard") && (sessionStorage.getItem("aegissight.demo") === "true" || sessionStorage.getItem("aegissight.live-session")) ? (window.location.pathname.split("/")[2] || "dashboard") : "login");
    window.addEventListener("popstate", handlePop);
    return () => window.removeEventListener("popstate", handlePop);
  }, []);

  const enterDemo = () => {
    sessionStorage.setItem("aegissight.demo", "true");
    setDemo(true);
    setPage("dashboard");
    window.history.pushState({}, "", "/dashboard?mode=demo");
  };
  const exitDemo = () => {
    sessionStorage.removeItem("aegissight.demo");
    setDemo(false);
    setPage("login");
    window.history.pushState({}, "", "/");
  };
  const enterLive = async (username, password) => {
    const result = await signIn(username, password);
    if (!result?.accessToken) throw new Error("The backend response did not include an access token.");
    const session = { token: result.accessToken, user: result.user || { username } };
    sessionStorage.removeItem("aegissight.demo");
    sessionStorage.setItem("aegissight.live-session", JSON.stringify(session));
    setDemo(false);
    setLiveSession(session);
    setPage("dashboard");
    window.history.pushState({}, "", "/dashboard?mode=live");
  };
  const exitLive = () => {
    sessionStorage.removeItem("aegissight.live-session");
    setLiveSession(null);
    setPage("login");
    window.history.pushState({}, "", "/");
  };
  const navigate = (next) => {
    setPage(next);
    const mode = liveSession ? "live" : "demo";
    window.history.pushState({}, "", next === "dashboard" ? `/dashboard?mode=${mode}` : `/dashboard/${next}?mode=${mode}`);
  };

  if (page === "login" && !demo && !liveSession) return <Login onTryDemo={enterDemo} onLogin={enterLive} theme={theme} setTheme={setTheme} />;
  if (liveSession) return <LiveWorkspace page={page} token={liveSession.token} user={liveSession.user} theme={theme} setTheme={setTheme} onExit={exitLive} onNavigate={navigate} />;
  return page === "dashboard"
    ? <Dashboard theme={theme} setTheme={setTheme} demo={demo} onExitDemo={exitDemo} onNavigate={navigate} />
    : <OperationsPage page={page} theme={theme} setTheme={setTheme} demo={demo} onExitDemo={exitDemo} onNavigate={navigate} />;
}

export default App;
