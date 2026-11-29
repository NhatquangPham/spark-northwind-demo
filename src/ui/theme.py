"""Giao diện: bảng màu trầm, CSS, chuyển động nhẹ và kiểu biểu đồ dùng chung."""
import streamlit as st

# Token màu ngữ nghĩa. Giữ đồng bộ với .streamlit/config.toml.
PALETTE = {
    'bg': '#0E181D', 'surface': '#15242B', 'surface_2': '#1B2F37', 'border': '#274149',
    'text': '#E8EEEB', 'muted': '#9DB1B0',
    'amber': '#D9A45B', 'sage': '#5FA8A0', 'rose': '#C9808A', 'mauve': '#8C9BCB',
}
FONT_STACK = "'Be Vietnam Pro','Segoe UI',system-ui,-apple-system,sans-serif"

_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&display=swap');
:root{
  --bg:#0E181D; --surface:#15242B; --surface-2:#1B2F37; --border:#274149;
  --text:#E8EEEB; --muted:#9DB1B0;
  --amber:#D9A45B; --sage:#5FA8A0; --rose:#C9808A; --mauve:#8C9BCB;
  --ease:cubic-bezier(.22,1,.36,1); --dur:240ms;
}
html,body,.stApp,.stApp p,.stApp label,.stApp li,.stApp h1,.stApp h2,.stApp h3,.stApp h4,
.stApp button,.stApp input,.stApp textarea,.stApp th,.stApp td,
.stApp [data-baseweb="select"] div,.stApp [data-baseweb="tab"],
[data-testid="stMetricValue"],[data-testid="stMetricLabel"]{
  font-family:'Be Vietnam Pro','Segoe UI',system-ui,-apple-system,sans-serif;
}
.stApp{
  background:
    radial-gradient(1100px 520px at 88% -8%,rgba(217,164,91,.09),transparent 60%),
    radial-gradient(900px 480px at -6% 6%,rgba(95,168,160,.10),transparent 58%),
    var(--bg);
  background-attachment:fixed;
}
[data-testid="stHeader"]{background:transparent}
[data-testid="stMainBlockContainer"]{max-width:1280px;padding-top:2.2rem}

/* Hero */
.hero{margin:0 0 1.6rem;padding:0 0 1.2rem;border-bottom:1px solid var(--border);animation:rise 560ms var(--ease) both}
.hero .eyebrow{display:inline-flex;align-items:center;gap:.55rem;font-size:.74rem;font-weight:600;
  letter-spacing:.16em;text-transform:uppercase;color:var(--amber)}
.hero .eyebrow::before{content:"";width:28px;height:2px;border-radius:2px;background:var(--amber)}
.hero h1{margin:.5rem 0 .35rem;padding:0;font-size:clamp(1.7rem,3.4vw,2.5rem);font-weight:700;
  line-height:1.2;letter-spacing:-.01em;color:var(--text)}
.hero p{margin:0;max-width:62ch;color:var(--muted);font-size:.98rem;line-height:1.65}

/* Chữ và tiêu đề */
.stApp h2,.stApp h3{color:var(--text);font-weight:600;letter-spacing:-.005em}
.stApp [data-testid="stCaptionContainer"]{color:var(--muted);line-height:1.6}

/* Sidebar */
[data-testid="stSidebar"]{background:var(--surface);border-right:1px solid var(--border)}
[data-testid="stSidebar"] [data-testid="stForm"]{background:var(--surface-2);border:1px solid var(--border);
  border-radius:18px;padding:1.1rem 1rem}
[data-testid="stSidebar"] h3{font-size:.8rem;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--amber)}

/* Nút */
.stApp [data-testid^="stBaseButton"]{border-radius:12px;font-weight:500;
  transition:transform var(--dur) var(--ease),box-shadow var(--dur) var(--ease),
             background-color var(--dur) var(--ease),border-color var(--dur) var(--ease);cursor:pointer}
.stApp [data-testid^="stBaseButton-secondary"]{background:var(--surface-2);border:1px solid var(--border);color:var(--text)}
.stApp [data-testid^="stBaseButton-secondary"]:hover{border-color:var(--sage);background:#21393F;transform:translateY(-1px)}
.stApp [data-testid^="stBaseButton-primary"]{background:var(--amber);border:1px solid var(--amber);color:#0E181D;font-weight:600}
.stApp [data-testid^="stBaseButton-primary"]:hover{background:#E6B574;border-color:#E6B574;transform:translateY(-1px);
  box-shadow:0 8px 22px -10px rgba(217,164,91,.7)}
.stApp [data-testid^="stBaseButton"]:active{transform:translateY(0) scale(.98)}
.stApp :focus-visible{outline:2px solid var(--amber);outline-offset:2px}

/* Tab */
.stTabs [data-baseweb="tab-list"]{gap:.4rem;border-bottom:1px solid var(--border)}
.stTabs button[data-baseweb="tab"]{height:3rem;padding:0 1rem;border-radius:12px 12px 0 0;color:var(--muted);
  transition:color var(--dur) var(--ease),background-color var(--dur) var(--ease)}
.stTabs button[data-baseweb="tab"]:hover{color:var(--text);background:rgba(255,255,255,.03)}
.stTabs button[data-baseweb="tab"][aria-selected="true"]{color:var(--amber);font-weight:600}
.stTabs [data-baseweb="tab-highlight"]{background:var(--amber);height:3px;border-radius:3px 3px 0 0;
  transition:left 360ms var(--ease),width 360ms var(--ease)}
.stTabs [data-baseweb="tab-border"]{background:transparent}
.stTabs [data-baseweb="tab-panel"]{padding-top:1.4rem;animation:rise 420ms var(--ease) both}

/* KPI */
[data-testid="stMetric"]{position:relative;overflow:hidden;padding:1.15rem 1.2rem 1.1rem;border-radius:18px;
  background:linear-gradient(165deg,var(--surface-2),var(--surface));border:1px solid var(--border);
  --accent:var(--amber);
  transition:transform var(--dur) var(--ease),border-color var(--dur) var(--ease),box-shadow var(--dur) var(--ease);
  animation:rise 520ms var(--ease) both}
[data-testid="stMetric"]::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--accent)}
[data-testid="stMetric"]:hover{transform:translateY(-3px);border-color:var(--accent);
  box-shadow:0 14px 30px -18px var(--accent)}
