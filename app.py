import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- Page Config ----------------

st.set_page_config(page_title="E-Commerce Dashboard", page_icon="📊", layout="wide")

# ---------------- CSS ----------------

st.markdown(
    """
<style>

/* Main App */

.stApp{
background:linear-gradient(
135deg,
#0f172a,
#111827,
#1e293b
);
color:white;
}

/* Sidebar */

[data-testid="stSidebar"]{
background:#0B1220;
}

/* KPI Cards */

[data-testid="metric-container"]{
background:rgba(255,255,255,.05);
border:1px solid rgba(255,255,255,.1);
padding:18px;
border-radius:20px;
backdrop-filter:blur(10px);
box-shadow:0 8px 30px rgba(0,0,0,.25);
}

/* Dataframe */

[data-testid="stDataFrame"]{
background:rgba(255,255,255,.05);
border-radius:15px;
padding:10px;
}

/* Titles */

h1{
font-size:40px !important;
font-weight:800 !important;
color:white;
}

h2,h3{
color:white;
}

/* Divider */

hr{
border-color:#333;
}

</style>
""",
    unsafe_allow_html=True,
)


# ---------------- Load Dataset ----------------


@st.cache_data
def load_data():

    df = pd.read_csv("data/customers.csv")

    df["PurchaseDate"] = pd.to_datetime(df["PurchaseDate"])

    return df


df = load_data()

# ---------------- RFM Calculation ----------------

today = df["PurchaseDate"].max() + pd.Timedelta(days=1)

rfm = df.groupby("CustomerID").agg(
    {
        "PurchaseDate": lambda x: (today - x.max()).days,
        "CustomerID": "count",
        "Amount": "sum",
    }
)

rfm.columns = ["Recency", "Frequency", "Monetary"]

rfm = rfm.reset_index()


# ---------------- Scores ----------------

rfm["R"] = pd.qcut(rfm["Recency"], 5, labels=[5, 4, 3, 2, 1])

rfm["F"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5])

rfm["M"] = pd.qcut(rfm["Monetary"], 5, labels=[1, 2, 3, 4, 5])

rfm["RFM"] = (rfm["R"].astype(int) + rfm["F"].astype(int) + rfm["M"].astype(int)) / 3


# ---------------- Segment Function ----------------


def get_segment(score):

    if score >= 4.5:
        return "Champions"

    elif score >= 3.5:
        return "Loyal Customers"

    elif score >= 2.5:
        return "Promising"

    elif score >= 1.5:
        return "At Risk"

    else:
        return "Lost"


rfm["Segment"] = rfm["RFM"].apply(get_segment)

# ---------------- Sidebar ----------------

st.sidebar.title("⚙ Dashboard Filters")

selected_segment = st.sidebar.selectbox(
    "Customer Segment", ["All"] + list(rfm["Segment"].unique())
)

# Filter Data

filtered = rfm.copy()

if selected_segment != "All":

    filtered = filtered[filtered["Segment"] == selected_segment]


# ---------------- Header ----------------

st.markdown("""

# 📊E-Commerce Customer Analytics Dashboard

### Customer Segmentation using RFM Analysis

Analyze customer behavior and identify high-value users.

""")

st.divider()


# ---------------- KPI Cards ----------------

c1, c2, c3, c4 = st.columns(4)

c1.metric("Customers", len(filtered))

c2.metric("Revenue", f"₹{filtered['Monetary'].sum():,.0f}")

c3.metric("Avg Order", f"₹{filtered['Monetary'].mean():,.0f}")

c4.metric("Champions", len(filtered[filtered["Segment"] == "Champions"]))

st.divider()


# ---------------- Charts ----------------

col1, col2 = st.columns(2)

with col1:

    st.subheader("Customer Segments")

    fig = px.pie(
        filtered,
        names="Segment",
        hole=0.65,
        color="Segment",
        color_discrete_map={
            "Champions": "#22c55e",
            "Loyal Customers": "#3b82f6",
            "Promising": "#f59e0b",
            "At Risk": "#ef4444",
            "Lost": "#8b5cf6",
        },
    )

    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="white", height=450)

    st.plotly_chart(fig, use_container_width=True)


with col2:

    st.subheader("Frequency vs Monetary")

    fig2 = px.scatter(
        filtered,
        x="Frequency",
        y="Monetary",
        color="Segment",
        size="RFM",
        hover_data=["CustomerID"],
    )

    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        height=450,
    )

    st.plotly_chart(fig2, use_container_width=True)


# ---------------- Segment Count ----------------

st.subheader("Segment Distribution")

segment_count = filtered["Segment"].value_counts().reset_index()

segment_count.columns = ["Segment", "Customers"]

bar = px.bar(segment_count, x="Segment", y="Customers", color="Segment")

bar.update_layout(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white"
)

st.plotly_chart(bar, use_container_width=True)


# ---------------- Table ----------------

st.subheader("Customer Details")

st.dataframe(filtered, use_container_width=True, height=450)


# ---------------- Footer ----------------

st.markdown(
    """
---
<center>

Built with Streamlit • Plotly • Pandas

</center>
""",
    unsafe_allow_html=True,
)
