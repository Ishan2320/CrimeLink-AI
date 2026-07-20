import streamlit as st


def investigation_filters(df):
    """
    Sidebar filters for Crime Link AI.
    Returns a filtered dataframe.
    """

    st.sidebar.markdown("---")
    st.sidebar.subheader("🔎 Investigation Filters")

    # Fraud Type
    fraud_types = sorted(df["fraud_type"].unique())

    selected_types = st.sidebar.multiselect(
        "Fraud Type",
        fraud_types,
        default=fraud_types
    )

    # City
    cities = sorted(df["victim_city"].unique())

    selected_cities = st.sidebar.multiselect(
        "Victim City",
        cities,
        default=cities
    )

    # Amount

    min_amount = int(df["amount"].min())
    max_amount = int(df["amount"].max())

    amount_range = st.sidebar.slider(
        "Transaction Amount (₹)",
        min_amount,
        max_amount,
        (min_amount, max_amount)
    )

    filtered = df[
        (df["fraud_type"].isin(selected_types))
        &
        (df["victim_city"].isin(selected_cities))
        &
        (
            df["amount"].between(
                amount_range[0],
                amount_range[1]
            )
        )
    ]

    st.sidebar.success(
        f"{len(filtered)} cases selected"
    )

    return filtered