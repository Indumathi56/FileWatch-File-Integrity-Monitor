import html as H
import re
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

LOG_FILE = "filewatch.log"
PLOT_CFG = {"displayModeBar": False}

st.set_page_config(
    page_title="FileWatch | Security Center",
    page_icon="🔐",
    layout="wide",
)

TYPE_COLORS = {"ADDED": "#2dd4bf", "MODIFIED": "#f59e0b", "DELETED": "#ef4444", "CHANGE": "#64748b"}
TYPE_ICONS = {"ADDED": "+", "MODIFIED": "✎", "DELETED": "✕", "CHANGE": "◆"}
SEVERITY = {
    "DELETED": ("Critical", "crit"),
    "MODIFIED": ("High", "high"),
    "CHANGE": ("Medium", "med"),
    "ADDED": ("Low", "low"),
}
RANGES = {
    "Last Hour": timedelta(hours=1),
    "Last 24 Hours": timedelta(hours=24),
    "Last 7 Days": timedelta(days=7),
    "All Time": None,
}

# ---------- DESIGN ----------
CSS = """
<style>
:root{--line:rgba(45,212,191,.16);--teal:#2dd4bf;--text:#e6f7f5;--muted:#7c93a0;}
.stApp{background:
  radial-gradient(900px 520px at 88% -8%,rgba(20,184,166,.30),transparent 62%),
  radial-gradient(900px 600px at -5% 108%,rgba(13,148,136,.24),transparent 60%),#04090c;color:var(--text);}
header[data-testid="stHeader"]{background:transparent;}
#MainMenu,footer{visibility:hidden;}
[data-testid="stAppDeployButton"],.stDeployButton{display:none !important;}
.block-container{padding:1.3rem 2rem 2rem;max-width:1600px;}
[data-testid="stCaptionContainer"]{color:var(--muted);}
section[data-testid="stSidebar"]{background:#060d10;border-right:1px solid var(--line);}

/* cards (st.container(key="card_...")) */
div[class*="st-key-card_"]{background:linear-gradient(180deg,rgba(13,28,32,.92),rgba(7,15,18,.96));
  border:1px solid var(--line);border-radius:14px;padding:16px 18px;gap:.5rem;
  box-shadow:0 8px 30px rgba(0,0,0,.35),inset 0 1px 0 rgba(255,255,255,.03);}

/* inputs + buttons */
[data-testid="stSelectbox"] [data-baseweb="select"] *,[data-testid="stMultiSelect"] [data-baseweb="select"] *,
[data-testid="stTextInput"] [data-baseweb="input"] *,[data-testid="stTextInput"] [data-baseweb="base-input"] *{
  background-color:#0b161a !important;color:#e6f7f5 !important;-webkit-text-fill-color:#e6f7f5;}
[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stMultiSelect"] [data-baseweb="select"]>div,
[data-testid="stTextInput"] [data-baseweb="input"]{border:1px solid rgba(45,212,191,.25) !important;border-radius:9px !important;}
[data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="tag"],
[data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="tag"] *{background-color:rgba(45,212,191,.22) !important;}
[data-testid="stSelectbox"] svg,[data-testid="stMultiSelect"] svg{fill:#94a3b8 !important;}
input::placeholder{color:#7c93a0 !important;-webkit-text-fill-color:#7c93a0 !important;opacity:1;}
[data-baseweb="popover"] ul,[data-baseweb="popover"] li,[data-baseweb="menu"]{background-color:#0b161a !important;color:#e6f7f5 !important;}
[data-baseweb="popover"] li:hover{background-color:rgba(45,212,191,.15) !important;}
div.stButton>button,div.stDownloadButton>button{width:100%;color:#d9fffa;border-radius:9px;padding:8px 14px;
  border:1px solid rgba(45,212,191,.35);background:linear-gradient(180deg,rgba(45,212,191,.22),rgba(45,212,191,.07));}
div.stButton>button:hover,div.stDownloadButton>button:hover{border-color:var(--teal);color:#fff;}

/* sidebar nav */
section[data-testid="stSidebar"] div[role="radiogroup"]{gap:6px;}
section[data-testid="stSidebar"] label[data-baseweb="radio"]{padding:10px 12px;border-radius:10px;border:1px solid transparent;}
section[data-testid="stSidebar"] label[data-baseweb="radio"]>div:not(:has([data-testid="stMarkdownContainer"])){display:none !important;}
section[data-testid="stSidebar"] h1,section[data-testid="stSidebar"] h2,section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
section[data-testid="stSidebar"] label *{color:#e6f7f5 !important;}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{color:#7c93a0 !important;}
section[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked){background:rgba(45,212,191,.14);border-color:rgba(45,212,191,.35);}

/* brand + titles */
.brand{display:flex;align-items:center;gap:12px;height:40px;}
.logo{display:grid;grid-template-columns:repeat(3,9px);gap:3px;}
.logo i{width:9px;height:9px;background:var(--teal);border-radius:2px;}
.logo i:nth-child(2n){opacity:.45;}
.brand-name{font-weight:700;font-size:16px;color:#fff;line-height:1.1;}
.brand-sub{font-size:11px;color:var(--muted);}
.page-title{font-size:30px;font-weight:700;color:#fff;margin:4px 0 0;line-height:1.2;}
.page-sub{font-size:13px;color:var(--muted);margin-bottom:4px;}
.ct{display:flex;justify-content:space-between;align-items:center;margin-bottom:2px;}
.ct-name{font-size:14px;font-weight:600;color:var(--text);}
.ct-tag{font-size:10px;color:var(--teal);border:1px solid rgba(45,212,191,.35);border-radius:6px;padding:1px 7px;background:rgba(45,212,191,.08);}

/* stats, kpis, summary */
.stat{display:flex;justify-content:space-between;align-items:center;padding:9px 10px;margin-top:6px;border-radius:8px;
  background:rgba(255,255,255,.03);font-size:12.5px;color:var(--muted);}
.stat b{color:#fff;font-weight:600;}
.gauge-label{text-align:center;font-size:14px;font-weight:600;margin:-4px 0 8px;}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;}
.kpi{padding:12px 14px;border-radius:10px;background:rgba(255,255,255,.025);border:1px solid rgba(255,255,255,.05);}
.kpi-h{display:flex;align-items:center;gap:8px;font-size:12px;color:#cbd5e1;}
.kpi-ic{width:18px;height:18px;border-radius:5px;display:inline-flex;align-items:center;justify-content:center;font-size:11px;color:#04090c;font-weight:700;}
.kpi-v{font-size:34px;font-weight:700;color:#fff;margin-top:12px;line-height:1;}
.kpi-c{font-size:11px;color:var(--muted);margin-top:6px;}
.summary{font-size:12.5px;line-height:1.55;color:#aebdc6;padding:10px 12px;border-radius:8px;background:rgba(45,212,191,.06);border-left:2px solid var(--teal);}
.summary b{color:#fff;}
.big{font-size:40px;font-weight:700;color:#fff;line-height:1;margin-top:6px;}
.big-s{font-size:11px;color:var(--muted);margin-top:4px;}
.bar-row{margin-top:10px;font-size:11px;color:var(--muted);display:flex;justify-content:space-between;}
.bar{height:5px;border-radius:4px;background:rgba(255,255,255,.07);margin-top:4px;overflow:hidden;}
.bar>span{display:block;height:100%;border-radius:4px;}
.empty{padding:40px 0;text-align:center;color:var(--muted);font-size:13px;}

/* timeline */
.tl-item{display:flex;align-items:center;gap:12px;padding:8px 0;}
.tl-dot{position:relative;flex:none;width:26px;height:26px;border-radius:50%;border:1.5px solid;display:flex;align-items:center;justify-content:center;font-size:12px;}
.tl-item:not(:last-child) .tl-dot::after{content:"";position:absolute;left:50%;top:100%;height:20px;width:1px;background:rgba(45,212,191,.25);}
.tl-body{flex:1;min-width:0;}
.tl-name{font-size:12.5px;color:#fff;}
.tl-file{font-size:10.5px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}

/* badges + table */
.badge{font-size:10px;padding:2px 9px;border-radius:5px;border:1px solid;white-space:nowrap;}
.crit{color:#fb7185;background:rgba(239,68,68,.12);border-color:rgba(239,68,68,.4);}
.high{color:#fbbf24;background:rgba(245,158,11,.12);border-color:rgba(245,158,11,.4);}
.med{color:#94a3b8;background:rgba(100,116,139,.15);border-color:rgba(100,116,139,.4);}
.low{color:#5eead4;background:rgba(45,212,191,.12);border-color:rgba(45,212,191,.4);}
.fw-wrap{max-height:460px;overflow:auto;}
.fw{width:100%;border-collapse:collapse;font-size:12.5px;}
.fw th{text-align:left;color:var(--muted);font-weight:500;font-size:11px;padding:8px 10px;border-bottom:1px solid rgba(255,255,255,.06);position:sticky;top:0;background:#0a1519;}
.fw td{padding:10px;color:#cbd5e1;border-bottom:1px solid rgba(255,255,255,.04);}
.fw tr:hover td{background:rgba(45,212,191,.04);}
.av{display:inline-flex;width:24px;height:24px;border-radius:50%;background:linear-gradient(135deg,#14b8a6,#0e7490);
  color:#04090c;font-weight:700;font-size:11px;align-items:center;justify-content:center;margin-right:10px;vertical-align:middle;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------- HELPERS ----------
def md(markup):
    """Render HTML; strip indentation so Markdown never treats it as a code block."""
    st.markdown("\n".join(l.strip() for l in markup.strip().splitlines()), unsafe_allow_html=True)


def esc(text):
    return H.escape(str(text)).replace("$", "&#36;")


def short_name(path):
    return re.split(r"[\\/]", str(path).rstrip("/\\"))[-1] or str(path)


def card_title(name, tag=None):
    tag_html = f'<span class="ct-tag">{esc(tag)}</span>' if tag else ""
    md(f'<div class="ct"><span class="ct-name">{esc(name)}</span>{tag_html}</div>')


def style_fig(fig, height):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=8, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#94a3b8", size=11),
        legend=dict(orientation="h", y=1.14, x=0, title=None, font=dict(size=10)),
        hovermode="x unified",
    )
    fig.update_xaxes(showgrid=False, linecolor="rgba(148,163,184,.2)", zeroline=False, title=None)
    fig.update_yaxes(gridcolor="rgba(148,163,184,.1)", zeroline=False, title=None)
    return fig


# ---------- READ LOGS ----------
def read_logs():
    events = []
    pattern = r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}),\d+ - INFO - (.+)"

    try:
        with open(LOG_FILE, "r", encoding="utf-8") as file:
            for line in file:
                match = re.search(pattern, line)
                if not match:
                    continue

                timestamp = datetime.strptime(match.group(1), "%Y-%m-%d %H:%M:%S")
                message = match.group(2).strip()

                if message.startswith("ADDED:"):
                    event_type, filename = "ADDED", message[6:].strip()
                elif message.startswith("MODIFIED:"):
                    event_type, filename = "MODIFIED", message[9:].strip()
                elif message.startswith("DELETED:"):
                    event_type, filename = "DELETED", message[8:].strip()
                elif message.startswith("File change detected:"):
                    event_type = "CHANGE"
                    filename = message.split(":", 1)[1].strip()
                else:
                    continue

                events.append({"Time": timestamp, "Type": event_type, "File": filename})
    except FileNotFoundError:
        pass

    out = pd.DataFrame(events, columns=["Time", "Type", "File"])
    out["Time"] = pd.to_datetime(out["Time"])
    return out.sort_values("Time").reset_index(drop=True)


df_all = read_logs()
df_all["ID"] = [f"EVT-{i + 1:04d}" for i in range(len(df_all))]

# ---------- SIDEBAR ----------
NAV = {"Overview": "▦  Overview", "Event History": "☰  Event History", "Integrity Report": "▤  Integrity Report"}
st.sidebar.markdown("### 🔐 FileWatch")
st.sidebar.caption("Security Monitoring System")
page = st.sidebar.radio("Navigation", list(NAV), format_func=NAV.get, label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.caption("FileWatch | Version 4.0")

# ---------- TOP BAR (brand + filters) ----------
top = st.columns([2.2, 1, 1.4, 1.3])
with top[0]:
    md("""<div class="brand"><div class="logo">""" + "<i></i>" * 9 + """</div>
    <div><div class="brand-name">FileWatch</div><div class="brand-sub">Security Center</div></div></div>""")
with top[1]:
    range_label = st.selectbox("Time range", list(RANGES), index=3,
                               format_func=lambda x: f"Time: {x}", label_visibility="collapsed")
with top[2]:
    types_sel = st.multiselect("Event type", sorted(df_all["Type"].unique()),
                               placeholder="Event type: All", label_visibility="collapsed")
with top[3]:
    query = st.text_input("Search", placeholder="Search by file name…", label_visibility="collapsed")

d = df_all.copy()
if RANGES[range_label]:
    d = d[d["Time"] >= datetime.now() - RANGES[range_label]]
if types_sel:
    d = d[d["Type"].isin(types_sel)]
if query:
    d = d[d["File"].str.contains(query, case=False, regex=False)]

total = len(d)
added = int((d["Type"] == "ADDED").sum())
modified = int((d["Type"] == "MODIFIED").sum())
deleted = int((d["Type"] == "DELETED").sum())
changes = int((d["Type"] == "CHANGE").sum())

# ---------- PAGE HEADER ----------
TITLES = {
    "Overview": ("File Integrity Monitoring", "Monitor, investigate and review file changes in real time."),
    "Event History": ("Event History", "Every recorded file event, newest first."),
    "Integrity Report": ("Integrity Report", "Review recorded changes and export a report."),
}
h1, h2, h3 = st.columns([5, 1.1, 1.1])
with h1:
    md(f'<div class="page-title">{TITLES[page][0]}</div><div class="page-sub">{TITLES[page][1]}</div>')
with h2:
    st.button("⟳  Refresh Data")
with h3:
    st.download_button("⭳  Export CSV", data=d.to_csv(index=False), file_name="filewatch_events.csv", mime="text/csv")


# ---------- COMPONENT BUILDERS ----------
def kpi_block():
    items = [
        ("Total Events", total, "In selected range", "#2dd4bf", "◉"),
        ("Deleted Files", deleted, "Immediate review required", "#ef4444", "▲"),
        ("Added Files", added, "New files detected", "#22c55e", "+"),
        ("Modified Files", modified, "Integrity changes", "#f59e0b", "✎"),
    ]
    cells = "".join(
        f'<div class="kpi"><div class="kpi-h"><span class="kpi-ic" style="background:{c}">{ic}</span>{n}</div>'
        f'<div class="kpi-v">{v}</div><div class="kpi-c">{cap}</div></div>'
        for n, v, cap, c, ic in items
    )
    return f'<div class="kpis">{cells}</div>'


def events_table(data, limit=None, tfmt="%I:%M %p"):
    if data.empty:
        return '<div class="empty">No events match the current filters.</div>'
    data = data.sort_values("Time", ascending=False)
    if limit:
        data = data.head(limit)
    rows = []
    for r in data.itertuples():
        label, cls = SEVERITY.get(r.Type, ("Info", "med"))
        base = short_name(r.File)
        rows.append(
            f'<tr><td><span class="av">{esc(base[:1].upper())}</span>'
            f'<span title="{esc(r.File)}">{esc(base)}</span></td>'
            f'<td>{r.ID}</td><td>{r.Type.title()}</td>'
            f'<td><span class="badge {cls}">{label}</span></td><td>{r.Time.strftime(tfmt)}</td></tr>'
        )
    return ('<div class="fw-wrap"><table class="fw"><thead><tr><th>File</th><th>Event ID</th><th>Type</th>'
            '<th>Severity</th><th>Time</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>")


def health():
    score = 100 - min(100, deleted * 8 + modified * 3 + changes * 2)
    if score >= 85:
        return score, "Excellent", "#2dd4bf", "Operational"
    if score >= 60:
        return score, "Needs Review", "#f59e0b", "Operational"
    return score, "At Risk", "#ef4444", "Attention needed"


def gauge_figure(score):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"suffix": "/100", "font": {"size": 34, "color": "#e6fffb"}},
        gauge={
            "axis": {"range": [0, 100], "tickfont": {"color": "#64748b", "size": 9}, "tickcolor": "#334155"},
            "bar": {"color": "#2dd4bf", "thickness": 0.22},
            "bgcolor": "rgba(0,0,0,0)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 40], "color": "rgba(239,68,68,.55)"},
                {"range": [40, 70], "color": "rgba(245,158,11,.55)"},
                {"range": [70, 100], "color": "rgba(45,212,191,.22)"},
            ],
        },
    ))
    fig.update_layout(height=200, margin=dict(l=24, r=24, t=18, b=0),
                      paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#94a3b8"))
    return fig


def curve(x0, y0, x1, y1, n=30):
    t = np.linspace(0, 1, n)
    return x0 + (x1 - x0) * t, y0 + (y1 - y0) * (3 * t**2 - 2 * t**3)


def topology_figure(data):
    top_files = data["File"].value_counts().head(6).index.tolist()
    ys = np.linspace(0.9, 0.1, len(top_files)) if len(top_files) > 1 else [0.5]
    core = [("Folder", 0.0), ("Watcher", 1.0), ("Hash Check", 2.0)]
    teal = "rgba(45,212,191,.75)"
    fig = go.Figure()

    for (_, x0), (_, x1) in zip(core, core[1:]):
        fig.add_trace(go.Scatter(x=[x0, x1], y=[0.5, 0.5], mode="lines",
                                 line=dict(color=teal, width=2), hoverinfo="skip", showlegend=False))

    nx = [x for _, x in core]
    ny = [0.5] * len(core)
    ncol = [teal] * len(core)
    ntxt = [n for n, _ in core]
    npos = ["bottom center"] * len(core)
    nhov = ntxt[:]

    for f, y in zip(top_files, ys):
        kinds = set(data.loc[data["File"] == f, "Type"])
        color = next((TYPE_COLORS[k] for k in ("DELETED", "MODIFIED", "CHANGE") if k in kinds), TYPE_COLORS["ADDED"])
        cx, cy = curve(2.0, 0.5, 3.6, y)
        fig.add_trace(go.Scatter(x=cx, y=cy, mode="lines", line=dict(color=color, width=2),
                                 hoverinfo="skip", showlegend=False))
        base = short_name(f)
        nx.append(3.6)
        ny.append(y)
        ncol.append(color)
        ntxt.append(base if len(base) <= 22 else base[:21] + "…")
        npos.append("middle right")
        nhov.append(f"{base}<br>{(data['File'] == f).sum()} events")

    fig.add_trace(go.Scatter(
        x=nx, y=ny, mode="markers+text", text=ntxt, textposition=npos, hovertext=nhov, hoverinfo="text",
        textfont=dict(color="#cbd5e1", size=11), showlegend=False,
        marker=dict(size=22, color="#07151a", line=dict(color=ncol, width=2)),
    ))
    fig.add_annotation(
        x=1, y=1.08, xref="paper", yref="paper", showarrow=False, xanchor="right",
        text='<span style="color:#ef4444">●</span> Deleted  <span style="color:#f59e0b">●</span> Modified  '
             '<span style="color:#2dd4bf">●</span> Normal',
        font=dict(size=11, color="#94a3b8"),
    )
    fig.update_xaxes(visible=False, range=[-0.4, 5.6])
    fig.update_yaxes(visible=False, range=[-0.08, 1.05])
    fig.update_layout(height=300, margin=dict(l=8, r=8, t=24, b=8),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return fig


def trend_figure(data):
    span = data["Time"].max() - data["Time"].min()
    freq = "min" if span <= pd.Timedelta(hours=3) else "h"
    counts = data.groupby([pd.Grouper(key="Time", freq=freq), "Type"]).size().unstack(fill_value=0)
    counts = counts.asfreq(freq, fill_value=0)
    long = counts.reset_index().melt(id_vars="Time", var_name="Type", value_name="Events")
    fig = px.area(long, x="Time", y="Events", color="Type", color_discrete_map=TYPE_COLORS)
    fig.update_traces(mode="lines+markers", marker=dict(size=5))
    return style_fig(fig, 230)


def build_summary(data):
    if data.empty:
        return "No file events recorded for the selected filters."
    top_file = data["File"].value_counts()
    parts = [f"<b>{total}</b> events recorded between {data['Time'].min():%d %b %H:%M} and {data['Time'].max():%d %b %H:%M}."]
    if deleted:
        parts.append(f"<b>{deleted}</b> deletion(s) detected. Confirm they were authorised.")
    if modified:
        parts.append(f"<b>{modified}</b> file(s) modified since the baseline.")
    if not deleted and not modified:
        parts.append("No deletions or modifications found.")
    parts.append(f"Most active file: <b>{esc(short_name(top_file.index[0]))}</b> ({top_file.iloc[0]} events).")
    return " ".join(parts)


# ---------- OVERVIEW ----------
if page == "Overview":
    left, center, right = st.columns([1.05, 2.3, 1.15], gap="medium")
    score, label, color, status = health()

    with left:
        with st.container(key="card_health"):
            card_title("Integrity Health Score", "Live")
            st.plotly_chart(gauge_figure(score), config=PLOT_CFG, key="gauge")
            md(f'<div class="gauge-label" style="color:{color}">{label}</div>')
            last = d["Time"].max().strftime("%H:%M:%S") if total else "—"
            md(f"""
            <div class="stat">Total events<b>{total}</b></div>
            <div class="stat">Critical (deleted)<b>{deleted}</b></div>
            <div class="stat">Modified files<b>{modified}</b></div>
            <div class="stat">Last event<b>{last}</b></div>
            <div class="stat">Status<b style="color:{color}">● {status}</b></div>
            """)

        with st.container(key="card_summary"):
            card_title("Smart Summary", "Auto")
            md(f'<div class="summary">{build_summary(d)}</div>')
            card_title("Top File Activity")
            if total:
                top_file = d["File"].value_counts()
                bars = "".join(
                    f'<div class="bar-row"><span>{t.title()}</span><span>{n}</span></div>'
                    f'<div class="bar"><span style="width:{n / total * 100:.0f}%;background:{TYPE_COLORS[t]}"></span></div>'
                    for t, n in (("ADDED", added), ("MODIFIED", modified), ("DELETED", deleted))
                )
                md(f'<div class="big">{top_file.iloc[0]}</div>'
                   f'<div class="big-s">events on {esc(short_name(top_file.index[0]))}</div>{bars}')
            else:
                md('<div class="empty">No activity yet.</div>')

    with center:
        with st.container(key="card_topology"):
            card_title("File Activity Topology", "Live")
            md('<div class="page-sub">How changes flow from the watched folder to individual files.</div>')
            if total:
                st.plotly_chart(topology_figure(d), config=PLOT_CFG, key="topology")
            else:
                md('<div class="empty">No events recorded yet. Start monitoring and modify a file.</div>')

        with st.container(key="card_kpi"):
            md(kpi_block())

        with st.container(key="card_table"):
            card_title("Recent File Events")
            md(events_table(d, limit=6))

    with right:
        with st.container(key="card_timeline"):
            card_title("Event Timeline", "Latest 5")
            if total:
                items = []
                for r in d.sort_values("Time", ascending=False).head(5).itertuples():
                    c = TYPE_COLORS.get(r.Type, "#64748b")
                    sev, cls = SEVERITY.get(r.Type, ("Info", "med"))
                    items.append(
                        f'<div class="tl-item"><div class="tl-dot" style="color:{c};border-color:{c}">{TYPE_ICONS.get(r.Type, "◆")}</div>'
                        f'<div class="tl-body"><div class="tl-name">{r.Type.title()}</div>'
                        f'<div class="tl-file">{esc(short_name(r.File))} · {r.Time:%H:%M:%S}</div></div>'
                        f'<span class="badge {cls}">{sev}</span></div>'
                    )
                md("".join(items))
            else:
                md('<div class="empty">Nothing to show.</div>')

        with st.container(key="card_trend"):
            card_title("Event Volume Trend")
            if total:
                st.plotly_chart(trend_figure(d), config=PLOT_CFG, key="trend")
            else:
                md('<div class="empty">Nothing to show.</div>')

# ---------- EVENT HISTORY ----------
elif page == "Event History":
    with st.container(key="card_history"):
        card_title("Complete Event History", f"{total} events")
        md(events_table(d, limit=500, tfmt="%Y-%m-%d %H:%M:%S"))
        if total > 500:
            st.caption("Showing the newest 500 events. Use Export CSV for the full list.")

# ---------- INTEGRITY REPORT ----------
elif page == "Integrity Report":
    with st.container(key="card_report_kpi"):
        md(kpi_block())

    with st.container(key="card_report"):
        card_title("Report Preview", f"{total} events")
        if d.empty:
            md('<div class="empty">No events available to generate a report.</div>')
        else:
            report = d.sort_values("Time", ascending=False)
            report_html = f"""<html><head><meta charset="utf-8"><title>FileWatch Integrity Report</title>
<style>body{{font-family:Arial,sans-serif;padding:30px;color:#0f172a}}
table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #e2e8f0;padding:8px;text-align:left;font-size:13px}}
th{{background:#0f766e;color:#fff}}</style></head>
<body><h1>FileWatch Integrity Report</h1>
<p>Generated: {datetime.now():%Y-%m-%d %H:%M:%S}</p>
<h2>Event Summary</h2>
<p>Total: {total} | Added: {added} | Modified: {modified} | Deleted: {deleted}</p>
{report[["ID", "Time", "Type", "File"]].to_html(index=False, border=0)}
</body></html>"""
            st.download_button("⭳  Download HTML Integrity Report", data=report_html,
                               file_name="integrity_report.html", mime="text/html")
            md(events_table(report, limit=200, tfmt="%Y-%m-%d %H:%M:%S"))

st.caption("🔐 FileWatch | File Integrity Monitoring Project")