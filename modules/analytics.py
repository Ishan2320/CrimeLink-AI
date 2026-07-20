import networkx as nx
import pandas as pd


def get_network_statistics(G, rings):
    """
    Calculate useful network statistics.
    """

    if G.number_of_nodes() == 0:
        return {}

    stats = {
        "Nodes": G.number_of_nodes(),
        "Edges": G.number_of_edges(),
        "Connected Components": nx.number_connected_components(G),
        "Network Density": round(nx.density(G), 4),
        "Average Clustering": round(nx.average_clustering(G), 4),
        "Largest Fraud Ring": max(
            [len(r["members"]) for r in rings],
            default=0
        )
    }

    return stats


def statistics_dataframe(stats):
    """
    Convert statistics dictionary into dataframe.
    """

    return pd.DataFrame({
        "Metric": list(stats.keys()),
        "Value": list(stats.values())
    })
print("Analytics module loaded")