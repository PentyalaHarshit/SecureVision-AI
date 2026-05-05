from database import get_events


def run_security_crew(question: str):
    events = get_events(100)

    if not events:
        return "No security logs found."

    question = question.lower()

    total = len(events)
    authorized = sum(1 for e in events if e["event_type"] == "Authorized")
    unauthorized = sum(1 for e in events if e["event_type"] == "Unauthorized")
    suspicious = sum(
        1 for e in events
        if "suspicious" in e["event_type"].lower()
        or "critical" in e["event_type"].lower()
    )

    latest = events[0]

    risk = "Low"
    if unauthorized > 0:
        risk = "Medium"
    if suspicious > 0:
        risk = "High"

    return f"""
CrewAI Security Analysis

Question: {question}

Total Events: {total}
Authorized Events: {authorized}
Unauthorized Events: {unauthorized}
Suspicious Events: {suspicious}

Latest Event:
Person: {latest["person"]}
Event: {latest["event_type"]}
Object: {latest["object_name"]}
Time: {latest["timestamp"]}
Description: {latest["description"]}

Risk Level: {risk}

Final Report:
The system analyzed the surveillance logs. Current risk level is {risk}.
"""