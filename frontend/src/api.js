const API_BASE = "http://127.0.0.1:8001";

export async function getEvents() {
    const res = await fetch(`${API_BASE}/events`);
    return await res.json();
}

export async function getStats() {
    const res = await fetch(`${API_BASE}/stats`);
    return await res.json();
}

export async function askRag(question) {
    const res = await fetch(`${API_BASE}/rag/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question })
    });

    return await res.json();
}

export async function askCrew(question) {
    const res = await fetch(`${API_BASE}/crew/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question })
    });

    return await res.json();
}

export async function clearEvents() {
    const res = await fetch(`${API_BASE}/events/clear`, {
        method: "DELETE"
    });

    return await res.json();
}

export async function matchImages(actualImage, ordinaryImage) {
    const formData = new FormData();
    formData.append("actual_image", actualImage);
    formData.append("ordinary_image", ordinaryImage);

    const res = await fetch(`${API_BASE}/image/match`, {
        method: "POST",
        body: formData
    });

    return await res.json();
}