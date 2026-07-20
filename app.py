import streamlit as st
import pandas as pd
import plotly.express as px
from pyvis.network import Network
import streamlit.components.v1 as components
import tempfile
import os
from modules.logger import logger

from modules.data_loader import load_data
from modules.graph_engine import (
    build_fraud_graph,
    detect_fraud_rings,
    calculate_centrality
)
from modules.risk_engine import calculate_risk_scores
from modules.intelligence import generate_intelligence_summary
from modules.filters import investigation_filters

from modules.analytics import (
    get_network_statistics,
    statistics_dataframe
)
from modules.voice import voice_search


# -------------------------------------------------
# PAGE CONFIGURATION
# -------------------------------------------------

st.set_page_config(
    page_title="CRIME LINK AI",
    page_icon="🔗",
    layout="wide"
)

from modules.logger import logger


# -------------------------------------------------
# CUSTOM DESIGN
# -------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #07111f;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #0c1929;
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    color: #00d4ff;
    margin-bottom: 0px;
}

.subtitle {
    color: #a5b4c7;
    font-size: 17px;
    margin-bottom: 20px;
}

.intelligence-box {
    background-color: #101e31;
    border-left: 5px solid #00d4ff;
    padding: 18px;
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)


# -------------------------------------------------
# HEADER
# -------------------------------------------------

st.markdown(
    '<div class="main-title">🔗 CRIME LINK AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'AI-Powered Fraud Ring Network Intelligence Platform'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------

st.sidebar.title("� CRIME LINK  AI")

st.sidebar.caption(
    "Digital Public Safety Intelligence Platform"
)

uploaded_file = st.sidebar.file_uploader(
    "Upload Fraud Dataset",
    type=["csv"]
)

st.sidebar.divider()

st.sidebar.subheader("🎤 Voice Investigator")

voice_query = voice_search()

if voice_query:
    st.sidebar.success(f"You said: {voice_query}")

# -------------------------------------------------
# LOAD DATA
# -------------------------------------------------

# -------------------------------------------------
# LOAD DATA
# -------------------------------------------------

try:

    if uploaded_file is not None:

        df = load_data(uploaded_file)

        st.sidebar.success(
            "Custom dataset loaded successfully."
        )

    else:

        default_path = os.path.join(
            "data",
            "fraud_cases.csv"
        )

        df = load_data(default_path)

        st.sidebar.info(
            "Using built-in demonstration dataset."
        )

    # Apply filters to BOTH uploaded and default datasets
    df = investigation_filters(df)

    logger.info(
        f"Dataset loaded successfully. Records: {len(df)}"
    )

except Exception as error:

    st.error(
        f"Failed to load fraud data: {error}"
    )

    st.stop()


# -------------------------------------------------
# RUN FRAUD INTELLIGENCE ENGINE
# -------------------------------------------------

G = build_fraud_graph(df)

logger.info(
    f"Fraud graph created successfully. "
    f"Nodes: {G.number_of_nodes()}, "
    f"Edges: {G.number_of_edges()}"
)

rings = detect_fraud_rings(G)

# NEW
network_stats = get_network_statistics(G, rings)
stats_df = statistics_dataframe(network_stats)

risk_data = calculate_risk_scores(G)

centrality_data = calculate_centrality(G)

risk_df = pd.DataFrame(risk_data)


# -------------------------------------------------
# METRICS
# -------------------------------------------------

total_amount = df["amount"].sum()

critical_entities = len(
    risk_df[
        risk_df["risk_level"] == "CRITICAL"
    ]
)

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "📁 Fraud Cases",
    len(df)
)

col2.metric(
    "🕸️ Fraud Rings",
    len(rings)
)

col3.metric(
    "🔗 Entities Analyzed",
    G.number_of_nodes()
)

col4.metric(
    "🚨 Critical Entities",
    critical_entities
)

col5.metric(
    "💰 Money Traced",
    f"₹{total_amount / 100000:.1f}L"
)

st.divider()


