# 🎓 Student Performance Analysis - Highlighted Professional Version

import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ===============================
# Page Config
# ===============================
st.set_page_config(page_title="Student Performance Analysis", layout="wide")

# ===============================
# Custom CSS Styling
# ===============================
st.markdown("""
<style>
.main-title {
    text-align: center;
    font-size: 40px;
    font-weight: bold;
}
.subtitle {
    text-align: center;
    font-size: 18px;
    color: gray;
}
.section-header {
    background-color: #f4f6f7;
    padding: 12px;
    border-radius: 10px;
    margin-top: 20px;
}
.insight-box {
    background-color: #eef5ff;
    padding: 15px;
    border-left: 6px solid #1f77b4;
    border-radius: 10px;
    margin-top: 10px;
}
</style>
""", unsafe_allow_html=True)

# ===============================
# Title
# ===============================
st.markdown("<div class='main-title'>📊 Student Performance Analysis Dashboard</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Analytical Insights with Filters & Interactive Visualization</div>", unsafe_allow_html=True)
st.divider()

# ===============================
# Load Data
# ===============================
@st.cache_data
def load_data():
    return pd.read_csv("student-por.csv")

try:
    df = load_data()
except:
    st.error("Dataset not found!")
    st.stop()

# ===============================
# Sidebar Filters
# ===============================
st.sidebar.header("⚙️ Filters")

school_filter = st.sidebar.selectbox("School", ["All"] + list(df["school"].unique()))
sex_filter = st.sidebar.multiselect("Gender", df["sex"].unique(), default=df["sex"].unique())
address_filter = st.sidebar.multiselect("Address", df["address"].unique(), default=df["address"].unique())
guardian_filter = st.sidebar.multiselect("Guardian", df["guardian"].unique(), default=df["guardian"].unique())

age_filter = st.sidebar.slider("Age Range", int(df["age"].min()), int(df["age"].max()), (int(df["age"].min()), int(df["age"].max())))
studytime_filter = st.sidebar.slider("Study Time", int(df["studytime"].min()), int(df["studytime"].max()), (int(df["studytime"].min()), int(df["studytime"].max())))
absences_filter = st.sidebar.slider("Absences", int(df["absences"].min()), int(df["absences"].max()), (int(df["absences"].min()), int(df["absences"].max())))
G1_filter = st.sidebar.slider("G1 Grade Range", int(df["G1"].min()), int(df["G1"].max()), (int(df["G1"].min()), int(df["G1"].max())))
G2_filter = st.sidebar.slider("G2 Grade Range", int(df["G2"].min()), int(df["G2"].max()), (int(df["G2"].min()), int(df["G2"].max())))
G3_filter = st.sidebar.slider("G3 Grade Range", int(df["G3"].min()), int(df["G3"].max()), (int(df["G3"].min()), int(df["G3"].max())))

internet_filter = st.sidebar.radio("Internet Access", ["All", "Yes", "No"])
activities_filter = st.sidebar.radio("Extra-Curricular Activities", ["All", "Yes", "No"])

# ===============================
# Apply Filters
# ===============================
filtered_df = df.copy()

if school_filter != "All":
    filtered_df = filtered_df[filtered_df["school"] == school_filter]

filtered_df = filtered_df[
    filtered_df["sex"].isin(sex_filter) &
    filtered_df["address"].isin(address_filter) &
    filtered_df["guardian"].isin(guardian_filter)
]

filtered_df = filtered_df[
    (filtered_df["age"] >= age_filter[0]) & (filtered_df["age"] <= age_filter[1]) &
    (filtered_df["studytime"] >= studytime_filter[0]) & (filtered_df["studytime"] <= studytime_filter[1]) &
    (filtered_df["absences"] >= absences_filter[0]) & (filtered_df["absences"] <= absences_filter[1]) &
    (filtered_df["G1"] >= G1_filter[0]) & (filtered_df["G1"] <= G1_filter[1]) &
    (filtered_df["G2"] >= G2_filter[0]) & (filtered_df["G2"] <= G2_filter[1]) &
    (filtered_df["G3"] >= G3_filter[0]) & (filtered_df["G3"] <= G3_filter[1])
]

if internet_filter != "All":
    filtered_df = filtered_df[filtered_df["internet"] == ("yes" if internet_filter=="Yes" else "no")]

if activities_filter != "All":
    filtered_df = filtered_df[filtered_df["activities"] == ("yes" if activities_filter=="Yes" else "no")]

