import StatCard from "./StatCard";
import ViewModeToggle from "./ViewModeToggle";
function StatGlyph({ kind }) {
    return <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        {kind === "drone" ? <><path d="m8 8 3 3h2l3-3M8 16l3-3h2l3 3M9 11h6v2H9Z"/><ellipse cx="5" cy="5" rx="3.5" ry="1.5"/><ellipse cx="19" cy="5" rx="3.5" ry="1.5"/><ellipse cx="5" cy="19" rx="3.5" ry="1.5"/><ellipse cx="19" cy="19" rx="3.5" ry="1.5"/></> :
        kind === "camera" ? <><path d="m3 7 13-3 4 6-13 4Z M17 11l4 3-2 4h-5 M14 18v3"/><path d="m5 9 2 3"/></> :
        kind === "alert" ? <><path d="M12 5v9 M12 18h.01"/></> : <><rect x="4" y="4" width="16" height="16" rx="2"/><path d="M9 9h6v6H9Z"/></>}
    </svg>;
}

function StatsBar({ demo = true, onNavigate, onModeChange }) {
    const unavailable = demo ? "Sample dataset · not live" : "No connected data source";
    return <div className="stats-bar">
        <div className="stats-cards">
            <StatCard icon={<StatGlyph kind="drone" />} value="1" label="Sample drone" subtext={unavailable} color="blue" onClick={() => onNavigate("devices")} />
            <StatCard icon={<StatGlyph kind="camera" />} value="1" label="Sample camera" subtext={unavailable} color="green" onClick={() => onNavigate("videos")} />
            <StatCard icon={<StatGlyph kind="alert" />} value="—" label="Active alerts" subtext="No alert service connected" color="amber" onClick={() => onNavigate("alerts")} />
            <StatCard icon={<StatGlyph kind="blocks" />} value="0" label="Monitoring blocks" subtext="Create a block to begin" color="purple" onClick={() => onNavigate("blocks")} />
        </div>
            <ViewModeToggle onChange={onModeChange} />
    </div>;
}

export default StatsBar;