# -------------------------------------------------
# DASHBOARD TABS
# -------------------------------------------------

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🎯 Command Center",
    "🕸️ Network Intelligence",
    "🚨 Fraud Rings",
    "🔎 Entity Investigation",
    "📊 Analytics",
    "📈 Network Statistics"
])


# -------------------------------------------------
# TAB 1 - COMMAND CENTER
# -------------------------------------------------

with tab1:

    st.subheader(
        "🎯 Intelligence Command Center"
    )

    left, right = st.columns([2, 1])

    with left:

        fraud_counts = (
            df["fraud_type"]
            .value_counts()
            .reset_index()
        )

        fraud_counts.columns = [
            "Fraud Type",
            "Cases"
        ]

        fig = px.bar(
            fraud_counts,
            x="Fraud Type",
            y="Cases",
            title="Fraud Cases by Category"
        )

        fig.update_layout(
            paper_bgcolor="#07111f",
            plot_bgcolor="#07111f",
            font_color="white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        st.subheader(
            "🚨 Critical Intelligence"
        )

        critical = risk_df[
            risk_df["risk_level"] == "CRITICAL"
        ].head(5)

        if critical.empty:

            st.info(
                "No critical entities detected."
            )

        else:

            for _, row in critical.iterrows():

                st.error(
                    f"{row['entity']} | "
                    f"Risk: {row['risk_score']}/100"
                )

    st.subheader(
        "🔥 Top High-Risk Network Entities"
    )

    display_risk = risk_df[
        [
            "entity",
            "type",
            "risk_score",
            "risk_level",
            "connections"
        ]
    ].head(10)

    st.dataframe(
        display_risk,
        use_container_width=True,
        hide_index=True
    )


# -------------------------------------------------
# TAB 2 - NETWORK INTELLIGENCE
# -------------------------------------------------

with tab2:

    st.subheader(
        "🕸️ Interactive Fraud Knowledge Graph"
    )

    st.caption(
        "Explore connections between fraud cases, "
        "bank accounts, phone numbers, devices, "
        "IP addresses and locations."
    )

    net = Network(
        height="650px",
        width="100%",
        bgcolor="#07111f",
        font_color="white"
    )

    colors = {
        "case": "#3498db",
        "phone": "#e74c3c",
        "bank": "#f39c12",
        "device": "#9b59b6",
        "ip": "#1abc9c",
        "location": "#2ecc71"
    }

    for node in G.nodes():

        node_type = G.nodes[node].get(
            "node_type",
            "unknown"
        )

        node_risk = next(
            (
                item["risk_score"]
                for item in risk_data
                if item["entity"] == node
            ),
            None
        )

        title = (
            f"Entity: {node}<br>"
            f"Type: {node_type}"
        )

        if node_risk is not None:

            title += (
                f"<br>Risk Score: {node_risk}/100"
            )

        net.add_node(
            str(node),
            label=str(node),
            color=colors.get(
                node_type,
                "#95a5a6"
            ),
            title=title
        )

    for source, target in G.edges():

        net.add_edge(
            str(source),
            str(target)
        )

    net.barnes_hut()

   # Generate the PyVis graph directly as HTML.
# This avoids the Windows FileExistsError caused by net.save_graph().

try:
    html = net.generate_html(notebook=False)

    components.html(
        html,
        height=670,
        scrolling=True
    )

except Exception as error:
    st.error(
        f"Unable to render network graph: {error}"
    )

    st.markdown(
        """
        **Graph Legend:**  
        🔵 Fraud Case &nbsp;&nbsp;
        🔴 Phone Number &nbsp;&nbsp;
        🟠 Bank Account &nbsp;&nbsp;
        🟣 Device &nbsp;&nbsp;
        🟢 IP Address / Location
        """
    )


# -------------------------------------------------
# TAB 3 - FRAUD RINGS
# -------------------------------------------------

