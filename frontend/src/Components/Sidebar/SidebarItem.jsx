const iconPaths = {
    Dashboard: <><path d="M3 10 12 3l9 7v10h-6v-6H9v6H3Z" /></>,
    Map: <><path d="m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3Z M9 3v15 M15 6v15" /></>,
    CCTV: <><path d="m3 7 13-3 4 6-13 4Z M17 11l4 3-2 4h-5 M14 18v3" /><path d="m5 9 2 3" /></>,
    "Drones & Devices": <><path d="m8 8 3 3h2l3-3 M8 16l3-3h2l3 3 M9 11h6v2H9Z" /><ellipse cx="5" cy="5" rx="3.5" ry="1.5"/><ellipse cx="19" cy="5" rx="3.5" ry="1.5"/><ellipse cx="5" cy="19" rx="3.5" ry="1.5"/><ellipse cx="19" cy="19" rx="3.5" ry="1.5"/><path d="m6 6 3 3m9-3-3 3M6 18l3-3m9 3-3-3"/></>,
    Blocks: <><rect x="3" y="3" width="8" height="8" rx="1"/><rect x="13" y="3" width="8" height="8" rx="1"/><rect x="3" y="13" width="8" height="8" rx="1"/><rect x="13" y="13" width="8" height="8" rx="1"/></>,
    Zones: <><path d="M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/></>,
    Analytics: <><path d="M3 21h18 M6 17V9 M12 17V4 M18 17v-6"/></>,
    Alerts: <><path d="m12 3 10 18H2Z M12 9v5 M12 17h.01"/></>,
    Reports: <><path d="M6 3h9l4 4v14H6Z M14 3v5h5 M9 12h7 M9 16h7"/></>,
    Settings: <><path d="m9 3-.5 2.5-2 1-2.3-1-2 3.5 2 1.6v2.8l-2 1.6 2 3.5 2.3-1 2 1L9 21h4l.5-2.5 2-1 2.3 1 2-3.5-2-1.6v-2.8l2-1.6-2-3.5-2.3 1-2-1L13 3Z"/><circle cx="11" cy="12" r="3"/></>,
    Users: <><circle cx="9" cy="8" r="4"/><path d="M2 21v-2a7 7 0 0 1 14 0v2 M16 4a4 4 0 0 1 0 8 M18 15a6 6 0 0 1 4 6"/></>,
};

function SidebarItem({ icon, label, active = false, onClick }) {
    return (
        <button type="button" className={`sidebar-item ${active ? "active" : ""}`} onClick={onClick} aria-current={active ? "page" : undefined} title={label}>
            <span className="sidebar-item-icon" aria-hidden="true">{iconPaths[label] ? <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">{iconPaths[label]}</svg> : icon}</span>

            <span className="sidebar-item-label">
        {label}
      </span>
        </button>
    );
}

export default SidebarItem;
