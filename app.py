import streamlit as st
import pandas as pd
import plotly.express as px

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------

st.set_page_config(
    page_title="Amazon Sales Analytics Dashboard",
    page_icon="🛒",
    layout="wide"
)

# -------------------------------------------------
# CUSTOM CSS
# -------------------------------------------------

st.markdown("""
<style>

.stApp{
background:linear-gradient(135deg,#232F3E,#146EB4,#FF9900);
background-attachment:fixed;
}

h1,h2,h3,h4{
color:white;
text-align:center;
}

p,label,span{
color:white;
}

[data-testid="stSidebar"]{
background:linear-gradient(180deg,#131921,#232F3E);
}

[data-testid="stMetric"]{
background:rgba(255,255,255,0.18);
padding:18px;
border-radius:18px;
box-shadow:0px 8px 18px rgba(0,0,0,.25);
}

[data-testid="stMetricLabel"]{
color:white;
font-weight:bold;
}

[data-testid="stMetricValue"]{
color:white;
font-size:30px;
}

div[data-testid="stPlotlyChart"]{
background:white;
padding:10px;
border-radius:15px;
box-shadow:0px 5px 15px rgba(0,0,0,.2);
}

button[kind="primary"]{
background:#FF9900;
}

</style>
""", unsafe_allow_html=True)

# -------------------------------------------------
# HEADER
# -------------------------------------------------

st.markdown("""
# 🛒 Amazon Sales Analytics Dashboard

### Interactive Business Intelligence Dashboard

---
""")

# -------------------------------------------------
# LOAD DATA
# -------------------------------------------------

@st.cache_data
def load_data():

    df = pd.read_csv("amazon.csv")

    # Clean price columns
    df["actual_price"] = (
        df["actual_price"]
        .astype(str)
        .str.replace("₹", "", regex=False)
        .str.replace(",", "", regex=False)
        .astype(float)
    )

    df["discounted_price"] = (
        df["discounted_price"]
        .astype(str)
        .str.replace("₹", "", regex=False)
        .str.replace(",", "", regex=False)
        .astype(float)
    )

    # Clean discount percentage
    df["discount_percentage"] = (
        df["discount_percentage"]
        .astype(str)
        .str.replace("%", "", regex=False)
        .astype(float)
    )

    # Convert rating
    df["rating"] = pd.to_numeric(
        df["rating"],
        errors="coerce"
    )

    # Convert rating count
    df["rating_count"] = (
        df["rating_count"]
        .astype(str)
        .str.replace(",", "", regex=False)
    )

    df["rating_count"] = pd.to_numeric(
        df["rating_count"],
        errors="coerce"
    )

    return df


df = load_data()

# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------

st.sidebar.title("🛒 Amazon Dashboard")
st.sidebar.markdown("---")

search = st.sidebar.text_input(
    "🔍 Search Product"
)

categories = sorted(
    df["category"].dropna().unique()
)

selected_category = st.sidebar.selectbox(
    "📦 Category",
    ["All"] + list(categories)
)

rating = st.sidebar.slider(
    "⭐ Minimum Rating",
    min_value=0.0,
    max_value=5.0,
    value=0.0
)

price = st.sidebar.slider(
    "💰 Maximum Price",
    min_value=0,
    max_value=int(df["actual_price"].max()),
    value=int(df["actual_price"].max())
)

# -------------------------------------------------
# FILTER DATA
# -------------------------------------------------

filtered_df = df.copy()

if selected_category != "All":
    filtered_df = filtered_df[
        filtered_df["category"] == selected_category
    ]

if search:
    filtered_df = filtered_df[
        filtered_df["product_name"].str.contains(
            search,
            case=False,
            na=False
        )
    ]

filtered_df = filtered_df[
    filtered_df["rating"] >= rating
]

filtered_df = filtered_df[
    filtered_df["actual_price"] <= price
]

st.sidebar.success(
    f"Products Found: {len(filtered_df)}"
)

# -------------------------------------------------
# HANDLE EMPTY FILTER
# -------------------------------------------------

if filtered_df.empty:
    st.warning(
        "No products found. Please change the filters."
    )
    st.stop()
# -------------------------------------------------
# KPI CARDS
# -------------------------------------------------

st.subheader("📊 Dashboard Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "📦 Products",
    len(filtered_df)
)

c2.metric(
    "⭐ Avg Rating",
    f"{filtered_df['rating'].mean():.2f}"
)

c3.metric(
    "💰 Avg Price",
    f"₹ {filtered_df['discounted_price'].mean():,.0f}"
)

c4.metric(
    "🎁 Avg Discount",
    f"{filtered_df['discount_percentage'].mean():.1f}%"
)

st.divider()

# -------------------------------------------------
# DATASET INFORMATION
# -------------------------------------------------

a, b, c = st.columns(3)

a.info(f"Rows : {len(filtered_df)}")
b.info(f"Columns : {len(filtered_df.columns)}")
c.info(f"Categories : {filtered_df['category'].nunique()}")

st.divider()

# -------------------------------------------------
# SALES ANALYTICS
# -------------------------------------------------

st.subheader("📊 Sales Analytics")

# =================================================
# CHART 1 & 2
# =================================================

left, right = st.columns(2)

with left:

    top_categories = (
        filtered_df["category"]
        .value_counts()
        .head(10)
    )

    fig = px.bar(
        x=top_categories.values,
        y=top_categories.index,
        orientation="h",
        title="🏆 Top 10 Product Categories",
        color=top_categories.values,
        color_continuous_scale="Blues"
    )

    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        xaxis_title="Number of Products",
        yaxis_title="Category"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    fig = px.histogram(
        filtered_df,
        x="rating",
        nbins=20,
        title="⭐ Product Rating Distribution",
        color_discrete_sequence=["#4CAF50"]
    )

    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# =================================================
