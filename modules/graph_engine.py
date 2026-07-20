import networkx as nx


def build_fraud_graph(df):
    """
    Build a fraud knowledge graph from complaint data.
    """

    G = nx.Graph()

    for _, row in df.iterrows():

        case = str(row["case_id"])

        # Add fraud case node
        G.add_node(
            case,
            node_type="case",
            label=case
        )

        # Add connected entities
        entities = {
            str(row["phone"]): "phone",
            str(row["bank_account"]): "bank",
            str(row["device_id"]): "device",
            str(row["ip_address"]): "ip",
            str(row["victim_city"]): "location"
        }

        for entity, entity_type in entities.items():

            G.add_node(
                entity,
                node_type=entity_type,
                label=entity
            )

            G.add_edge(
                case,
                entity,
                relationship="linked_to"
            )

    return G


def detect_fraud_rings(G):
    """
    Detect communities representing potential organized fraud rings.
    """

    communities = list(
        nx.community.greedy_modularity_communities(G)
    )

    ring_data = []

    ring_number = 1

    for community in communities:

        cases = [
            node
            for node in community
            if G.nodes[node].get("node_type") == "case"
        ]

        if len(cases) >= 2:

            ring_data.append({
                "ring_id": f"RING-{ring_number:03}",
                "members": list(community),
                "cases": sorted(cases),
                "case_count": len(cases)
            })

            ring_number += 1

    return ring_data


def calculate_centrality(G):
    """
    Calculate graph centrality to identify influential entities.
    """

    degree = nx.degree_centrality(G)

    betweenness = nx.betweenness_centrality(G)

    results = []

    for node in G.nodes():

        node_type = G.nodes[node].get("node_type")

        if node_type != "case":

            results.append({
                "entity": node,
                "type": node_type,
                "degree_centrality": round(
                    degree[node],
                    4
                ),
                "betweenness_centrality": round(
                    betweenness[node],
                    4
                )
            })

    return sorted(
        results,
        key=lambda item: item["betweenness_centrality"],
        reverse=True
    )