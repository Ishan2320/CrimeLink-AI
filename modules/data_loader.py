import re

import pandas as pd
import streamlit as st

from config.settings import MAX_UPLOAD_MB


REQUIRED_COLUMNS = [
    "case_id",
    "date",
    "victim_city",
    "phone",
    "bank_account",
    "device_id",
    "ip_address",
    "amount",
    "fraud_type"
]

CRITICAL_COLUMNS = [
    "case_id",
    "phone",
    "bank_account",
    "device_id",
    "ip_address"
]


@st.cache_data(show_spinner=False)
def load_data(file):
    """
    Load, validate and clean fraud complaint data.

    Validation performed:
    - Maximum upload size
    - Empty dataset
    - Required columns
    - Invalid dates
    - Missing critical values
    - Basic string sanitization
    """

    # ----------------------------
    # File size validation
    # ----------------------------

    if hasattr(file, "size"):
        size_mb = file.size / (1024 * 1024)

        if size_mb > MAX_UPLOAD_MB:
            raise ValueError(
                f"CSV exceeds {MAX_UPLOAD_MB} MB upload limit."
            )

    # ----------------------------
    # Read CSV
    # ----------------------------

    df = pd.read_csv(file)

    if df.empty:
        raise ValueError(
            "The uploaded CSV is empty."
        )

    # ----------------------------
    # Required columns
    # ----------------------------

    missing = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing:

        expected = ", ".join(REQUIRED_COLUMNS)

        raise ValueError(
            f"""
Missing columns:

{', '.join(missing)}

Expected format:

{expected}
"""
        )

    # ----------------------------
    # Remove rows with missing IDs
    # ----------------------------

    before = len(df)

    df = df.dropna(
        subset=CRITICAL_COLUMNS
    )

    removed = before - len(df)

    if removed > 0:
        st.warning(
            f"{removed} rows removed because "
            f"critical fields were missing."
        )

    # ----------------------------
    # Clean string columns
    # ----------------------------

    string_columns = df.select_dtypes(
        include="object"
    ).columns

    for column in string_columns:

        df[column] = (
            df[column]
            .astype(str)
            .apply(
                lambda value: re.sub(
                    r"[<>\"']",
                    "",
                    value
                )
            )
            .str.strip()
        )

    # ----------------------------
    # Dates
    # ----------------------------

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    invalid_dates = df["date"].isna().sum()

    if invalid_dates > 0:

        st.warning(
            f"{invalid_dates} rows contained "
            "invalid dates and were removed."
        )

        df = df.dropna(
            subset=["date"]
        )

    # ----------------------------
    # Amount
    # ----------------------------

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    ).fillna(0)

    return df.reset_index(drop=True)