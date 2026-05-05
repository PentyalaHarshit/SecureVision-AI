import React, { useEffect, useState } from "react";
import {
    getEvents,
    getStats,
    askRag,
    askCrew,
    clearEvents,
    matchImages
} from "./api";

export default function App() {
    const [events, setEvents] = useState([]);
    const [stats, setStats] = useState({
        total: 0,
        authorized: 0,
        unauthorized: 0,
        suspicious: 0
    });

    const [question, setQuestion] = useState("");
    const [ragAnswer, setRagAnswer] = useState("");
    const [crewAnswer, setCrewAnswer] = useState("");
    const [error, setError] = useState("");

    const [actualImage, setActualImage] = useState(null);
    const [ordinaryImage, setOrdinaryImage] = useState(null);
    const [matchResult, setMatchResult] = useState(null);

    async function loadData() {
        try {
            const eventsData = await getEvents();
            const statsData = await getStats();

            setEvents(Array.isArray(eventsData) ? eventsData : []);
            setStats(statsData || {});
            setError("");
        } catch (err) {
            setError("Backend not connected. Run FastAPI on port 8001.");
        }
    }

    async function handleRagAsk() {
        if (!question.trim()) {
            setRagAnswer("Please enter a question.");
            return;
        }

        const data = await askRag(question);
        setRagAnswer(data.answer || "No RAG answer returned.");
    }

    async function handleCrewAsk() {
        if (!question.trim()) {
            setCrewAnswer("Please enter a question.");
            return;
        }

        const data = await askCrew(question);
        setCrewAnswer(data.answer || "No CrewAI answer returned.");
    }

    async function handleClearNow() {
        await clearEvents();
        setEvents([]);
        setStats({
            total: 0,
            authorized: 0,
            unauthorized: 0,
            suspicious: 0
        });
        setRagAnswer("");
        setCrewAnswer("");
    }

    async function handleImageMatch() {
        if (!actualImage || !ordinaryImage) {
            alert("Please upload both images.");
            return;
        }

        const data = await matchImages(actualImage, ordinaryImage);
        setMatchResult(data);
    }

    useEffect(() => {
        loadData();
        const interval = setInterval(loadData, 1000);
        return () => clearInterval(interval);
    }, []);

    return (
        <div style={styles.page}>
            <h1 style={styles.title}>AI Smart Surveillance Platform</h1>

            {error && <div style={styles.error}>{error}</div>}

            <div style={styles.statsGrid}>
                <StatCard title="Total Events" value={stats.total || 0} />
                <StatCard title="Authorized" value={stats.authorized || 0} />
                <StatCard title="Unauthorized" value={stats.unauthorized || 0} />
                <StatCard title="Suspicious" value={stats.suspicious || 0} />
            </div>

            <div style={styles.card}>
                <h2>Ask Security Logs</h2>

                <div style={styles.row}>
                    <input
                        style={styles.input}
                        value={question}
                        onChange={(e) => setQuestion(e.target.value)}
                        placeholder="Example: Analyze today's security risk"
                    />

                    <button style={styles.button} onClick={handleRagAsk}>
                        RAG Ask
                    </button>

                    <button style={styles.greenButton} onClick={handleCrewAsk}>
                        CrewAI Analyze
                    </button>

                    <button style={styles.dangerButton} onClick={handleClearNow}>
                        Clear
                    </button>
                </div>

                {ragAnswer && (
                    <>
                        <h3>RAG Answer</h3>
                        <pre style={styles.answer}>{ragAnswer}</pre>
                    </>
                )}

                {crewAnswer && (
                    <>
                        <h3>CrewAI Security Report</h3>
                        <pre style={styles.answer}>{crewAnswer}</pre>
                    </>
                )}
            </div>

            <div style={styles.card}>
                <h2>TensorFlow Image Match</h2>

                <div style={styles.row}>
                    <div>
                        <p>Actual Image</p>
                        <input
                            type="file"
                            accept="image/*"
                            onChange={(e) => setActualImage(e.target.files[0])}
                        />
                    </div>

                    <div>
                        <p>Ordinary/Test Image</p>
                        <input
                            type="file"
                            accept="image/*"
                            onChange={(e) => setOrdinaryImage(e.target.files[0])}
                        />
                    </div>

                    <button style={styles.greenButton} onClick={handleImageMatch}>
                        Match Images
                    </button>
                </div>

                {matchResult && (
                    <div style={styles.matchBox}>
                        <h2>
                            Result:{" "}
                            <span
                                style={{
                                    color:
                                        matchResult.result === "Matched"
                                            ? "#22c55e"
                                            : "#ef4444"
                                }}
                            >
                                {matchResult.result}
                            </span>
                        </h2>

                        <p>Similarity Score: {matchResult.similarity}</p>
                        <p>Threshold: {matchResult.threshold}</p>

                        {matchResult.error && (
                            <p style={{ color: "#ef4444" }}>{matchResult.error}</p>
                        )}

                        {matchResult.actual_image && matchResult.ordinary_image && (
                            <div style={styles.imageRow}>
                                <div>
                                    <h3>Actual Image</h3>
                                    <img
                                        src={`data:image/jpeg;base64,${matchResult.actual_image}`}
                                        width="260"
                                        style={styles.previewImage}
                                    />
                                </div>

                                <div>
                                    <h3>Ordinary/Test Image</h3>
                                    <img
                                        src={`data:image/jpeg;base64,${matchResult.ordinary_image}`}
                                        width="260"
                                        style={styles.previewImage}
                                    />
                                </div>
                            </div>
                        )}
                    </div>
                )}
            </div>

            <div style={styles.card}>
                <h2>Recent Events</h2>

                <table style={styles.table}>
                    <thead>
                        <tr>
                            <th style={styles.th}>ID</th>
                            <th style={styles.th}>Person</th>
                            <th style={styles.th}>Event</th>
                            <th style={styles.th}>Object</th>
                            <th style={styles.th}>Confidence</th>
                            <th style={styles.th}>Time</th>
                            <th style={styles.th}>Description</th>
                        </tr>
                    </thead>

                    <tbody>
                        {events.length === 0 ? (
                            <tr>
                                <td style={styles.td} colSpan="7">
                                    No events found.
                                </td>
                            </tr>
                        ) : (
                            events.map((e) => (
                                <tr key={e.id}>
                                    <td style={styles.td}>{e.id}</td>
                                    <td style={styles.td}>{e.person}</td>
                                    <td style={styles.td}>{e.event_type}</td>
                                    <td style={styles.td}>{e.object_name}</td>
                                    <td style={styles.td}>
                                        {Number(e.confidence || 0).toFixed(2)}
                                    </td>
                                    <td style={styles.td}>{e.timestamp}</td>
                                    <td style={styles.td}>{e.description}</td>
                                </tr>
                            ))
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    );
}

function StatCard({ title, value }) {
    return (
        <div style={styles.statCard}>
            <h3>{title}</h3>
            <h2>{value}</h2>
        </div>
    );
}

const styles = {
    page: {
        minHeight: "100vh",
        background: "#111827",
        color: "white",
        padding: "30px",
        fontFamily: "Arial"
    },
    title: {
        color: "#38bdf8",
        fontSize: "42px",
        marginBottom: "30px"
    },
    error: {
        background: "#7f1d1d",
        padding: "15px",
        borderRadius: "8px",
        marginBottom: "20px"
    },
    statsGrid: {
        display: "grid",
        gridTemplateColumns: "repeat(4, 1fr)",
        gap: "20px",
        marginBottom: "25px"
    },
    statCard: {
        background: "#1f2937",
        padding: "25px",
        borderRadius: "12px"
    },
    card: {
        background: "#1f2937",
        padding: "25px",
        borderRadius: "12px",
        marginBottom: "25px"
    },
    row: {
        display: "flex",
        gap: "12px",
        alignItems: "center",
        flexWrap: "wrap"
    },
    input: {
        flex: 1,
        padding: "14px",
        borderRadius: "8px",
        border: "none",
        fontSize: "16px"
    },
    button: {
        padding: "14px 25px",
        borderRadius: "8px",
        border: "none",
        background: "#38bdf8",
        fontWeight: "bold",
        cursor: "pointer",
        fontSize: "16px"
    },
    greenButton: {
        padding: "14px 25px",
        borderRadius: "8px",
        border: "none",
        background: "#22c55e",
        color: "white",
        fontWeight: "bold",
        cursor: "pointer",
        fontSize: "16px"
    },
    dangerButton: {
        padding: "14px 25px",
        borderRadius: "8px",
        border: "none",
        background: "#ef4444",
        color: "white",
        fontWeight: "bold",
        cursor: "pointer",
        fontSize: "16px"
    },
    answer: {
        background: "#020617",
        color: "white",
        padding: "20px",
        borderRadius: "10px",
        whiteSpace: "pre-wrap",
        marginTop: "10px",
        fontSize: "16px"
    },
    matchBox: {
        marginTop: "20px",
        background: "#020617",
        padding: "20px",
        borderRadius: "10px"
    },
    imageRow: {
        display: "flex",
        gap: "30px",
        marginTop: "20px",
        flexWrap: "wrap"
    },
    previewImage: {
        borderRadius: "10px",
        border: "2px solid #38bdf8"
    },
    table: {
        width: "100%",
        borderCollapse: "collapse",
        background: "#020617"
    },
    th: {
        padding: "12px",
        borderBottom: "1px solid #374151",
        color: "#38bdf8",
        textAlign: "left"
    },
    td: {
        padding: "12px",
        borderBottom: "1px solid #374151"
    }
};