[data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"]{--accent:var(--sage);animation-delay:70ms}
[data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"]{--accent:var(--rose);animation-delay:140ms}
[data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"]{--accent:var(--mauve);animation-delay:210ms}
/* Cho phép nhãn và giá trị xuống dòng thay vì bị cắt "…" khi thẻ hẹp. */
[data-testid="stMetricLabel"] p{font-size:.78rem;font-weight:500;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] *,[data-testid="stMetricValue"],[data-testid="stMetricValue"] *{
  white-space:normal!important;overflow:visible!important;text-overflow:clip!important;overflow-wrap:anywhere}
[data-testid="stMetricValue"]{font-size:clamp(1.3rem,2.1vw,1.9rem);line-height:1.25;font-weight:600;color:var(--text);font-variant-numeric:tabular-nums}

/* Màn hình hẹp: xếp biểu đồ thành một cột để trục và nhãn không bị nén. */
@media (max-width:1180px){
  [data-testid="stHorizontalBlock"]:has([data-testid="stPlotlyChart"]){flex-wrap:wrap}
  [data-testid="stHorizontalBlock"]:has([data-testid="stPlotlyChart"])>[data-testid="stColumn"]{flex:1 1 100%;min-width:100%}
}

/* Khối nội dung */
[data-testid="stAlert"]{border-radius:14px;border:1px solid rgba(255,255,255,.06)}
[data-testid="stExpander"]{border:1px solid var(--border);border-radius:14px;background:rgba(21,36,43,.55);
  transition:border-color var(--dur) var(--ease)}
[data-testid="stExpander"]:hover{border-color:#34535c}
[data-testid="stDataFrame"]{border:1px solid var(--border);border-radius:14px;overflow:hidden}
/* Không đặt padding: Streamlit đo chiều rộng khung rồi truyền cho Plotly, padding làm vùng vẽ hẹp hơn và bị cắt mép phải. */
[data-testid="stPlotlyChart"]{border:1px solid var(--border);border-radius:18px;padding:0;overflow:hidden;
  background:linear-gradient(180deg,rgba(27,47,55,.55),rgba(21,36,43,.35))}
[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stNumberInputContainer"],
[data-testid="stDateInput"] [data-baseweb="input"]{border-radius:12px;transition:border-color var(--dur) var(--ease)}
.stApp code,.stApp pre{font-variant-ligatures:none}

/* Làm mới mượt: phần cũ mờ dần thay vì nhấp nháy */
[data-stale="true"]{opacity:.55;transition:opacity 300ms var(--ease)}

::-webkit-scrollbar{width:10px;height:10px}
::-webkit-scrollbar-thumb{background:#2c4750;border-radius:10px;border:2px solid transparent;background-clip:padding-box}
::-webkit-scrollbar-thumb:hover{background:#3a5b66;background-clip:padding-box;border:2px solid transparent}

@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}
}
"""


def apply_theme():
    """Chèn CSS dùng chung. Gọi một lần ở đầu app."""
    st.markdown(f'<style>{_CSS}</style>', unsafe_allow_html=True)


def hero(eyebrow, title, subtitle):
    """Phần đầu trang: nhãn nhỏ, tiêu đề h1 và mô tả. Chuỗi cố định, không nhận dữ liệu người dùng."""
    st.markdown(f'<header class="hero"><span class="eyebrow">{eyebrow}</span><h1>{title}</h1><p>{subtitle}</p></header>',
                unsafe_allow_html=True)


def style_figure(fig, height=360):
    """Áp kiểu biểu đồ Plotly thống nhất với giao diện tối trầm."""
    p = PALETTE
    fig.update_layout(
        height=height, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family=FONT_STACK, color=p['muted'], size=13),
        margin=dict(l=16, r=24, t=20, b=32), showlegend=False, hovermode='closest',
        hoverlabel=dict(bgcolor=p['surface_2'], bordercolor=p['border'], font=dict(family=FONT_STACK, color=p['text'], size=13)))
    # Không dùng layout.transition: hoạt ảnh Plotly làm biểu đồ trong tab ẩn vẽ kẹt ở chiều rộng mặc định 700px.
    fig.update_xaxes(gridcolor='rgba(157,177,176,.12)', zeroline=False, linecolor=p['border'], tickfont=dict(color=p['muted']),
                     automargin=True, ticklabelstandoff=10)
    fig.update_yaxes(gridcolor='rgba(157,177,176,.12)', zeroline=False, linecolor='rgba(0,0,0,0)', tickfont=dict(color=p['muted']))
    return fig