with tab3:

    st.subheader(
        "🚨 Detected Organized Fraud Rings"
    )

    st.write(
        f"The graph intelligence engine detected "
        f"**{len(rings)} potential organized fraud rings**."
    )

    if not rings:

        st.info(
            "No organized fraud rings were detected."
        )

    for ring in rings:

        with st.expander(
            f"🚨 {ring['ring_id']} — "
            f"{ring['case_count']} Connected Cases"
        ):

            c1, c2 = st.columns(2)

            c1.metric(
                "Connected Cases",
                ring["case_count"]
            )

            c2.metric(
                "Total Network Members",
                len(ring["members"])
            )

            st.write(
                "**Cases:**",
                ", ".join(ring["cases"])
            )

            entity_members = [
                str(member)
                for member in ring["members"]
                if member not in ring["cases"]
            ]

            st.write(
                "**Connected Entities:**",
                ", ".join(entity_members)
            )


# -------------------------------------------------
# TAB 4 - ENTITY INVESTIGATION
# -------------------------------------------------

with tab4:

    st.subheader(
        "🔎 Entity Intelligence Investigation"
    )

    st.caption(
        "Select a suspicious entity to generate "
        "an explainable network intelligence assessment."
    )

    if not risk_df.empty:

        entity_options = (
            risk_df["entity"].tolist()
        )

        selected_entity = st.selectbox(
            "Select an entity for investigation",
            entity_options
        )

        selected_record = risk_df[
            risk_df["entity"] == selected_entity
        ].iloc[0]

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Risk Score",
            f"{selected_record['risk_score']}/100"
        )

        c2.metric(
            "Threat Level",
            selected_record["risk_level"]
        )

        c3.metric(
            "Network Connections",
            selected_record["connections"]
        )

        st.divider()

        summary = generate_intelligence_summary(
            selected_entity,
            G,
            risk_data
        )

        st.markdown(summary)

    else:

        st.warning(
            "No entities available for investigation."
        )


# -------------------------------------------------
# TAB 5 - ANALYTICS
# -------------------------------------------------

with tab5:

    st.subheader(
        "📊 Fraud Intelligence Analytics"
    )

    left, right = st.columns(2)

    with left:

        city_data = (
            df.groupby("victim_city")["amount"]
            .sum()
            .reset_index()
        )

        fig = px.bar(
            city_data,
            x="victim_city",
            y="amount",
            title="Financial Loss by City"
        )

        fig.update_layout(
            paper_bgcolor="#07111f",
            plot_bgcolor="#07111f",
            font_color="white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        fraud_data = (
            df.groupby("fraud_type")["amount"]
            .sum()
            .reset_index()
        )

        fig = px.pie(
            fraud_data,
            names="fraud_type",
            values="amount",
            title="Financial Impact by Fraud Type"
        )

        fig.update_layout(
            paper_bgcolor="#07111f",
            font_color="white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.subheader(
        "📅 Fraud Activity Timeline"
    )

    timeline_data = (
        df.groupby("date")["amount"]
        .sum()
        .reset_index()
        .sort_values("date")
    )

    timeline_fig = px.line(
        timeline_data,
        x="date",
        y="amount",
        markers=True,
        title="Fraud Amount Over Time"
    )

    timeline_fig.update_layout(
        paper_bgcolor="#07111f",
        plot_bgcolor="#07111f",
        font_color="white"
    )

    st.plotly_chart(
        timeline_fig,
        use_container_width=True
    )

# -------------------------------------------------
# TAB 6 - NETWORK STATISTICS
# -------------------------------------------------

with tab6:

    st.subheader("📈 Network Statistics")

    st.dataframe(
        stats_df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Network Density",
        network_stats["Network Density"]
    )

    col2.metric(
        "Connected Components",
        network_stats["Connected Components"]
    )

    col3.metric(
        "Average Clustering",
        network_stats["Average Clustering"]
    )

    st.divider()

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Nodes",
        network_stats["Nodes"]
    )

    col5.metric(
        "Edges",
        network_stats["Edges"]
    )

    col6.metric(
        "Largest Fraud Ring",
        network_stats["Largest Fraud Ring"]
    )

# -------------------------------------------------
# FOOTER
# -------------------------------------------------

st.divider()

st.caption(
    "🛡️ CRIME Link AI | "
    "Digital Public Safety Intelligence Platform | "
    "© 2026 CyberSafe Solutions"
)