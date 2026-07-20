import networkx as nx


def calculate_risk_scores(G):
    """
    Calculate explainable network risk scores for each entity.
    """

    degree = nx.degree_centrality(G)

    betweenness = nx.betweenness_centrality(G)

    pagerank = nx.pagerank(G)

    scores = []

    max_degree = max(degree.values()) if degree else 1

    max_betweenness = (
        max(betweenness.values())
        if betweenness
        else 1
    )

    max_pagerank = (
        max(pagerank.values())
        if pagerank
        else 1
    )

    # Prevent division by zero
    max_degree = max_degree or 1
    max_betweenness = max_betweenness or 1
    max_pagerank = max_pagerank or 1

    for node in G.nodes():

        node_type = G.nodes[node].get("node_type")

        # Do not assign entity risk scores to case nodes
        if node_type == "case":
            continue

        degree_score = (
            degree[node] / max_degree
        )

        betweenness_score = (
            betweenness[node] / max_betweenness
        )

        pagerank_score = (
            pagerank[node] / max_pagerank
        )

        risk = (
            degree_score * 0.40
            + betweenness_score * 0.35
            + pagerank_score * 0.25
        ) * 100

        if risk >= 75:
            risk_level = "CRITICAL"

        elif risk >= 50:
            risk_level = "HIGH"

        elif risk >= 25:
            risk_level = "MEDIUM"

        else:
            risk_level = "LOW"

        scores.append({
            "entity": node,
            "type": node_type,
            "risk_score": round(risk, 1),
            "risk_level": risk_level,
            "connections": G.degree(node)
        })

    return sorted(
        scores,
        key=lambda item: item["risk_score"],
        reverse=True
    )