from database import get_events


def ask_logs(question: str):
    question = question.lower().strip()
    events = get_events(100)

    if not events:
        return "No security events found yet."

    filtered = []

    for e in events:
        text = f"""
        {e['person']} {e['event_type']} {e['object_name']} 
        {e['timestamp']} {e['description']}
        """.lower()

        if "knife" in question:
            if "knife" in text:
                filtered.append(e)

        elif "suspicious" in question or "dangerous" in question:
            if "suspicious" in text or "critical" in text:
                filtered.append(e)

        elif "unauthorized" in question or "unknown" in question:
            if "unauthorized" in text or "unknown" in text:
                filtered.append(e)

        elif "authorized" in question or "enter the name here" in question:
            if "authorized" in text or "enter the name here" in text:
                filtered.append(e)

        elif "object" in question or "carrying" in question:
            if "object" in text or "carrying" in text:
                filtered.append(e)

        elif "summary" in question:
            total = len(events)
            authorized = sum(1 for x in events if x["event_type"] == "Authorized")
            unauthorized = sum(1 for x in events if x["event_type"] == "Unauthorized")
            suspicious = sum(1 for x in events if "Suspicious" in x["event_type"] or "CRITICAL" in x["event_type"])

            return f"""
Security Summary:
Total Events: {total}
Authorized Events: {authorized}
Unauthorized Events: {unauthorized}
Suspicious Events: {suspicious}
"""

        else:
            filtered.append(e)

    if not filtered:
        if "knife" in question:
            return "No knife was detected in the security logs."
        if "suspicious" in question or "dangerous" in question:
            return "No suspicious activity found."
        return "No matching security event found."

    answer = "Matching security logs:\n\n"

    seen = set()

    for e in filtered[:10]:
        key = f"{e['person']}-{e['event_type']}-{e['object_name']}-{e['description']}"

        if key in seen:
            continue

        seen.add(key)

        answer += f"""
Person: {e['person']}
Event: {e['event_type']}
Object: {e['object_name']}
Confidence: {round(e['confidence'], 2)}
Time: {e['timestamp']}
Description: {e['description']}
-------------------------
"""

    return answer