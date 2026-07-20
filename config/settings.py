"""
CrimeLink AI Configuration
"""

# Maximum upload size (MB)
MAX_UPLOAD_MB = 10

# Maximum graph size
MAX_GRAPH_NODES = 5000

# Risk thresholds
RISK_THRESHOLDS = {
    "CRITICAL": 75,
    "HIGH": 50,
    "MEDIUM": 25
}

# Graph colors
GRAPH_COLORS = {
    "case": "#3498db",
    "phone": "#e74c3c",
    "bank_account": "#f39c12",
    "device": "#9b59b6",
    "ip": "#1abc9c",
    "location": "#2ecc71",
    "upi": "#ff4da6"
}