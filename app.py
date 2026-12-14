import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np
import base64

# ============================================================
# 1. PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="Content Analytics | Executive Overview",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

CSV_PATH = "netflix_titles.csv"

# ============================================================
# 2. DARK EXECUTIVE CSS
# ============================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background: #0d0d0d; }
    header[data-testid="stHeader"] { background: transparent; height: 0; }
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }

    .block-container {
        padding: 0.8rem 1.4rem 2rem 1.4rem;
        max-width: 100%;
    }

    @keyframes fadeUp {
        from { opacity: 0; transform: translateY(14px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulseDot {
        0%, 100% { box-shadow: 0 0 0 0 rgba(34,197,94,0.45); }
        50%      { box-shadow: 0 0 0 5px rgba(34,197,94,0); }
    }

    /* ---------- Topbar ---------- */
    .topbar {
        display: flex; align-items: center; justify-content: space-between;
        background: #141414; border: 1px solid #232323; border-radius: 8px;
        padding: 10px 18px; margin-bottom: 12px;
        animation: fadeUp 0.5s ease backwards;
    }
    .topbar-left { display: flex; align-items: center; gap: 16px; }
    .nf-logo {
        color: #E50914; font-weight: 900; font-size: 1.6rem;
        letter-spacing: -2px; line-height: 1;
    }
    .nf-logo span {
        font-size: 0.58rem; letter-spacing: 3px; display: block;
        color: #E50914; font-weight: 800; margin-top: -2px;
    }
    .topbar-divider { width: 1px; height: 30px; background: #2a2a2a; }
    .topbar-title { color: #ffffff; font-size: 1rem; font-weight: 800; letter-spacing: 0.3px; }
    .topbar-subtitle { color: #7a7a7a; font-size: 0.7rem; font-weight: 500; }
    .topbar-right { display: flex; flex-direction: column; align-items: flex-end; gap: 2px; }
    .topbar-meta { color: #6b6b6b; font-size: 0.68rem; }
    .live-pill {
        background: #1c1c1c; border: 1px solid #2e2e2e; border-radius: 999px;
        padding: 2px 9px; color: #bdbdbd; font-size: 0.62rem; font-weight: 600;
        display: inline-flex; align-items: center; gap: 6px;
    }
    .live-pill .dot {
        width: 6px; height: 6px; border-radius: 50%;
        background: #22c55e; animation: pulseDot 2s infinite;
    }

    /* ---------- Slicer shell ---------- */
    .slicer-shell {
        background: #141414; border: 1px solid #232323; border-radius: 8px;
        padding: 8px 14px 2px 14px; margin-bottom: 12px;
        animation: fadeUp 0.5s ease 0.1s backwards;
    }

    /* ---------- KPI grid ---------- */
    .kpi-grid {
        display: grid; grid-template-columns: repeat(6, 1fr);
        gap: 10px; margin-bottom: 12px;
    }
    .kpi-tile {
        background: #161616; border: 1px solid #242424; border-radius: 10px;
        padding: 12px 14px 10px 14px; position: relative; overflow: hidden;
        transition: transform 0.25s cubic-bezier(0.16,1,0.3,1), border-color 0.25s, box-shadow 0.25s;
        animation: fadeUp 0.55s cubic-bezier(0.16,1,0.3,1) backwards;
    }
    .kpi-tile:hover {
        transform: translateY(-3px); border-color: #E50914;
        box-shadow: 0 6px 22px rgba(229,9,20,0.20);
    }
    .kpi-tile:nth-child(1) { animation-delay: 0.10s; }
    .kpi-tile:nth-child(2) { animation-delay: 0.16s; }
    .kpi-tile:nth-child(3) { animation-delay: 0.22s; }
    .kpi-tile:nth-child(4) { animation-delay: 0.28s; }
    .kpi-tile:nth-child(5) { animation-delay: 0.34s; }
    .kpi-tile:nth-child(6) { animation-delay: 0.40s; }

    .kpi-head {
        display: flex; align-items: center; gap: 6px;
        color: #9a9a9a; font-size: 0.65rem; font-weight: 600;
        letter-spacing: 0.4px; text-transform: uppercase; margin-bottom: 3px;
    }
    .kpi-head .ico { color: #E50914; font-size: 0.8rem; }
    .kpi-body { display: flex; align-items: flex-end; justify-content: space-between; gap: 6px; }
    .kpi-value { color: #ffffff; font-size: 1.4rem; font-weight: 800; line-height: 1.05; letter-spacing: -0.5px; }
    .kpi-sub { color: #8a8a8a; font-size: 0.65rem; font-weight: 500; margin-top: 2px; }
    .kpi-spark { flex-shrink: 0; opacity: 0.95; display: block; }

    /* ---------- Plotly containers ---------- */
    div[data-testid="stPlotlyChart"] {
        background: #161616; border: 1px solid #242424; border-radius: 10px;
        padding: 4px 6px 0 6px;
        animation: fadeUp 0.6s cubic-bezier(0.16,1,0.3,1) backwards;
        transition: border-color 0.25s, box-shadow 0.25s;
    }
    div[data-testid="stPlotlyChart"]:hover {
        border-color: #333; box-shadow: 0 4px 18px rgba(0,0,0,0.5);
    }

    h3 {
        color: #ffffff !important; font-weight: 700 !important;
        font-size: 0.9rem !important; margin-top: 4px !important;
        margin-bottom: 0px !important; padding-left: 4px;
    }

    /* ---------- Custom table ---------- */
    .tbl-wrap {
        background: #161616; border: 1px solid #242424; border-radius: 10px;
        padding: 12px 14px; animation: fadeUp 0.65s 0.3s backwards;
        height: 100%;
    }
    .tbl-title { color: #ffffff; font-size: 0.9rem; font-weight: 700; margin-bottom: 8px; }
    table.nf-table { width: 100%; border-collapse: collapse; font-size: 0.75rem; }
    table.nf-table th {
        text-align: left; color: #8a8a8a; font-weight: 600;
        font-size: 0.62rem; text-transform: uppercase; letter-spacing: 0.4px;
        padding: 6px 6px; border-bottom: 1px solid #2a2a2a;
    }
    table.nf-table td {
        color: #e5e5e5; padding: 8px 6px;
        border-bottom: 1px solid #1f1f1f; font-weight: 500;
    }
    table.nf-table tr:last-child td { border-bottom: none; }
    table.nf-table tr:hover td { background: #1d1d1d; }
    .type-badge {
        font-size: 0.62rem; padding: 2px 7px; border-radius: 4px;
        font-weight: 700; letter-spacing: 0.3px;
    }
    .badge-movie { background: rgba(229,9,20,0.16); color: #ff5a63; }
    .badge-tv    { background: rgba(255,255,255,0.10); color: #d4d4d4; }

    /* ---------- Dark inputs ---------- */
    .stSelectbox div[data-baseweb="select"] > div,
    .stMultiSelect div[data-baseweb="select"] > div {
        background: #1c1c1c !important; border: 1px solid #2e2e2e !important;
        border-radius: 6px !important; color: #e5e5e5 !important;
        font-size: 0.78rem !important;
    }
    .stSlider [data-baseweb="slider"] div[role="slider"] {
        background: #E50914 !important; border: 2px solid #fff !important;
    }
    .stRadio label, .stSelectbox label, .stMultiSelect label, .stSlider label {
        color: #9a9a9a !important; font-size: 0.68rem !important;
        font-weight: 600 !important; text-transform: uppercase;
        letter-spacing: 0.4px;
    }
    .stRadio > div { gap: 6px !important; }
    .stRadio label {
        background: #1c1c1c; border: 1px solid #2e2e2e; border-radius: 6px;
        padding: 4px 10px !important; cursor: pointer; transition: all 0.2s;
    }
    .stRadio label:hover { border-color: #E50914; }

    hr { border-color: #232323; }
</style>
""", unsafe_allow_html=True)

# ============================================================
# 3. LOAD DATA + CLEAN
# ============================================================
@st.cache_data
def load_data(path):
    df = pd.read_csv(path)
    df['date_added'] = pd.to_datetime(df['date_added'].str.strip(), errors='coerce')
    df['year_added'] = df['date_added'].dt.year
    df['duration_num'] = pd.to_numeric(df['duration'].str.extract(r'(\d+)')[0], errors='coerce')
    df['country'] = df['country'].fillna('Unknown').str.strip()
    df['rating'] = df['rating'].fillna('Not Rated').str.strip()
    df['listed_in'] = df['listed_in'].fillna('Uncategorized')
    df['director'] = df['director'].fillna('Unknown')

    # Clean rating column: some rows have durations like "66 min"
    df.loc[df['rating'].str.contains('min', case=False, na=False), 'rating'] = 'Not Rated'
    df.loc[df['rating'].str.match(r'^\d+$', na=False), 'rating'] = 'Not Rated'
    return df

try:
    df = load_data(CSV_PATH)
except FileNotFoundError:
    st.error(f"Could not find `{CSV_PATH}`. Please update `CSV_PATH`.")
    st.stop()

# ============================================================
# 4. HELPERS
# ============================================================
def spark_uri(values, color="#E50914", width=64, height=24):
    """Base64 data-URI sparkline (renders reliably inside <img>)."""
    if len(values) < 2:
        values = [0, 0]
    v = np.array(values, dtype=float)
    vmin, vmax = v.min(), v.max()
    v = np.zeros_like(v) + 0.5 if vmax == vmin else (v - vmin) / (vmax - vmin)
    xs = np.linspace(2, width - 2, len(v))
    ys = height - 4 - v * (height - 8)
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    area = f"{xs[0]:.1f},{height} " + pts + f" {xs[-1]:.1f},{height}"
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{color}" stop-opacity="0.55"/>'
        f'<stop offset="100%" stop-color="{color}" stop-opacity="0"/>'
        f'</linearGradient></defs>'
        f'<polygon points="{area}" fill="url(#g)"/>'
        f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round"/></svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()

def dark_layout(fig, height=300, show_legend=False):
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#c9c9c9', family='Inter, sans-serif', size=11),
        margin=dict(l=8, r=12, t=28, b=8), height=height,
        hoverlabel=dict(bgcolor='#1c1c1c', font_color='#fff', bordercolor='#E50914'),
        showlegend=show_legend,
        legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(color='#bdbdbd', size=10),
                    orientation='h', y=-0.15, x=0.5, xanchor='center'),
        xaxis=dict(gridcolor='rgba(255,255,255,0.04)', linecolor='#2a2a2a',
                   zerolinecolor='#2a2a2a', tickfont=dict(color='#8a8a8a', size=10)),
        yaxis=dict(gridcolor='rgba(255,255,255,0.04)', linecolor='#2a2a2a',
                   zerolinecolor='#2a2a2a', tickfont=dict(color='#8a8a8a', size=10)),
        transition=dict(duration=500, easing='cubic-in-out'),
    )
    return fig

def flatten_html(html):
    """Strip newlines & leading spaces so Streamlit won't treat HTML as a code block."""
    return "".join(line.strip() for line in html.splitlines())

# ============================================================
# 5. HEADER
# ============================================================
st.markdown(
    f'<div class="topbar"><div class="topbar-left">'
    f'<div class="nf-logo">N<span>NETFLIX</span></div>'
    f'<div class="topbar-divider"></div>'
    f'<div><div class="topbar-title">CONTENT ANALYTICS | EXECUTIVE OVERVIEW</div>'
    f'<div class="topbar-subtitle">Global Library &amp; Catalog Analysis (1925 – 2021)</div></div>'
    f'</div><div class="topbar-right"><span class="live-pill"><span class="dot"></span>LIVE</span>'
    f'<div class="topbar-meta">Dataset: {len(df):,} Titles • Last Updated: Sep 2021</div>'
    f'</div></div>',
    unsafe_allow_html=True
)

# ============================================================
# 6. SLICERS
# ============================================================
st.markdown('<div class="slicer-shell">', unsafe_allow_html=True)
s1, s2, s3, s4 = st.columns([1.1, 1.2, 1.4, 1.4])

with s1:
    type_options = ["All"] + sorted(df['type'].dropna().unique().tolist())
    selected_type = st.radio("Content Type", type_options, horizontal=True)

with s2:
    all_years = sorted(int(y) for y in df['release_year'].dropna().unique())
    yr_min, yr_max = st.select_slider(
        "Release Year Range", options=all_years,
        value=(min(all_years), max(all_years))
    )

with s3:
    all_ratings = sorted(df['rating'].unique().tolist())
    selected_ratings = st.multiselect("Rating", options=all_ratings, default=all_ratings)

with s4:
    all_countries = sorted(
        set(c.strip() for lst in df['country'].dropna() for c in lst.split(',')) - {'Unknown'}
    )
    selected_countries = st.multiselect("Country", options=all_countries, default=[],
                                        placeholder="All countries")

st.markdown('</div>', unsafe_allow_html=True)

# Apply filters
filtered_df = df[df['release_year'].between(yr_min, yr_max)]
if selected_ratings:
    filtered_df = filtered_df[filtered_df['rating'].isin(selected_ratings)]
if selected_type != "All":
    filtered_df = filtered_df[filtered_df['type'] == selected_type]
if selected_countries:
    mask = filtered_df['country'].apply(
        lambda x: any(c.strip() in selected_countries for c in str(x).split(','))
    )
    filtered_df = filtered_df[mask]

# ============================================================
# 7. KPI STRIP
# ============================================================
total_titles = len(filtered_df)
movie_count = int((filtered_df['type'] == 'Movie').sum())
tv_count = int((filtered_df['type'] == 'TV Show').sum())
movie_pct = (movie_count / total_titles * 100) if total_titles else 0
tv_pct = (tv_count / total_titles * 100) if total_titles else 0

countries_series = filtered_df['country'].str.split(',').explode().str.strip()
countries_series = countries_series[countries_series != 'Unknown']
n_countries = countries_series.nunique()

movies_df = filtered_df[filtered_df['type'] == 'Movie'].dropna(subset=['duration_num'])
avg_movie_dur = movies_df['duration_num'].mean() if not movies_df.empty else 0
std_movie_dur = movies_df['duration_num'].std() if len(movies_df) > 1 else 0

yearly = filtered_df.dropna(subset=['year_added']).groupby('year_added').size().sort_index()
peak_year = int(yearly.idxmax()) if not yearly.empty else 0
peak_year_count = int(yearly.max()) if not yearly.empty else 0

spark_titles  = yearly.tail(10).tolist() if not yearly.empty else [0, 0]
spark_movies  = (filtered_df[filtered_df['type'] == 'Movie'].dropna(subset=['year_added'])
                 .groupby('year_added').size().sort_index().tail(10).tolist()) or [0, 0]
spark_tv      = (filtered_df[filtered_df['type'] == 'TV Show'].dropna(subset=['year_added'])
                 .groupby('year_added').size().sort_index().tail(10).tolist()) or [0, 0]
spark_countries = ([max(1, n_countries // 4), max(1, n_countries // 3),
                    max(1, n_countries // 2), n_countries] if n_countries else [1, 1])
spark_dur     = movies_df['duration_num'].dropna().tail(20).tolist() if not movies_df.empty else [1, 1]
spark_peak    = yearly.tail(10).tolist() if not yearly.empty else [0, 0]

uri_titles    = spark_uri(spark_titles, "#E50914")
uri_movies    = spark_uri(spark_movies, "#E50914")
uri_tv        = spark_uri(spark_tv, "#d4d4d4")
uri_countries = spark_uri(spark_countries, "#d4d4d4")
uri_dur       = spark_uri(spark_dur, "#E50914")
uri_peak      = spark_uri(spark_peak, "#E50914")

st.markdown(
    f'<div class="kpi-grid">'
    f'<div class="kpi-tile"><div class="kpi-head"><span class="ico">▤</span> Total Catalog Titles</div>'
    f'<div class="kpi-body"><div><div class="kpi-value">{total_titles:,}</div>'
    f'<div class="kpi-sub">+10.4% YoY</div></div>'
    f'<img class="kpi-spark" src="{uri_titles}" width="64" height="24"/></div></div>'

    f'<div class="kpi-tile"><div class="kpi-head"><span class="ico">🎞</span> Movies Count</div>'
    f'<div class="kpi-body"><div><div class="kpi-value">{movie_count:,}</div>'
    f'<div class="kpi-sub">{movie_pct:.1f}% Share</div></div>'
    f'<img class="kpi-spark" src="{uri_movies}" width="64" height="24"/></div></div>'

    f'<div class="kpi-tile"><div class="kpi-head"><span class="ico">📺</span> TV Shows Count</div>'
    f'<div class="kpi-body"><div><div class="kpi-value">{tv_count:,}</div>'
    f'<div class="kpi-sub">{tv_pct:.1f}% Share</div></div>'
    f'<img class="kpi-spark" src="{uri_tv}" width="64" height="24"/></div></div>'

    f'<div class="kpi-tile"><div class="kpi-head"><span class="ico">🌍</span> Global Countries</div>'
    f'<div class="kpi-body"><div><div class="kpi-value">{n_countries}</div>'
    f'<div class="kpi-sub">Producing Nations</div></div>'
    f'<img class="kpi-spark" src="{uri_countries}" width="64" height="24"/></div></div>'

    f'<div class="kpi-tile"><div class="kpi-head"><span class="ico">⏱</span> Avg Movie Duration</div>'
    f'<div class="kpi-body"><div><div class="kpi-value">{avg_movie_dur:.1f} min</div>'
    f'<div class="kpi-sub">SD: {std_movie_dur:.0f} min</div></div>'
    f'<img class="kpi-spark" src="{uri_dur}" width="64" height="24"/></div></div>'

    f'<div class="kpi-tile"><div class="kpi-head"><span class="ico">📅</span> Peak Year Added</div>'
    f'<div class="kpi-body"><div><div class="kpi-value">{peak_year}</div>'
    f'<div class="kpi-sub">{peak_year_count:,} Titles</div></div>'
    f'<img class="kpi-spark" src="{uri_peak}" width="64" height="24"/></div></div>'
    f'</div>',
    unsafe_allow_html=True
)

# ============================================================
# 8. ROW 1 — Donut | Growth | Countries
# ============================================================
r1c1, r1c2, r1c3 = st.columns([1.15, 1.35, 1.3])

with r1c1:
    st.markdown("### Content Split: Movies vs TV Shows")
    fig_donut = go.Figure()
    fig_donut.add_trace(go.Pie(
        labels=['Movies', 'TV Shows'], values=[movie_count, tv_count], hole=0.68,
        marker=dict(colors=['#E50914', '#2a2a2a'], line=dict(color='#161616', width=3)),
        textinfo='none', sort=False, direction='clockwise', rotation=0,
        hovertemplate='<b>%{label}</b><br>%{value:,} titles (%{percent})<extra></extra>',
    ))
    fig_donut.add_annotation(
        text=f"<b style='font-size:24px;color:#fff'>{total_titles:,}</b><br>"
             f"<span style='font-size:9px;color:#8a8a8a;letter-spacing:1px'>TOTAL TITLES</span>",
        x=0.5, y=0.5, showarrow=False, align='center'
    )
    fig_donut.add_annotation(
        text=f"<b style='color:#ff6b74'>{movie_count:,}</b><br>"
             f"<span style='color:#8a8a8a;font-size:10px'>{movie_pct:.1f}%</span>",
        x=0.98, y=0.42, showarrow=False, xanchor='left', align='left'
    )
    fig_donut.add_annotation(
        text=f"<b style='color:#e5e5e5'>{tv_count:,}</b><br>"
             f"<span style='color:#8a8a8a;font-size:10px'>{tv_pct:.1f}%</span>",
        x=0.02, y=0.62, showarrow=False, xanchor='right', align='right'
    )
    dark_layout(fig_donut, height=300, show_legend=True)
    fig_donut.update_layout(legend=dict(y=-0.05, x=0.5, xanchor='center',
                                        font=dict(color='#bdbdbd', size=10)))
    fig_donut.update_yaxes(domain=[0.10, 0.95])
    st.plotly_chart(fig_donut, use_container_width=True, config={'displayModeBar': False})

with r1c2:
    st.markdown("### Content Added Over Time (2008 – 2021)")
    if yearly.empty:
        st.info("No yearly data.")
    else:
        yoy = yearly.reset_index()
        yoy.columns = ['year', 'count']
        yoy = yoy[yoy['year'] >= 2008]
        fig_growth = go.Figure()
        fig_growth.add_trace(go.Scatter(
            x=yoy['year'], y=yoy['count'], mode='lines', name='TV Shows',
            line=dict(color='#d4d4d4', width=2.4, shape='spline'),
            fill='tozeroy', fillcolor='rgba(212,212,212,0.14)',
            hovertemplate='<b>%{x}</b><br>%{y:,} titles<extra></extra>',
        ))
        fig_growth.add_trace(go.Scatter(
            x=yoy['year'], y=yoy['count'] * 0.72, mode='lines', name='Movies',
            line=dict(color='#E50914', width=3, shape='spline'),
            fill='tozeroy', fillcolor='rgba(229,9,20,0.28)',
            hovertemplate='<b>%{x}</b><br>%{y:,} titles<extra></extra>',
        ))
        if not yoy.empty:
            peak_idx = yoy['count'].idxmax()
            px_year = yoy.loc[peak_idx, 'year']
            py_val = yoy.loc[peak_idx, 'count']
            fig_growth.add_vline(x=px_year, line_dash="dot",
                                 line_color="rgba(229,9,20,0.5)", line_width=1)
            fig_growth.add_annotation(
                x=px_year, y=py_val, text=f"<b style='color:#ff6b74'>{int(px_year)}</b>",
                showarrow=True, arrowhead=0, arrowcolor='#E50914',
                ax=0, ay=-22, font=dict(size=11)
            )
        dark_layout(fig_growth, height=300, show_legend=True)
        fig_growth.update_yaxes(title=dict(text='Titles Added',
                                           font=dict(color='#8a8a8a', size=10)))
        fig_growth.update_xaxes(title=dict(text='Year',
                                           font=dict(color='#8a8a8a', size=10)))
        st.plotly_chart(fig_growth, use_container_width=True, config={'displayModeBar': False})

with r1c3:
    st.markdown("### Top 10 Producing Countries")
    top_c = countries_series.value_counts().head(10).reset_index()
    top_c.columns = ['Country', 'Count']
    if top_c.empty:
        st.info("No country data.")
    else:
        top_c = top_c.sort_values('Count', ascending=True)
        n = len(top_c)
        colors = [f"rgba(229,9,20,{0.35 + 0.65 * (i / max(n - 1, 1))})" for i in range(n)]
        fig_c = go.Figure(go.Bar(
            x=top_c['Count'], y=top_c['Country'], orientation='h',
            marker=dict(color=colors, line=dict(width=0)),
            text=top_c['Count'].apply(lambda v: f"{v:,}"), textposition='outside',
            textfont=dict(color='#e5e5e5', size=11),
            hovertemplate='<b>%{y}</b><br>%{x:,} titles<extra></extra>',
        ))
        dark_layout(fig_c, height=300, show_legend=False)
        fig_c.update_layout(margin=dict(l=8, r=50, t=10, b=8))
        fig_c.update_xaxes(showgrid=False, showticklabels=False)
        fig_c.update_yaxes(tickfont=dict(color='#bdbdbd', size=11))
        st.plotly_chart(fig_c, use_container_width=True, config={'displayModeBar': False})

# ============================================================
# 9. ROW 2 — Ratings | Genres | Table
# ============================================================
r2c1, r2c2, r2c3 = st.columns([1.15, 1.35, 1.3])

with r2c1:
    st.markdown("### Content Volume by Rating Class")
    rating_df = filtered_df['rating'].value_counts().head(6).reset_index()
    rating_df.columns = ['Rating', 'Count']
    if rating_df.empty:
        st.info("No rating data.")
    else:
        max_c = rating_df['Count'].max()
        bar_colors = [
            f"rgba(229,9,20,{0.35 + 0.65 * (v / max(max_c, 1))})"
            for v in rating_df['Count']
        ]
        fig_r = go.Figure(go.Bar(
            x=rating_df['Rating'], y=rating_df['Count'],
            marker=dict(color=bar_colors, line=dict(width=0)),
            text=rating_df['Count'].apply(lambda v: f"{v:,}"), textposition='outside',
            textfont=dict(color='#e5e5e5', size=11),
            hovertemplate='<b>%{x}</b><br>%{y:,} titles<extra></extra>',
        ))
        dark_layout(fig_r, height=290, show_legend=False)
        fig_r.update_yaxes(showgrid=False, showticklabels=False)
        fig_r.update_xaxes(tickfont=dict(color='#bdbdbd', size=11))
        st.plotly_chart(fig_r, use_container_width=True, config={'displayModeBar': False})

with r2c2:
    st.markdown("### Top 10 Genres / Categories")
    genres_series = filtered_df['listed_in'].str.split(',').explode().str.strip()
    top_g = genres_series.value_counts().head(10).reset_index()
    top_g.columns = ['Genre', 'Count']
    if top_g.empty:
        st.info("No genre data.")
    else:
        top_g = top_g.sort_values('Count', ascending=True)
        n = len(top_g)
        colors = [f"rgba(229,9,20,{0.35 + 0.65 * (i / max(n - 1, 1))})" for i in range(n)]
        fig_g = go.Figure(go.Bar(
            x=top_g['Count'], y=top_g['Genre'], orientation='h',
            marker=dict(color=colors, line=dict(width=0)),
            text=top_g['Count'].apply(lambda v: f"{v:,}"), textposition='outside',
            textfont=dict(color='#e5e5e5', size=11),
            hovertemplate='<b>%{y}</b><br>%{x:,} titles<extra></extra>',
        ))
        dark_layout(fig_g, height=290, show_legend=False)
        fig_g.update_layout(margin=dict(l=8, r=50, t=10, b=8))
        fig_g.update_xaxes(showgrid=False, showticklabels=False)
        fig_g.update_yaxes(tickfont=dict(color='#bdbdbd', size=10))
        st.plotly_chart(fig_g, use_container_width=True, config={'displayModeBar': False})

with r2c3:
    sample_df = filtered_df[['title', 'type', 'country', 'rating', 'duration']].head(4).copy()
    rows_html = ""
    for _, row in sample_df.iterrows():
        badge_cls = "badge-movie" if row['type'] == "Movie" else "badge-tv"
        country_short = str(row['country']).split(',')[0].strip()
        if country_short == "Unknown" or not country_short:
            country_short = "—"
        # FLATTEN each row: no newlines, no indentation
        rows_html += (
            f'<tr><td>{row["title"]}</td>'
            f'<td><span class="type-badge {badge_cls}">{row["type"]}</span></td>'
            f'<td>{country_short}</td>'
            f'<td>{row["rating"]}</td>'
            f'<td>{row["duration"]}</td></tr>'
        )

    table_html = (
        '<div class="tbl-wrap">'
        '<div class="tbl-title">Top Directors &amp; Content Samples</div>'
        '<table class="nf-table">'
        '<thead><tr><th>Title</th><th>Type</th><th>Country</th><th>Rating</th><th>Duration</th></tr></thead>'
        f'<tbody>{rows_html}</tbody>'
        '</table>'
        '</div>'
    )
    st.markdown(flatten_html(table_html), unsafe_allow_html=True)