import { useState } from "react";

function ViewModeToggle({ onChange }) {
    const [mode, setMode] = useState("surveillance");

    return (
        <div className="view-mode-card">

            <span className="view-mode-label">View Mode</span>

            <div className="view-mode-toggle">
                <button
                    className={`view-mode-btn ${mode === "surveillance" ? "active" : ""}`}
                    aria-pressed={mode === "surveillance"}
                    onClick={() => { setMode("surveillance"); onChange?.("surveillance"); }}
                >
                    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 4 6v6c0 5 4 8 8 10 4-2 8-5 8-10V6Z"/><path d="m9 12 2 2 4-5"/></svg>
                    SURVEILLANCE
                </button>

                <button
                    className={`view-mode-btn ${mode === "monitoring" ? "active" : ""}`}
                    aria-pressed={mode === "monitoring"}
                    onClick={() => { setMode("monitoring"); onChange?.("monitoring"); }}
                >
                    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 20h18 M6 16V9 M12 16V4 M18 16v-5"/></svg>
                    MONITORING
                </button>
            </div>

        </div>
    );
}

export default ViewModeToggle;
