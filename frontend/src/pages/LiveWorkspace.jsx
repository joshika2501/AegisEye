import { useCallback, useEffect, useState } from "react";
import Sidebar from "../Components/Sidebar/Sidebar";
import { fetchWithAuth } from "../api";

const EMPTY_DATA = { cameras: [], incidents: [], alerts: [] };
const listFrom = (value) => Array.isArray(value) ? value : (value?.items || []);
const pretty = (value) => value ? String(value).replaceAll("_", " ").toLowerCase().replace(/\b\w/g, (letter) => letter.toUpperCase()) : "—";
const date = (value) => value ? new Date(value).toLocaleString() : "—";

function LiveWorkspace({ page, token, user, theme, setTheme, onExit, onNavigate }) {
    const [data, setData] = useState(EMPTY_DATA);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    const refresh = useCallback(async () => {
        setLoading(true);
        setError("");
        try {
            const [cameras, incidents, alerts] = await Promise.all([
                fetchWithAuth("/api/cameras", token),
                fetchWithAuth("/api/incidents?page=0&size=100", token),
                fetchWithAuth("/api/alerts?page=0&size=100", token),
            ]);
            setData({ cameras: listFrom(cameras), incidents: listFrom(incidents), alerts: listFrom(alerts) });
        } catch (requestError) {
            setError(requestError.message || "Could not load data from the backend.");
        } finally {
            setLoading(false);
        }
    }, [token]);

    useEffect(() => { Promise.resolve().then(refresh); }, [refresh]);

    const activeIncidents = data.incidents.filter((item) => !["RESOLVED", "CLOSED"].includes(String(item.status).toUpperCase()));
    const title = ({ dashboard: "Live Dashboard", alerts: "Alerts", videos: "Cameras", devices: "Cameras", map: "Camera Locations" })[page] || "Live Dashboard";

    return <div className="dashboard">
        <Sidebar page={page} onNavigate={onNavigate} demo={false} theme={theme} />
        <main className="main-content">
            <header className="live-header">
                <div><strong>{user?.displayName || user?.username || "Operator"}</strong><span>Backend connected workspace</span></div>
                <div className="live-header-actions">
                    <button className="quiet-button" type="button" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>{theme === "dark" ? "Light mode" : "Dark mode"}</button>
                    <button className="quiet-button" type="button" onClick={refresh} disabled={loading}>Refresh</button>
                    <button className="quiet-button" type="button" onClick={onExit}>Log out</button>
                </div>
            </header>
            <section className="operations-content live-content">
                <div className="page-heading"><div><p className="eyebrow">CONNECTED TO BACKEND API</p><h1>{title}</h1><p className="muted">Live records returned by AegisEye services.</p></div></div>
                {error && <div className="live-error" role="alert"><strong>Backend request failed</strong><span>{error}</span><small>Check that the backend is running and that its database and operator account are configured.</small></div>}
                {loading && <p className="muted" role="status">Loading backend data…</p>}
                {!loading && !error && page === "dashboard" && <>
                    <div className="live-metrics">
                        <article className="content-panel"><span>Active incidents</span><strong>{activeIncidents.length}</strong></article>
                        <article className="content-panel"><span>Alerts</span><strong>{data.alerts.length}</strong></article>
                        <article className="content-panel"><span>Cameras</span><strong>{data.cameras.length}</strong></article>
                        <article className="content-panel"><span>Active cameras</span><strong>{data.cameras.filter((camera) => camera.active).length}</strong></article>
                    </div>
                    <Records title="Recent incidents" items={data.incidents.slice(0, 8)} columns={[["Incident", (item) => item.title || item.incidentCode], ["Severity", (item) => pretty(item.severity)], ["Status", (item) => pretty(item.status)], ["Location", (item) => item.locationLabel || item.cameraName || "—"], ["Created", (item) => date(item.createdAt)]]} />
                </>}
                {!loading && !error && page === "alerts" && <Records title="Backend alerts" items={data.alerts} columns={[["Alert", (item) => item.title || item.message || item.incidentCode], ["Severity", (item) => pretty(item.severity)], ["Status", (item) => pretty(item.status)], ["Location", (item) => item.locationLabel || "—"], ["Created", (item) => date(item.createdAt)]]} />}
                {!loading && !error && ["videos", "devices", "map"].includes(page) && <>
                    <p className="muted live-note">Camera inventory is loaded from the backend. Video streams and map coordinates are not exposed by the current frontend API integration.</p>
                    <Records title="Backend cameras" items={data.cameras} columns={[["Camera", (item) => item.name || item.id], ["Platform", (item) => pretty(item.platform)], ["Location", (item) => item.locationLabel || "—"], ["Active", (item) => item.active ? "Yes" : "No"], ["Coordinates", (item) => item.latitude != null && item.longitude != null ? `${item.latitude}, ${item.longitude}` : "—"]]} />
                </>}
                {!loading && !error && !["dashboard", "alerts", "videos", "devices", "map"].includes(page) && <div className="empty-state"><strong>{title} is not connected to a backend endpoint yet.</strong><p>Dashboard, incidents, alerts, and camera inventory are available from the connected API.</p></div>}
            </section>
        </main>
    </div>;
}

function Records({ title, items, columns }) {
    return <section className="content-panel"><div className="panel-heading"><h2>{title}</h2><span className="muted">{items.length} records</span></div>
        {items.length === 0 ? <p className="muted">No records returned by the backend.</p> : <div className="device-table-wrap"><table className="device-table"><thead><tr>{columns.map(([label]) => <th key={label}>{label}</th>)}</tr></thead><tbody>{items.map((item, index) => <tr key={item.id || item.incidentCode || index}>{columns.map(([label, value]) => <td key={label}>{value(item)}</td>)}</tr>)}</tbody></table></div>}
    </section>;
}

export default LiveWorkspace;