# CHART 3 & 4
# =================================================

left, right = st.columns(2)

with left:

    fig = px.box(
        filtered_df,
        y="actual_price",
        title="💰 Price Distribution"
    )

    fig.update_layout(
        height=450,
        title_x=0.5
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    fig = px.scatter(
        filtered_df,
        x="rating",
        y="rating_count",
        color="discount_percentage",
        size="discount_percentage",
        hover_name="product_name",
        title="⭐ Ratings vs Reviews"
    )

    fig.update_layout(
        height=450,
        title_x=0.5
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# =================================================
# CHART 5 & 6
# =================================================

left, right = st.columns(2)

with left:

    top_discount = (
        filtered_df
        .sort_values(
            "discount_percentage",
            ascending=False
        )
        .head(10)
    )

    fig = px.bar(
        top_discount,
        x="discount_percentage",
        y="product_name",
        orientation="h",
        title="🎁 Top 10 Highest Discounted Products",
        color="discount_percentage",
        color_continuous_scale="Reds"
    )

    fig.update_layout(
        height=500,
        title_x=0.5
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    fig = px.pie(
        filtered_df,
        names="category",
        title="📦 Product Category Share"
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    fig.update_layout(
        height=500,
        title_x=0.5
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()
# -------------------------------------------------
# PREMIUM PRODUCTS
# -------------------------------------------------

st.subheader("💎 Premium Products")

premium = (
    filtered_df
    .sort_values(
        "actual_price",
        ascending=False
    )
    .head(10)
)

st.dataframe(
    premium[
        [
            "product_name",
            "actual_price",
            "discounted_price",
            "rating"
        ]
    ],
    use_container_width=True,
    hide_index=True
)

st.divider()

# -------------------------------------------------
# TOP REVIEWED PRODUCTS
# -------------------------------------------------

st.subheader("🏆 Top 10 Most Reviewed Products")

top_reviewed = (
    filtered_df
    .sort_values(
        "rating_count",
        ascending=False
    )
    .head(10)
)

st.dataframe(
    top_reviewed[
        [
            "product_name",
            "rating",
            "rating_count",
            "discounted_price"
        ]
    ],
    use_container_width=True,
    hide_index=True
)

st.divider()

# -------------------------------------------------
# TOP RATED PRODUCTS
# -------------------------------------------------

st.subheader("⭐ Top Rated Products")

top_rated = (
    filtered_df
    .sort_values(
        ["rating", "rating_count"],
        ascending=[False, False]
    )
    .head(10)
)

st.dataframe(
    top_rated[
        [
            "product_name",
            "rating",
            "actual_price",
            "discounted_price"
        ]
    ],
    use_container_width=True,
    hide_index=True
)

st.divider()

# -------------------------------------------------
# DOWNLOAD FILTERED DATASET
# -------------------------------------------------

st.subheader("📥 Download Dataset")

csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Dataset",
    data=csv,
    file_name=f"Amazon_Filtered_{len(filtered_df)}_Products.csv",
    mime="text/csv"
)

st.divider()

# -------------------------------------------------
# DATA PREVIEW
# -------------------------------------------------

st.subheader("📋 Dataset Preview")

with st.expander("Click here to view the complete filtered dataset"):

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

st.divider()
# -------------------------------------------------
# BUSINESS INSIGHTS
# -------------------------------------------------

st.subheader("💡 Business Insights")

insights = [
    "⭐ Most products have ratings above 4.0, indicating strong customer satisfaction.",
    "📦 Electronics and accessories dominate the Amazon product catalog.",
    "🎁 Products with higher discounts generally attract more customer attention.",
    "🏆 Highly reviewed products usually maintain consistently good ratings.",
    "💰 Discounted prices are significantly lower than actual prices, increasing customer interest.",
    "📈 Premium products often receive excellent ratings and reviews.",
    "📊 Category-wise analysis helps identify high-performing product segments.",
    "🛍️ Customers tend to trust products with a large number of reviews.",
    "📉 Attractive discount campaigns improve product visibility.",
    "🚀 Interactive dashboards enable faster and better business decisions."
]

for insight in insights:
    st.success(insight)

st.divider()

# -------------------------------------------------
# PROJECT SUMMARY
# -------------------------------------------------

st.subheader("📌 Project Summary")

col1, col2 = st.columns(2)

with col1:

    st.info("""
### 🛠️ Technologies Used

- 🐍 Python
- 🐼 Pandas
- 📈 Plotly Express
- 🎨 Streamlit
""")

with col2:

    st.info("""
### ✨ Features

- 🔍 Product Search
- 📦 Category Filter
- ⭐ Rating Filter
- 💰 Price Filter
- 📊 KPI Cards
- 📈 Interactive Charts
- 📋 Product Tables
- 📥 CSV Download
- 💡 Business Insights
""")

st.divider()

# -------------------------------------------------
# FOOTER
# -------------------------------------------------

st.markdown(
"""
---
<div style="text-align:center;">

<h2>🛒 Amazon Sales Analytics Dashboard</h2>

<h3 style="color:#FF9900;">
Developed by Chaitra Deepika
</h3>

<p>
TFI Summer Internship 2026
</p>

<p>
🐍 Python &nbsp; | &nbsp;
🐼 Pandas &nbsp; | &nbsp;
📈 Plotly &nbsp; | &nbsp;
🎨 Streamlit
</p>

<h4>
⭐ Thank you for visiting this dashboard! ⭐
</h4>

</div>
""",
unsafe_allow_html=True
)