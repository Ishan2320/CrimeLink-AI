def generate_intelligence_summary(entity, G, risk_data):
    """
    Generate an explainable intelligence assessment for an entity.
    """

    record = next(
        (
            item
            for item in risk_data
            if item["entity"] == entity
        ),
        None
    )

    if not record:
        return "No intelligence information available."

    neighbors = list(G.neighbors(entity))

    connected_cases = [
        node
        for node in neighbors
        if G.nodes[node].get("node_type") == "case"
    ]

    other_entities = [
        node
        for node in neighbors
        if G.nodes[node].get("node_type") != "case"
    ]

    summary = f"""
### 🤖 AI Intelligence Assessment

**Entity:** {entity}

**Entity Type:** {record['type'].upper()}

**Risk Score:** {record['risk_score']}/100

**Threat Level:** {record['risk_level']}

The entity **{entity}** has been identified as a
**{record['risk_level'].lower()}-risk network entity**.

It currently has **{record['connections']} direct network connections**
and is directly linked to **{len(connected_cases)} known fraud cases**.

"""

    if connected_cases:

        summary += (
            "**Connected Fraud Cases:** "
            + ", ".join(connected_cases)
            + "\n\n"
        )

    if other_entities:

        summary += (
            "**Associated Entities:** "
            + ", ".join(map(str, other_entities))
            + "\n\n"
        )

    if record["risk_level"] == "CRITICAL":

        summary += """
### 🚨 Recommended Action

Immediate investigation is recommended. This entity demonstrates
critical structural importance within the detected fraud network.
Investigators should prioritize associated financial transactions,
communication records, device fingerprints, IP addresses, and linked
complaints.
"""

    elif record["risk_level"] == "HIGH":

        summary += """
### ⚠️ Recommended Action

Prioritize this entity for detailed investigation. Analyze connected
cases and identify whether the entity acts as a coordinator, financial
hub, communication hub, or intermediary.
"""

    else:

        summary += """
### 📡 Recommended Action

Continue monitoring this entity and correlate it against future fraud
complaints and intelligence feeds.
"""

    return summary