# ===============================
# Dataset Preview
# ===============================
st.markdown("<div class='section-header'><h3>📁 Dataset Preview (Filtered)</h3></div>", unsafe_allow_html=True)
st.dataframe(filtered_df, use_container_width=True)

# ===============================
# Descriptive Statistics
# ===============================
st.markdown("<div class='section-header'><h3>📊 Descriptive Statistics</h3></div>", unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.subheader("🔢 Numerical Summary")
    st.dataframe(filtered_df.describe(), use_container_width=True)

with col2:
    st.subheader("❗ Missing Values")
    missing = filtered_df.isnull().sum()
    st.dataframe(missing[missing > 0], use_container_width=True)

# ===============================
# Performance Metrics
# ===============================
st.markdown("<div class='section-header'><h3>🎯 Performance Metrics</h3></div>", unsafe_allow_html=True)

if len(filtered_df) > 0:
    avg_grade = filtered_df["G3"].mean()
    max_grade = filtered_df["G3"].max()
    min_grade = filtered_df["G3"].min()

    c1, c2, c3 = st.columns(3)
    c1.metric("Average Final Grade", round(avg_grade,2))
    c2.metric("Highest Final Grade", max_grade)
    c3.metric("Lowest Final Grade", min_grade)

# ===============================
# Correlation Heatmap
# ===============================
st.markdown("<div class='section-header'><h3>🔥 Correlation Heatmap</h3></div>", unsafe_allow_html=True)

df_encoded = filtered_df.copy()
for col in df_encoded.columns:
    if df_encoded[col].dtype == "object":
        df_encoded[col] = df_encoded[col].astype("category").cat.codes

important_cols = ["studytime","failures","absences","G1","G2","G3"]
important_cols = [col for col in important_cols if col in df_encoded.columns]

if len(filtered_df) > 0:
    fig1, ax1 = plt.subplots(figsize=(10,5))
    sns.heatmap(df_encoded[important_cols].corr(), annot=True, cmap="viridis", ax=ax1)
    st.pyplot(fig1, use_container_width=True)

    st.markdown("""
    <div class='insight-box'>
    🔎 <b>Insight:</b> Previous grades (G1 & G2) strongly influence the final grade (G3).
    </div>
    """, unsafe_allow_html=True)

# ===============================
# Study Time vs Final Grade
# ===============================
st.markdown("<div class='section-header'><h3>📊 Study Time vs Final Grade</h3></div>", unsafe_allow_html=True)

if len(filtered_df) > 0:
    fig2, ax2 = plt.subplots(figsize=(10,5))
    sns.barplot(x="studytime", y="G3", data=filtered_df, estimator="mean", errorbar=None, ax=ax2)
    st.pyplot(fig2, use_container_width=True)

    st.markdown("""
    <div class='insight-box'>
    🔎 <b>Insight:</b> Students who study more hours tend to achieve higher final grades.
    </div>
    """, unsafe_allow_html=True)

# ===============================
# Absences vs Performance
# ===============================
st.markdown("<div class='section-header'><h3>📉 Absences Impact on Performance</h3></div>", unsafe_allow_html=True)

if len(filtered_df) > 0:
    fig3, ax3 = plt.subplots(figsize=(10,5))
    sns.scatterplot(x="absences", y="G3", data=filtered_df, alpha=0.6, ax=ax3)
    st.pyplot(fig3, use_container_width=True)

    st.markdown("""
    <div class='insight-box'>
    🔎 <b>Insight:</b> Higher absences are generally associated with lower academic performance.
    </div>
    """, unsafe_allow_html=True)

# ===============================
# Grade Distribution
# ===============================
st.markdown("<div class='section-header'><h3>📈 Final Grade Distribution</h3></div>", unsafe_allow_html=True)

if len(filtered_df) > 0:
    fig4, ax4 = plt.subplots(figsize=(10,5))
    sns.histplot(filtered_df["G3"], bins=10, kde=True, ax=ax4)
    st.pyplot(fig4, use_container_width=True)

# ===============================
# Failures vs Final Grade
# ===============================
st.markdown("<div class='section-header'><h3>📦 Failures vs Final Grade</h3></div>", unsafe_allow_html=True)

if len(filtered_df) > 0:
    fig5, ax5 = plt.subplots(figsize=(10,5))
    sns.boxplot(x="failures", y="G3", data=filtered_df, ax=ax5)
    st.pyplot(fig5, use_container_width=True)

    st.markdown("""
    <div class='insight-box'>
    🔎 <b>Insight:</b> Students with more past failures tend to score significantly lower in final grades.
    </div>
    """, unsafe_allow_html=True)
