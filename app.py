import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# 1. PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="Netflix Catalog Analytics",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

CSV_PATH = "netflix_titles.csv"

# ============================================================
# 2. POWER BI–STYLE CSS
# ============================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Segoe+UI:wght@400;600;700&family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Segoe UI', 'Inter', sans-serif;
    }

    /* Light corporate canvas */
    .stApp {
        background: #f3f4f6;
    }

    /* Hide default streamlit header/footer */
    header[data-testid="stHeader"] { background: transparent; height: 0; }
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }

    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }

    /* ---------- Top header bar ---------- */
    .pbi-header {
        background: #ffffff;
        border-radius: 8px;
        padding: 16px 24px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        border-left: 5px solid #E50914;
        margin-bottom: 16px;
    }
    .pbi-header .title {
        font-size: 1.4rem;
        font-weight: 700;
        color: #1f2937;
        letter-spacing: -0.3px;
    }
    .pbi-header .title span { color: #E50914; }
    .pbi-header .meta {
        font-size: 0.8rem;
        color: #6b7280;
        font-weight: 500;
    }

    /* ---------- Filter bar ---------- */
    .filter-bar {
        background: #ffffff;
        border-radius: 8px;
        padding: 14px 20px 6px 20px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        margin-bottom: 16px;
    }
    .filter-bar-label {
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        color: #9ca3af;
        margin-bottom: 2px;
    }

    /* ---------- KPI tiles (Power BI style) ---------- */
    [data-testid="stMetric"] {
        background: #ffffff;
        border-radius: 8px;
        padding: 18px 20px 16px 20px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        border-top: 3px solid #E50914;
        transition: box-shadow 0.2s ease;
    }
    [data-testid="stMetric"]:hover {
        box-shadow: 0 4px 14px rgba(0,0,0,0.12);
    }
    [data-testid="stMetricLabel"] {
        color: #6b7280 !important;
        font-size: 0.75rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    [data-testid="stMetricValue"] {
        color: #111827 !important;
        font-weight: 700 !important;
        font-size: 1.8rem !important;
    }
    [data-testid="stMetricDelta"] {
        font-size: 0.8rem !important;
    }

    /* ---------- Chart cards ---------- */
    div[data-testid="stPlotlyChart"] {
        background: #ffffff;
        border-radius: 8px;
        padding: 10px 12px 4px 12px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }

    /* ---------- Section titles ---------- */
    h3 {
        color: #111827 !important;
        font-weight: 700 !important;
        font-size: 1.05rem !important;
        padding-bottom: 6px;
        margin-top: 8px;
        border-bottom: 1px solid #e5e7eb;
    }

    /* ---------- Data table ---------- */
    div[data-testid="stDataFrame"] {
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        background: #ffffff;
    }

    /* ---------- Inputs ---------- */
    .stTextInput input {
        background: #f9fafb !important;
        border: 1px solid #d1d5db !important;
        border-radius: 6px !important;
        color: #111827 !important;
        padding: 8px 14px !important;
        font-size: 0.9rem !important;
    }
    .stTextInput input:focus {
        border-color: #E50914 !important;
        box-shadow: 0 0 0 3px rgba(229,9,20,0.12) !important;
    }

    /* Select / radio / slider labels */
    .stRadio label, .stMultiSelect label, .stSlider label {
        color: #374151 !important;
        font-weight: 600 !important;
        font-size: 0.82rem !important;
    }

    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background: #e5e7eb;
        padding: 4px;
        border-radius: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 6px;
        padding: 8px 20px;
        font-weight: 600;
        font-size: 0.85rem;
        color: #4b5563;
        background: transparent;
    }
    .stTabs [aria-selected="true"] {
        background: #ffffff !important;
        color: #E50914 !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }

    hr { border-color: #e5e7eb; }
</style>
""", unsafe_allow_html=True)

# ============================================================
# 3. DATA LOADING & PREPROCESSING
# ============================================================
@st.cache_data
def load_data(path):
    df = pd.read_csv(path)
    df['date_added'] = pd.to_datetime(df['date_added'].str.strip(), errors='coerce')
    df['year_added'] = df['date_added'].dt.year
    df['release_lag'] = df['year_added'] - df['release_year']
    df['duration_num'] = pd.to_numeric(
        df['duration'].str.extract(r'(\d+)')[0], errors='coerce'
    )
    df['country'] = df['country'].fillna('Unknown')
    df['rating'] = df['rating'].fillna('Not Rated')
    df['listed_in'] = df['listed_in'].fillna('Uncategorized')
    return df

try:
    df = load_data(CSV_PATH)
except FileNotFoundError:
    st.error(f"Could not find `{CSV_PATH}`. Please update `CSV_PATH`.")
    st.stop()

# ============================================================
# 4. HELPERS
# ============================================================
def valid_durations(frame):
    """Return rows with a usable positive duration_num (drops NaN, 0, negatives)."""
    return (
        frame
        .dropna(subset=['duration_num'])
        .loc[lambda d: d['duration_num'] > 0]
    )

# ============================================================
# 5. POWER BI HEADER
# ============================================================
st.markdown("""
<div class="pbi-header">
    <div class="title">🎬 Netflix <span>Catalog Analytics</span></div>
    <div class="meta">Power BI–Style Dashboard &nbsp;|&nbsp; Updated: Live</div>
</div>
""", unsafe_allow_html=True)

# ============================================================
# 6. TOP FILTER BAR (horizontal, Power BI slicer style)
# ============================================================
st.markdown('<div class="filter-bar">', unsafe_allow_html=True)
st.markdown('<div class="filter-bar-label">Filters / Slicers</div>', unsafe_allow_html=True)

f1, f2, f3 = st.columns([1, 1.4, 1.6])

with f1:
    type_options = ["All"] + sorted(df['type'].dropna().unique().tolist())
    selected_type = st.radio("Content Type", type_options, horizontal=True, label_visibility="visible")

with f2:
    min_year, max_year = int(df['release_year'].min()), int(df['release_year'].max())
    year_range = st.slider(
        "Release Year Range",
        min_value=min_year, max_value=max_year,
        value=(2000, max_year)
    )

with f3:
    all_ratings = sorted(df['rating'].unique().tolist())
    selected_ratings = st.multiselect(
        "Maturity Rating",
        options=all_ratings,
        default=all_ratings
    )

st.markdown('</div>', unsafe_allow_html=True)

# Apply filters
filtered_df = df[
    (df['release_year'].between(year_range[0], year_range[1])) &
    (df['rating'].isin(selected_ratings))
]
if selected_type != "All":
    filtered_df = filtered_df[filtered_df['type'] == selected_type]

# ============================================================
# 7. KPI TILES
# ============================================================
total_titles = len(filtered_df)
movie_pct = (len(filtered_df[filtered_df['type'] == 'Movie']) / total_titles * 100) if total_titles else 0

countries_series = filtered_df['country'].str.split(',').explode().str.strip()
countries_series = countries_series[countries_series != 'Unknown']
top_country = countries_series.mode()[0] if not countries_series.empty else "N/A"

avg_lag = filtered_df['release_lag'].dropna().mean()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Titles", f"{total_titles:,}")
k2.metric("Movies Share", f"{movie_pct:.1f}%", f"{100 - movie_pct:.1f}% TV Shows")
k3.metric("Top Producing Country", top_country)
k4.metric("Avg. Release-to-Add Lag", f"{avg_lag:.1f} yrs" if pd.notna(avg_lag) else "N/A")

# ============================================================
# 8. CHART THEME
# ============================================================
CHART_LAYOUT = dict(
    paper_bgcolor='#ffffff',
    plot_bgcolor='#ffffff',
    font=dict(color='#374151', family='Segoe UI, Inter'),
    margin=dict(l=10, r=15, t=35, b=10),
    hoverlabel=dict(bgcolor='#ffffff', font_color='#111827', bordercolor='#e5e7eb'),
    xaxis=dict(gridcolor='#f3f4f6', linecolor='#e5e7eb', zerolinecolor='#e5e7eb'),
    yaxis=dict(gridcolor='#f3f4f6', linecolor='#e5e7eb', zerolinecolor='#e5e7eb'),
    legend=dict(bgcolor='rgba(255,255,255,0.8)', bordercolor='#e5e7eb', borderwidth=1),
)
PBI_RED = '#E50914'
PBI_BLUE = '#118DFF'
PBI_TEAL = '#12239E'
PBI_GRAY = '#605E5C'

def style_fig(fig, height=380):
    fig.update_layout(**CHART_LAYOUT, height=height)
    return fig

# ============================================================
# 9. TABS
# ============================================================
tab1, tab2, tab3 = st.tabs(["📊 Overview", "🌍 Geography & Genres", "🔍 Explorer"])

# ---------------- TAB 1: OVERVIEW ----------------
with tab1:
    c1, c2 = st.columns([1.6, 1])

    with c1:
        st.subheader("Catalog Additions Over Time")
        growth_df = (
            filtered_df.dropna(subset=['year_added'])
            .groupby(['year_added', 'type']).size().reset_index(name='count')
        )
        if growth_df.empty:
            st.info("No titles with a valid 'date_added' for the current filters.")
        else:
            fig_growth = px.area(
                growth_df, x='year_added', y='count', color='type',
                color_discrete_map={'Movie': PBI_RED, 'TV Show': PBI_BLUE},
                labels={'year_added': 'Year Added', 'count': 'Titles', 'type': 'Type'}
            )
            fig_growth.update_traces(line=dict(width=2.5))
            st.plotly_chart(style_fig(fig_growth), use_container_width=True)

    with c2:
        st.subheader("Maturity Rating Mix")
        rating_df = filtered_df['rating'].value_counts().reset_index()
        rating_df.columns = ['Rating', 'Count']
        if rating_df.empty:
            st.info("No rating data for the current filters.")
        else:
            fig_rating = px.pie(
                rating_df, names='Rating', values='Count', hole=0.5,
                color_discrete_sequence=px.colors.sequential.RdBu
            )
            fig_rating.update_traces(
                textinfo='percent', textposition='inside',
                marker=dict(line=dict(color='#ffffff', width=2))
            )
            st.plotly_chart(style_fig(fig_rating), use_container_width=True)

    st.subheader("Duration Distribution")
    if selected_type == "TV Show":
        dur_df = valid_durations(filtered_df[filtered_df['type'] == 'TV Show'])
        if dur_df.empty:
            st.info("No TV shows with valid season data for the current filters.")
        else:
            fig_dur = px.histogram(
                dur_df, x='duration_num', nbins=15,
                labels={'duration_num': 'Seasons'},
                color_discrete_sequence=[PBI_BLUE]
            )
            st.plotly_chart(style_fig(fig_dur, height=340), use_container_width=True)
    else:
        dur_df = valid_durations(filtered_df[filtered_df['type'] == 'Movie'])
        if dur_df.empty:
            st.info("No movies with valid runtime data for the current filters.")
        else:
            fig_dur = px.histogram(
                dur_df, x='duration_num', nbins=30,
                labels={'duration_num': 'Runtime (minutes)'},
                color_discrete_sequence=[PBI_RED]
            )
            st.plotly_chart(style_fig(fig_dur, height=340), use_container_width=True)

# ---------------- TAB 2: GEOGRAPHY & GENRES ----------------
with tab2:
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Top 10 Content-Producing Countries")
        top_countries_df = countries_series.value_counts().head(10).reset_index()
        top_countries_df.columns = ['Country', 'Count']
        if top_countries_df.empty:
            st.info("No country data for the current filters.")
        else:
            fig_countries = px.bar(
                top_countries_df.sort_values('Count'),
                x='Count', y='Country', orientation='h',
                color_discrete_sequence=[PBI_RED]
            )
            fig_countries.update_traces(marker_line_width=0)
            st.plotly_chart(style_fig(fig_countries), use_container_width=True)

    with c2:
        st.subheader("Top 10 Genres")
        genres_series = filtered_df['listed_in'].str.split(',').explode().str.strip()
        top_genres_df = genres_series.value_counts().head(10).reset_index()
        top_genres_df.columns = ['Genre', 'Count']
        if top_genres_df.empty:
            st.info("No genre data for the current filters.")
        else:
            fig_genres = px.bar(
                top_genres_df.sort_values('Count'),
                x='Count', y='Genre', orientation='h',
                color_discrete_sequence=[PBI_BLUE]
            )
            fig_genres.update_traces(marker_line_width=0)
            st.plotly_chart(style_fig(fig_genres), use_container_width=True)

    st.subheader("Release Year vs. Year Added (Scatter)")
    scatter_df = (
        filtered_df
        .dropna(subset=['year_added', 'release_year', 'duration_num'])
        .loc[lambda d: d['duration_num'] > 0]
        .copy()
    )
    if scatter_df.empty:
        st.info("No titles with valid duration data for the current filters.")
    else:
        fig_scatter = px.scatter(
            scatter_df, x='release_year', y='year_added',
            color='type', size='duration_num',
            size_max=18,
            color_discrete_map={'Movie': PBI_RED, 'TV Show': PBI_BLUE},
            opacity=0.55,
            labels={'release_year': 'Release Year', 'year_added': 'Year Added'}
        )
        fig_scatter.update_traces(marker=dict(line=dict(width=0)))
        st.plotly_chart(style_fig(fig_scatter, height=360), use_container_width=True)

# ---------------- TAB 3: EXPLORER ----------------
with tab3:
    st.subheader("Search Catalog & Talent")
    search_query = st.text_input(
        "Search",
        placeholder="Search by title, director, or cast (e.g., Shah Rukh Khan, Scorsese)",
        label_visibility="collapsed"
    )

    explorer_df = filtered_df[
        ['title', 'type', 'release_year', 'country', 'rating', 'duration', 'director', 'cast']
    ]
    if search_query:
        mask = (
            explorer_df['title'].str.contains(search_query, case=False, na=False) |
            explorer_df['director'].str.contains(search_query, case=False, na=False) |
            explorer_df['cast'].str.contains(search_query, case=False, na=False)
        )
        explorer_df = explorer_df[mask]

    st.caption(f"Showing **{len(explorer_df):,}** titles")
    st.dataframe(explorer_df, use_container_width=True, height=520)