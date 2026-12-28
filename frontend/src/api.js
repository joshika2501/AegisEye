const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://localhost:8080").replace(/\/$/, "");

async function readResponse(response) {
    const body = await response.json().catch(() => null);
    if (!response.ok) {
        const message = body?.message || body?.detail || body?.error || `Request failed (${response.status})`;
        throw new Error(message);
    }
    return body;
}

export async function signIn(username, password) {
    const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
    });
    return readResponse(response);
}

export async function fetchWithAuth(path, token) {
    const response = await fetch(`${API_BASE_URL}${path}`, {
        headers: { Authorization: `Bearer ${token}` },
    });
    return readResponse(response);
}
