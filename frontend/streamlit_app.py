import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import json
import uuid
import random
import os
from PIL import Image
from zoneinfo import ZoneInfo

# ══════════════════════════════════════════════════════════
#  PAGE CONFIG
# ══════════════════════════════════════════════════════════
current_dir = os.path.dirname(os.path.abspath(__file__))
logo_path   = os.path.join(current_dir, "logo.png")
try:
    page_icon = Image.open(logo_path)
except Exception:
    page_icon = "⚙"

st.set_page_config(
    page_title="OCP DDE · Predictive Maintenance",
    page_icon=page_icon,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════
#  CSS
# ══════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&family=Playfair+Display:wght@700;900&display=swap');

:root {
  --bg:        #0C0E0F;
  --bg2:       #111416;
  --bg3:       #161A1C;
  --surface:   rgba(255,255,255,0.035);
  --surface2:  rgba(255,255,255,0.06);
  --border:    rgba(255,255,255,0.07);
  --border-a:  rgba(0,200,150,0.25);
  --accent:    #00C896;
  --accent-d:  #009E78;
  --text:      #E2E8E4;
  --text-2:    #8A9B94;
  --text-3:    #4A5A54;
  --danger:    #E05555;
  --warning:   #D4943A;
  --info:      #3A8FD4;
  --radius:    10px;
  --font:      'DM Sans', sans-serif;
  --font-mono: 'DM Mono', monospace;
  --font-disp: 'Playfair Display', serif;
}
*,*::before,*::after{font-family:var(--font)!important;box-sizing:border-box}
html,body,[class*="css"],.stApp{background:var(--bg)!important;color:var(--text)!important}
.stApp::after{content:'';position:fixed;top:0;left:0;right:0;height:2px;
  background:linear-gradient(90deg,transparent,var(--accent),transparent);z-index:9999}

[data-testid="stSidebar"]{background:var(--bg2)!important;border-right:1px solid var(--border)!important}
[data-testid="stSidebar"] *{color:var(--text)!important}
[data-testid="stSidebar"] hr{border:none!important;border-top:1px solid var(--border)!important;margin:.8rem 0!important}
[data-testid="stSidebar"] [data-testid="stSelectbox"]>div>div{background:var(--bg3)!important;border:1px solid var(--border)!important;border-radius:var(--radius)!important;color:var(--text)!important;font-size:.88rem!important}
[data-testid="stSidebar"] .stButton>button{background:var(--surface)!important;border:1px solid var(--border)!important;color:var(--text-2)!important;border-radius:var(--radius)!important;font-size:.82rem!important;font-weight:500!important;width:100%;transition:all .2s;padding:.5rem 1rem!important}
[data-testid="stSidebar"] .stButton>button:hover{background:var(--surface2)!important;border-color:var(--border-a)!important;color:var(--accent)!important}

.main .block-container{padding:1.5rem 2rem 3rem!important;max-width:1500px!important;position:relative;z-index:1}

h1{font-family:var(--font-disp)!important;font-size:1.85rem!important;font-weight:700!important;color:var(--text)!important;letter-spacing:-.3px!important;margin:0 0 .2rem!important;line-height:1.15!important}
h2{font-size:.7rem!important;font-weight:600!important;color:var(--text-3)!important;text-transform:uppercase!important;letter-spacing:2.5px!important;margin:2rem 0 1rem!important;padding-bottom:.5rem!important;border-bottom:1px solid var(--border)!important}
p{color:var(--text-2)!important;font-size:.88rem!important}

[data-testid="metric-container"]{background:var(--bg3)!important;border:1px solid var(--border)!important;border-radius:var(--radius)!important;padding:1.3rem 1.5rem!important;transition:border-color .2s,transform .2s}
[data-testid="metric-container"]:hover{border-color:var(--border-a)!important;transform:translateY(-2px)}
[data-testid="stMetricValue"]{font-family:var(--font-disp)!important;font-size:2.1rem!important;font-weight:700!important;color:var(--text)!important;line-height:1!important}
[data-testid="stMetricLabel"]{font-size:.65rem!important;font-weight:600!important;color:var(--text-3)!important;text-transform:uppercase!important;letter-spacing:1.8px!important}
[data-testid="stMetricDelta"]{font-size:.78rem!important;font-family:var(--font-mono)!important}

.stButton>button{background:var(--accent)!important;color:#050F0C!important;border:none!important;border-radius:var(--radius)!important;font-weight:600!important;font-size:.82rem!important;padding:.55rem 1.4rem!important;transition:all .2s!important;box-shadow:0 2px 12px rgba(0,200,150,.2)!important}
.stButton>button:hover{background:#00DFAB!important;box-shadow:0 4px 20px rgba(0,200,150,.35)!important;transform:translateY(-1px)!important}

/* expander marker fix */
[data-testid="stExpander"]{background:var(--bg3)!important;border:1px solid var(--border)!important;border-radius:var(--radius)!important;margin-bottom:.4rem!important;overflow:visible!important;transition:border-color .2s}
[data-testid="stExpander"]:hover{border-color:var(--border-a)!important}
[data-testid="stExpander"] summary{font-weight:500!important;font-size:.88rem!important;color:var(--text)!important;padding:.85rem 1rem!important;list-style:none!important}
[data-testid="stExpander"] summary::marker{content:none!important;display:none!important}
[data-testid="stExpander"] summary::-webkit-details-marker{display:none!important}
[data-testid="stExpander"] summary::before,[data-testid="stExpander"] summary::after{display:none!important;content:none!important}

[data-testid="stDataFrame"]{border-radius:var(--radius)!important;overflow:hidden!important;border:1px solid var(--border)!important}
[data-testid="stDataFrame"] th{background:var(--bg3)!important;color:var(--text-3)!important;font-size:.65rem!important;font-weight:700!important;letter-spacing:1.5px!important;text-transform:uppercase!important}
[data-testid="stDataFrame"] td{color:var(--text)!important;font-size:.84rem!important;background:var(--bg2)!important}

[data-testid="stAlert"]{border-radius:var(--radius)!important;font-size:.85rem!important;border:1px solid!important}
.stSuccess{background:rgba(0,200,150,.05)!important;border-color:rgba(0,200,150,.2)!important;color:#7FDFBE!important}
.stWarning{background:rgba(212,148,58,.05)!important;border-color:rgba(212,148,58,.2)!important}
.stError{background:rgba(224,85,85,.05)!important;border-color:rgba(224,85,85,.2)!important}
.stInfo{background:rgba(58,143,212,.05)!important;border-color:rgba(58,143,212,.2)!important}

[data-testid="stSelectbox"]>div>div,[data-testid="stMultiSelect"]>div>div,[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextAreaInput"] textarea{background:var(--bg3)!important;border:1px solid var(--border)!important;border-radius:var(--radius)!important;color:var(--text)!important;font-size:.88rem!important}
[data-testid="stSelectbox"]>div>div:focus-within,[data-testid="stTextInput"] input:focus{border-color:var(--border-a)!important;box-shadow:0 0 0 3px rgba(0,200,150,.08)!important;outline:none!important}
[data-testid="stMultiSelect"] span[data-baseweb="tag"]{background:rgba(0,200,150,.12)!important;border:1px solid rgba(0,200,150,.25)!important;color:var(--accent)!important;border-radius:6px!important}

[data-testid="stChatMessage"]{background:var(--bg3)!important;border:1px solid var(--border)!important;border-radius:var(--radius)!important;margin-bottom:.5rem!important}
[data-testid="stChatInputTextArea"]{background:var(--bg3)!important;border:1px solid var(--border)!important;border-radius:var(--radius)!important;color:var(--text)!important}

[data-testid="stTabs"]>div>div{background:var(--bg3)!important;border:1px solid var(--border)!important;border-radius:8px!important;padding:.2rem!important}
[data-testid="stTabs"]>div>div>button{font-size:.75rem!important;font-weight:600!important;color:var(--text-2)!important;background:transparent!important;border:none!important;border-radius:6px!important;padding:.45rem 1rem!important;transition:all .15s!important}
[data-testid="stTabs"]>div>div>button:hover{background:var(--surface2)!important;color:var(--text)!important}
[data-testid="stTabs"]>div>div>button[aria-selected="true"]{background:var(--accent)!important;color:#050F0C!important}

[data-testid="stPlotlyChart"]{border-radius:var(--radius)!important;overflow:hidden;border:1px solid var(--border)!important}

::-webkit-scrollbar{width:4px;height:4px}
::-webkit-scrollbar-track{background:var(--bg)}
::-webkit-scrollbar-thumb{background:var(--border);border-radius:2px}
::-webkit-scrollbar-thumb:hover{background:var(--accent)}
hr{border:none!important;border-top:1px solid var(--border)!important;margin:1rem 0!important}
label,.stRadio label,.stCheckbox label{color:var(--text-3)!important;font-size:.7rem!important;font-weight:600!important;text-transform:uppercase!important;letter-spacing:1px!important}
[data-testid="stCheckbox"] span,[data-testid="stRadio"] label{text-transform:none!important;font-size:.85rem!important;color:var(--text)!important}
.stCaption{color:var(--text-3)!important;font-size:.73rem!important}
[data-testid="stSpinner"]>div{border-top-color:var(--accent)!important}

/* page header */
.page-header{margin-bottom:2rem;padding-bottom:1.4rem;border-bottom:1px solid var(--border);display:flex;align-items:flex-end;justify-content:space-between}
.page-header-eyebrow{font-size:.62rem;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:var(--accent);margin-bottom:.4rem;font-family:var(--font-mono)!important}
.page-header h1{font-family:var(--font-disp)!important;color:var(--text)!important}
.page-header-sub{color:var(--text-2)!important;font-size:.85rem!important;margin-top:.3rem!important}
.page-header-time{font-family:var(--font-mono)!important;font-size:.65rem;color:var(--text-3);text-align:right;line-height:1.7}

.sidebar-brand{padding:1.4rem 1rem 1rem;border-bottom:1px solid var(--border);margin-bottom:.5rem}
.sidebar-brand-name{font-family:var(--font-disp)!important;font-size:1.35rem;font-weight:900;color:var(--text)!important;letter-spacing:-.5px;line-height:1}
.sidebar-brand-sub{font-size:.6rem;letter-spacing:2.5px;text-transform:uppercase;color:var(--text-3);margin-top:.3rem;font-weight:600}
.sidebar-brand-accent{display:inline-block;width:18px;height:2px;background:var(--accent);margin-top:.5rem}

.nav-label{font-size:.58rem;font-weight:700;letter-spacing:2.5px;text-transform:uppercase;color:var(--text-3);padding:.5rem 0 .3rem}
.dot{display:inline-block;width:6px;height:6px;border-radius:50%;margin-right:6px;vertical-align:middle}
.dot-green{background:var(--accent);box-shadow:0 0 6px var(--accent)}
.dot-red{background:var(--danger)}
.sys-row{display:flex;align-items:center;justify-content:space-between;padding:.3rem 0;font-size:.76rem;border-bottom:1px solid var(--border)}
.sys-row-lbl{color:var(--text-2)}
.sys-row-val{font-family:var(--font-mono)!important;font-size:.63rem;letter-spacing:1px;font-weight:600}
.sys-row-ok{color:var(--accent)}
.sys-row-err{color:var(--danger)}
.user-chip{padding:.75rem 0;border-bottom:1px solid var(--border);margin-bottom:.4rem}
.user-chip-name{font-size:.87rem;font-weight:600;color:var(--text)!important}
.user-chip-role{font-size:.6rem;letter-spacing:1.5px;text-transform:uppercase;color:var(--accent)!important;margin-top:.1rem;font-weight:600;font-family:var(--font-mono)!important}

.sbadge{display:inline-block;font-size:.62rem;font-weight:700;letter-spacing:1px;text-transform:uppercase;padding:.18rem .65rem;border-radius:4px;font-family:var(--font-mono)!important;margin-bottom:.6rem}
.sbadge-pending{background:rgba(212,148,58,.15);color:#D4943A;border:1px solid rgba(212,148,58,.3)}
.sbadge-approved{background:rgba(0,200,150,.12);color:#00C896;border:1px solid rgba(0,200,150,.3)}
.sbadge-auto{background:rgba(58,143,212,.12);color:#3A8FD4;border:1px solid rgba(58,143,212,.3)}
.sbadge-rejected{background:rgba(224,85,85,.12);color:#E05555;border:1px solid rgba(224,85,85,.3)}
.sbadge-expired{background:rgba(255,255,255,.05);color:var(--text-3);border:1px solid var(--border)}

.wf-step{display:flex;align-items:flex-start;gap:1rem;padding:.9rem 1.1rem;background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius);margin-bottom:.35rem;transition:border-color .2s}
.wf-step:hover{border-color:var(--border-a)}
.wf-step-n{width:27px;height:27px;flex-shrink:0;border:1px solid var(--border-a);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:.68rem;font-weight:700;color:var(--accent);font-family:var(--font-mono)!important}
.wf-step-title{font-weight:600;font-size:.87rem;color:var(--text)}
.wf-step-desc{font-size:.77rem;color:var(--text-2);margin-top:.1rem}
.chart-pill{display:inline-block;background:rgba(0,200,150,.08);border:1px solid rgba(0,200,150,.15);border-radius:20px;padding:.22rem .8rem;font-size:.7rem;font-weight:600;color:var(--accent);font-family:var(--font-mono)!important;letter-spacing:.8px;margin-right:.35rem;margin-bottom:.35rem}
.chat-error{background:rgba(224,85,85,.06);border:1px solid rgba(224,85,85,.2);border-radius:8px;padding:.75rem 1rem;font-size:.82rem;color:#E05555;line-height:1.5}
.demo-tbl{width:100%;border-collapse:collapse;margin-top:.5rem}
.demo-tbl td{padding:.28rem .4rem;font-family:var(--font-mono)!important;font-size:.71rem;color:var(--text-2);border-bottom:1px solid var(--border)}
.demo-tbl td:first-child{color:var(--accent);font-weight:600}
/* red close button */
.btn-danger .stButton>button{background:var(--danger)!important;box-shadow:0 2px 10px rgba(224,85,85,.25)!important}
.btn-danger .stButton>button:hover{background:#FF7070!important;box-shadow:0 4px 18px rgba(224,85,85,.4)!important}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
#  CONFIG
# ══════════════════════════════════════════════════════════
API_BASE_URL = "http://localhost:8000"
ALL_APPROVAL_STATUSES = ["PENDING","APPROVED","REJECTED","EXPIRED","AUTO_APPROVED"]

for k, v in {
    "authenticated":False,"current_user":None,"chat_history":[],
    "session_id":str(uuid.uuid4()),"workflow_steps":[],"simulation_running":False,
}.items():
    if k not in st.session_state: st.session_state[k] = v

PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans, sans-serif",color="#8A9B94",size=11),
    margin=dict(t=35,b=40,l=40,r=20),
    colorway=["#00C896","#3A8FD4","#D4943A","#E05555","#9A7FD4","#D47F9A"],
)
GRIDCOLOR = "rgba(255,255,255,0.04)"
DEMO_USERS = {
    "admin":   {"password":"admin123","role":"Administrator","name":"Hajar Achiki"},
    "operator":{"password":"op2024",  "role":"Operator",    "name":"Fatima Benali"},
    "engineer":{"password":"eng@ocp", "role":"Engineer",    "name":"Mehdi Cherkaoui"},
}
STATUS_BADGE = {
    "PENDING":      ("sbadge-pending",  "EN ATTENTE"),
    "APPROVED":     ("sbadge-approved", "APPROUVÉ"),
    "AUTO_APPROVED":("sbadge-auto",     "AUTO-APPROUVÉ"),
    "REJECTED":     ("sbadge-rejected", "REJETÉ"),
    "EXPIRED":      ("sbadge-expired",  "EXPIRÉ"),
}

# ══════════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════════
def make_api_request(endpoint, method="GET", data=None, retries=2):
    for attempt in range(retries+1):
        try:
            url = f"{API_BASE_URL}{endpoint}"
            r = requests.get(url,timeout=30) if method=="GET" else requests.post(url,json=data,timeout=30)
            if r.status_code == 200: return r.json()
        except Exception:
            if attempt < retries: time.sleep(0.5)
    return None

def make_api_request_raw(endpoint, method="GET", data=None):
    try:
        url = f"{API_BASE_URL}{endpoint}"
        r = requests.get(url,timeout=30) if method=="GET" else requests.post(url,json=data,timeout=30)
        try: body = r.json()
        except: body = {"raw_text": r.text[:400]}
        return r.status_code, body
    except Exception as e:
        return 0, {"error":str(e)}

def fetch_all_approvals():
    """
    Fetch all approval requests using the fixed /approval-requests endpoint.
    Also fetches per-status as a fallback to guarantee completeness.
    """
    all_items, seen = [], set()
    # 1. global call
    r = make_api_request("/approval-requests")
    if r and r.get("approval_requests"):
        for item in r["approval_requests"]:
            if item["id"] not in seen:
                seen.add(item["id"]); all_items.append(item)
    # 2. per-status fallback
    for s in ALL_APPROVAL_STATUSES:
        r = make_api_request(f"/approval-requests?status={s}")
        if r and r.get("approval_requests"):
            for item in r["approval_requests"]:
                if item["id"] not in seen:
                    seen.add(item["id"]); all_items.append(item)
    return all_items

def page_header(eyebrow, title, subtitle=""):
    now_str = datetime.now(ZoneInfo("Africa/Casablanca")).strftime("%A %d %B  ·  %H:%M")
    sub = f'<p class="page-header-sub">{subtitle}</p>' if subtitle else ""
    st.markdown(f"""
    <div class="page-header">
      <div><div class="page-header-eyebrow">{eyebrow}</div><h1>{title}</h1>{sub}</div>
      <div class="page-header-time">{now_str}</div>
    </div>""", unsafe_allow_html=True)

def generate_sensor_history(sensor_type, hours=24):
    now = datetime.now()
    times = [now-timedelta(minutes=i*30) for i in range(hours*2)][::-1]
    params = {"TEMPERATURE":(75,5,"°C",60,88),"VIBRATION":(1.2,.4,"mm/s",0,2.5),
              "PRESSURE":(38,3,"KPA",30,48),"FLOW_RATE":(125,8,"m³/h",90,160),
              "POWER_CONSUMPTION":(250,15,"kW",180,320)}
    base,noise,unit,lo,hi = params.get(sensor_type,(50,5,"",0,100))
    values,trend = [],0
    for i in range(len(times)):
        trend += random.uniform(-.08,.10); trend=max(-1.5,min(1.5,trend))
        val = base+trend+random.gauss(0,noise*.35)
        if i>len(times)*.88 and sensor_type in ("TEMPERATURE","VIBRATION"):
            val += (i-len(times)*.88)*.25
        values.append(round(val,2))
    return pd.DataFrame({"timestamp":times,"value":values,"unit":unit,"lo":lo,"hi":hi})

# ══════════════════════════════════════════════════════════
#  AUTH
# ══════════════════════════════════════════════════════════
def display_login():
    st.markdown('<style>[data-testid="stSidebar"]{display:none!important}.main .block-container{padding:1rem!important;max-width:100%!important}</style>',unsafe_allow_html=True)
    _,col,_ = st.columns([1,1.05,1])
    with col:
        import base64
        logo_html = ""
        if os.path.exists(logo_path):
            with open(logo_path,"rb") as f: b64=base64.b64encode(f.read()).decode()
            logo_html = f'<img src="data:image/png;base64,{b64}" style="width:60px;margin:0 auto 1rem;display:block;border-radius:10px;">'
        else:
            logo_html = '<div style="width:52px;height:52px;background:linear-gradient(135deg,#00C896,#009E78);border-radius:12px;display:flex;align-items:center;justify-content:center;font-family:\'Playfair Display\',serif;font-size:1rem;font-weight:900;color:#fff;margin:0 auto 1rem;">OCP</div>'
        st.markdown(f'<div style="padding:3rem 0 2rem;text-align:center;">{logo_html}<div style="font-family:\'Playfair Display\',serif;font-size:1.6rem;font-weight:900;color:#E2E8E4;letter-spacing:-.3px;">OCP Group</div><div style="font-size:.58rem;letter-spacing:3.2px;text-transform:uppercase;color:#00C896;font-weight:700;margin-top:.3rem;">Direction de l\'Exploitation</div></div>',unsafe_allow_html=True)
        with st.container():
            st.markdown('<div style="background:#111416;border:1px solid rgba(255,255,255,0.07);border-radius:14px;padding:2.4rem 2.2rem 1.5rem;box-shadow:0 30px 60px rgba(0,0,0,.5);"><div style="font-size:.6rem;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#4A5A54;margin-bottom:1.3rem;font-family:\'DM Mono\',monospace;">Connexion sécurisée</div></div>',unsafe_allow_html=True)
            username = st.text_input("Identifiant",placeholder="Votre identifiant")
            password = st.text_input("Mot de passe",type="password",placeholder="••••••••")
            st.markdown('<div style="height:.4rem"></div>',unsafe_allow_html=True)
            if st.button("Connexion",type="primary",use_container_width=True):
                if username in DEMO_USERS and DEMO_USERS[username]["password"]==password:
                    st.session_state.authenticated=True
                    st.session_state.current_user={"username":username,"name":DEMO_USERS[username]["name"],"role":DEMO_USERS[username]["role"]}
                    st.rerun()
                else: st.error("Identifiant ou mot de passe incorrect.")
        st.markdown('<div style="margin-top:1.5rem;padding:.9rem 1rem;background:rgba(0,200,150,.04);border:1px solid rgba(0,200,150,.1);border-radius:8px;"><div style="font-size:.58rem;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#4A5A54;margin-bottom:.5rem;font-family:\'DM Mono\',monospace;">Comptes de démonstration</div><table class="demo-tbl"><tr><td>admin</td><td>admin123</td><td>Administrator</td></tr><tr><td>operator</td><td>op2024</td><td>Operator</td></tr><tr><td>engineer</td><td>eng@ocp</td><td>Engineer</td></tr></table></div>',unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════════════════
def build_sidebar():
    user = st.session_state.current_user or {}
    st.sidebar.markdown(f'<div class="sidebar-brand"><div class="sidebar-brand-name">OCP DDE</div><div class="sidebar-brand-sub">Maintenance Prédictive</div><div class="sidebar-brand-accent"></div></div>',unsafe_allow_html=True)
    st.sidebar.markdown(f'<div class="user-chip"><div class="user-chip-name">{user.get("name","—")}</div><div class="user-chip-role">{user.get("role","—")}</div></div>',unsafe_allow_html=True)
    st.sidebar.markdown('<div class="nav-label">Navigation</div>',unsafe_allow_html=True)
    pages=[("Dashboard","Vue d\'ensemble"),("Equipment Details","Équipements & Courbes"),
           ("Active Alerts","Alertes actives"),("Maintenance Tickets","Tickets"),
           ("Approval Requests","Approbations"),("AI Learning","IA Analytics"),
           ("Test Workflow","Test E2E"),("AI Assistant","Assistant")]
    selected = st.sidebar.selectbox("nav",[p[0] for p in pages],format_func=lambda x:dict(pages)[x],label_visibility="collapsed")
    st.sidebar.divider()
    st.sidebar.markdown('<div class="nav-label">Système</div>',unsafe_allow_html=True)
    health = make_api_request("/health")
    if health:
        st.sidebar.markdown('<div class="sys-row"><span class="sys-row-lbl"><span class="dot dot-green"></span>API</span><span class="sys-row-val sys-row-ok">ONLINE</span></div>',unsafe_allow_html=True)
        for svc,s in health.get("services",{}).items():
            cls="sys-row-ok" if s=="operational" else "sys-row-err"
            val="OK" if s=="operational" else "ERR"
            dot="dot-green" if s=="operational" else "dot-red"
            st.sidebar.markdown(f'<div class="sys-row"><span class="sys-row-lbl"><span class="dot {dot}"></span>{svc.replace("_"," ").title()}</span><span class="sys-row-val {cls}">{val}</span></div>',unsafe_allow_html=True)
    else:
        st.sidebar.markdown('<div class="sys-row"><span class="sys-row-lbl">API</span><span class="sys-row-val sys-row-err">OFFLINE</span></div>',unsafe_allow_html=True)
    st.sidebar.divider()
    c1,c2 = st.sidebar.columns(2)
    with c1:
        if st.button("Refresh"): st.rerun()
    with c2:
        if st.button("Déconnexion"):
            st.session_state.authenticated=False; st.session_state.current_user=None; st.rerun()
    st.sidebar.markdown(f'<div style="margin-top:1.2rem;text-align:center;"><div style="font-family:\'DM Mono\',monospace;font-size:.57rem;color:var(--text-3);letter-spacing:1px;line-height:2;">OCP GROUP · DDE · v2.5<br>{datetime.now(ZoneInfo("Africa/Casablanca")).strftime("%Y-%m-%d  %H:%M")}</div></div>',unsafe_allow_html=True)
    return selected

# ══════════════════════════════════════════════════════════
#  DASHBOARD
# ══════════════════════════════════════════════════════════
def display_dashboard():
    page_header("OPERATIONS CENTER","Dashboard","Surveillance en temps réel")
    data = make_api_request("/dashboard/summary")
    if not data: st.error("Impossible de charger le dashboard."); return
    h = data["equipment_health"]
    k1,k2,k3,k4=st.columns(4)
    with k1: st.metric("Équipements",h["total_equipment"])
    with k2: st.metric("Alertes actives",h["active_alerts"],delta=h["active_alerts"] if h["active_alerts"]>0 else None,delta_color="inverse")
    with k3: st.metric("Équipements sains",h["healthy_equipment"])
    with k4: st.metric("Points /h",data["data_points_last_hour"])
    st.markdown("<br>",unsafe_allow_html=True)
    left,right=st.columns([1,2],gap="large")
    with left:
        st.markdown("## Santé Globale")
        ratio=h["healthy_equipment"]/max(h["total_equipment"],1)*100
        fig=go.Figure(go.Pie(labels=["Sain","En alerte"],values=[h["healthy_equipment"],max(h.get("active_alerts",0),0)],
            hole=.65,marker=dict(colors=["#00C896","#E05555"],line=dict(color="rgba(0,0,0,.2)",width=2)),textfont=dict(size=11,color="#E2E8E4")))
        fig.update_layout(**PLOT_LAYOUT,showlegend=True,legend=dict(orientation="h",y=-.05,font=dict(size=10)),
            annotations=[dict(text=f"<b>{ratio:.0f}%</b>",x=.5,y=.5,showarrow=False,font=dict(size=22,color="#00C896",family="Playfair Display"))],height=260)
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.markdown("## Alertes Récentes")
        if data.get("recent_alerts"):
            df=pd.DataFrame(data["recent_alerts"])
            st.dataframe(df[["equipment_id","severity","sensor_type","description","timestamp"]],
                column_config={"equipment_id":st.column_config.TextColumn("Équipement",width=130),"severity":st.column_config.TextColumn("Sévérité",width=100),"sensor_type":st.column_config.TextColumn("Capteur",width=120),"description":st.column_config.TextColumn("Description"),"timestamp":st.column_config.DatetimeColumn("Horodatage",width=160)},
                hide_index=True,use_container_width=True,height=260)
        else: st.success("Aucune alerte récente.")

# ══════════════════════════════════════════════════════════
#  EQUIPMENT DETAILS
# ══════════════════════════════════════════════════════════
def display_equipment_details():
    page_header("EQUIPMENT MONITORING","Détails Équipement","Suivi des capteurs avec courbes de tendance")
    eqs=["10-AG-002","10-PU-002","1O-TK-001","10-PU-012","10-PIPE-16"]
    sensors=["TEMPERATURE","VIBRATION","PRESSURE","FLOW_RATE","Densite"]
    slabels={"TEMPERATURE":"Température (°C)","VIBRATION":"Vibration (mm/s)","PRESSURE":"Pression (KPA)","FLOW_RATE":"Débit (m³/h)","Densite":"Densité(kg/m³)"}
    c1,c2,c3=st.columns([2,2,1])
    with c1: sel=st.selectbox("Équipement",eqs)
    with c2: sel_sensors=st.multiselect("Capteurs",sensors,default=["TEMPERATURE","VIBRATION"],format_func=lambda x:slabels[x])
    with c3: hours=st.selectbox("Période",[6,12,24,48,72],index=2,format_func=lambda x:f"{x}h")
    data=make_api_request(f"/equipment/{sel}/status")
    if data:
        c1,c2,c3=st.columns(3)
        with c1: st.metric("Statut",data.get("status","—"))
        with c2: st.metric("Alertes actives",data.get("active_alerts",0))
        with c3: st.metric("Tickets ouverts",data.get("open_tickets",0))
    if not sel_sensors: st.info("Sélectionnez au moins un capteur."); return
    st.markdown("## Courbes des Capteurs")
    pills="".join(f'<span class="chart-pill">{slabels[s]}</span>' for s in sel_sensors)
    st.markdown(f'<div style="margin-bottom:1rem;">{pills}</div>',unsafe_allow_html=True)
    for sensor in sel_sensors:
        df=generate_sensor_history(sensor,hours=hours)
        label=slabels[sensor]; lo,hi=df["lo"].iloc[0],df["hi"].iloc[0]
        fig=go.Figure()
        fig.add_hrect(y0=hi,y1=hi*1.5,fillcolor="rgba(224,85,85,.05)",line_width=0)
        fig.add_hrect(y0=lo,y1=hi,fillcolor="rgba(0,200,150,.03)",line_width=0)
        fig.add_hline(y=hi,line=dict(color="rgba(224,85,85,.4)",width=1,dash="dot"),annotation_text=f"Max {hi}",annotation_font=dict(size=9,color="#E05555"),annotation_position="top left")
        fig.add_hline(y=lo,line=dict(color="rgba(0,200,150,.3)",width=1,dash="dot"))
        fig.add_trace(go.Scatter(x=df["timestamp"],y=df["value"],fill="tozeroy",fillcolor="rgba(0,200,150,.05)",line=dict(color="#00C896",width=1.8),mode="lines",name=label,hovertemplate=f"<b>%{{y:.2f}}</b> {df['unit'].iloc[0]}<br>%{{x|%d/%m %H:%M}}<extra></extra>"))
        anomalies=df[df["value"]>hi]
        if not anomalies.empty: fig.add_trace(go.Scatter(x=anomalies["timestamp"],y=anomalies["value"],mode="markers",marker=dict(color="#E05555",size=5),name="Anomalie"))
        fig.update_layout(**PLOT_LAYOUT,title=dict(text=label,font=dict(size=11,color="#8A9B94"),x=0,xanchor="left"),height=195,showlegend=False,hovermode="x unified",
            xaxis=dict(showgrid=False,zeroline=False,tickfont=dict(size=9,color="#4A5A54"),showline=False),
            yaxis=dict(gridcolor=GRIDCOLOR,zeroline=False,tickfont=dict(size=9,color="#4A5A54"),showline=False))
        st.plotly_chart(fig,use_container_width=True)
    if data and data.get("alerts"):
        st.markdown("## Alertes de l'Équipement")
        for alert in data["alerts"]:
            with st.expander(f"{alert.get('severity','')}  ·  {alert['sensor_type']}  ·  {alert.get('description','')}"):
                c1,c2=st.columns(2)
                with c1: st.markdown(f"**Valeur :** `{alert.get('current_value','—')}`")
                with c2: st.markdown(f"**Horodatage :** `{alert.get('timestamp','—')}`")
                if st.button("Explication IA",key=f"exp_{alert['id']}"):
                    res=make_api_request(f"/equipment/{sel}/explain-anomaly/{alert['id']}")
                    if res: st.info(res['explanation'])
    elif data: st.success("Aucune alerte active pour cet équipement.")

# ══════════════════════════════════════════════════════════
#  ALERTS
# ══════════════════════════════════════════════════════════
def display_alerts():
    page_header("ANOMALY DETECTION","Alertes Actives","Anomalies détectées en temps réel")
    raw=make_api_request("/alerts")
    if not (raw and raw.get("alerts")): st.success("Aucune alerte active."); return
    c1,c2=st.columns(2)
    with c1: sev_f=st.multiselect("Sévérité",["CRITICAL","HIGH","MEDIUM","LOW"],default=["CRITICAL","HIGH","MEDIUM","LOW"])
    with c2:
        eq_types=list({a["equipment_type"] for a in raw["alerts"]})
        eq_f=st.multiselect("Type d'équipement",eq_types,default=eq_types)
    filtered=[a for a in raw["alerts"] if a["severity"] in sev_f and a["equipment_type"] in eq_f]
    st.markdown(f'<div style="font-size:.72rem;color:var(--text-3);margin:.5rem 0 1rem;">{len(filtered)} alerte(s)</div>',unsafe_allow_html=True)
    for alert in filtered:
        with st.expander(f"{alert['equipment_id']}  ·  {alert['sensor_type']}  ·  {alert.get('severity','')}"):
            c1,c2=st.columns(2)
            with c1:
                st.markdown(f"**Type :** `{alert['equipment_type']}`")
                st.markdown(f"**Valeur :** `{alert['current_value']}`  /  Seuil : `{alert['threshold_value']}`")
            with c2:
                st.markdown(f"**Horodatage :** `{alert['timestamp']}`")
                st.markdown(f"**Description :** {alert['description']}")
            if st.button("Explication IA",key=f"ea_{alert['id']}"):
                res=make_api_request(f"/equipment/{alert['equipment_id']}/explain-anomaly/{alert['id']}")
                if res: st.info(res['explanation'])

# ══════════════════════════════════════════════════════════
#  TICKETS — with Close button
# ══════════════════════════════════════════════════════════
def display_maintenance_tickets():
    page_header("CMMS","Tickets de Maintenance","Gestion et suivi des interventions")
    status_f=st.selectbox("Statut",["All","OPEN","IN_PROGRESS","CLOSED"])
    ep="/maintenance-tickets"+(f"?status={status_f}" if status_f!="All" else "")
    data=make_api_request(ep)
    if not (data and data.get("tickets")): st.info("Aucun ticket trouvé."); return
    st.markdown(f'<div style="font-size:.72rem;color:var(--text-3);margin-bottom:1rem;">{data["total_tickets"]} ticket(s)</div>',unsafe_allow_html=True)
    for t in data["tickets"]:
        p=t.get("priority",""); status_t=t.get("status","")
        with st.expander(f"#{t['id']}  ·  {t['title']}  ·  {p}  ·  {status_t}"):
            c1,c2=st.columns(2)
            with c1:
                st.markdown(f"**Équipement :** `{t['equipment_id']}`")
                st.markdown(f"**Priorité :** `{p}`")
                st.markdown(f"**Type :** `{t['ticket_type']}`")
            with c2:
                st.markdown(f"**Statut :** `{status_t}`")
                st.markdown(f"**Créé le :** `{t['created_at']}`")
                st.markdown(f"**Mis à jour :** `{t['updated_at']}`")
            st.markdown(f"**Description :** {t['description']}")
            if t.get("ai_recommendation"): st.info(f"Recommandation IA : {t['ai_recommendation']}")

            # ── Close button — only for OPEN / IN_PROGRESS ─────
            if status_t in ("OPEN","IN_PROGRESS"):
                st.markdown("---")
                ca,cb=st.columns([1,3])
                with ca:
                    st.markdown('<div class="btn-danger">',unsafe_allow_html=True)
                    if st.button("Clôturer",key=f"close_{t['id']}"):
                        username=st.session_state.current_user.get("username","user")
                        code,body=make_api_request_raw(
                            f"/maintenance-tickets/{t['id']}/close","POST",
                            {"resolution":"Clôturé via interface","closed_by":username}
                        )
                        if code==200:
                            st.success("Ticket clôturé."); time.sleep(0.5); st.rerun()
                        else:
                            st.error(f"Erreur {code} — L'endpoint /maintenance-tickets/{t['id']}/close n'existe pas encore dans votre backend. Ajoutez le fichier main.py fourni.")
                    st.markdown('</div>',unsafe_allow_html=True)
                with cb:
                    st.markdown('<div style="font-size:.78rem;color:var(--text-3);padding-top:.55rem;">Passe le ticket en statut CLOSED définitivement.</div>',unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
#  APPROVAL REQUESTS
# ══════════════════════════════════════════════════════════
def display_approval_requests():
    page_header("WORKFLOW MANAGEMENT","Demandes d'Approbation","Validation des interventions critiques")

    with st.spinner("Chargement depuis la base de données…"):
        all_reqs = fetch_all_approvals()

    if not all_reqs:
        st.warning("Aucune demande trouvée.")
        return

    counts={}
    for r in all_reqs: s=r.get("status",""); counts[s]=counts.get(s,0)+1
    k1,k2,k3,k4,k5=st.columns(5)
    with k1: st.metric("Total",len(all_reqs))
    with k2: st.metric("En attente",counts.get("PENDING",0))
    with k3: st.metric("Approuvées",counts.get("APPROVED",0))
    with k4: st.metric("Auto-approuvées",counts.get("AUTO_APPROVED",0))
    with k5: st.metric("Rejetées",counts.get("REJECTED",0))

    st.markdown("<br>",unsafe_allow_html=True)
    tab_labels=["Toutes","En attente","Approuvées","Rejetées","Expirées","Auto-approuvées"]
    tab_values=["All","PENDING","APPROVED","REJECTED","EXPIRED","AUTO_APPROVED"]
    EMPTY={
        "APPROVED":"Aucune demande approuvée. Appuyez sur Approuver dans l'onglet En attente.",
        "AUTO_APPROVED":"Aucune demande auto-approuvée.","REJECTED":"Aucune demande rejetée.",
        "EXPIRED":"Aucune demande expirée.","PENDING":"Aucune demande en attente.","All":"Aucune demande."
    }
    tabs=st.tabs(tab_labels)
    for idx,(tab_label,tab_val) in enumerate(zip(tab_labels,tab_values)):
        with tabs[idx]:
            filtered=all_reqs if tab_val=="All" else [r for r in all_reqs if r.get("status")==tab_val]
            if not filtered: st.info(EMPTY.get(tab_val,"Aucune demande.")); continue
            st.markdown(f'<div style="font-size:.71rem;color:var(--text-3);margin-bottom:.8rem;">{len(filtered)} demande(s)</div>',unsafe_allow_html=True)
            for req in filtered:
                urg=req.get("urgency_level",""); status=req.get("status","")
                badge_cls,badge_lbl=STATUS_BADGE.get(status,("sbadge-expired",status))
                with st.expander(f"{req.get('title','—')}  ·  {req.get('equipment_id','—')}  ·  {urg}"):
                    st.markdown(f'<span class="sbadge {badge_cls}">{badge_lbl}</span>',unsafe_allow_html=True)
                    c1,c2=st.columns(2)
                    with c1:
                        st.markdown(f"**Équipement :** `{req.get('equipment_id','—')}`")
                        st.markdown(f"**Type :** `{req.get('approval_type','—')}`")
                        st.markdown(f"**Urgence :** `{urg}`")
                        st.markdown(f"**Créé le :** `{req.get('created_at','—')}`")
                        st.markdown(f"**Expire le :** `{req.get('expires_at','—')}`")
                    with c2:
                        st.markdown(f"**Statut :** `{status}`")
                        if req.get("approved_by"): st.markdown(f"**Traité par :** `{req['approved_by']}`")
                        if req.get("approved_at"):  st.markdown(f"**Le :** `{req['approved_at']}`")
                        if req.get("rejection_reason"): st.markdown(f"**Motif refus :** {req['rejection_reason']}")
                    st.markdown(f"**Description :** {req.get('description','—')}")
                    st.markdown(f"**Impact estimé :** {req.get('estimated_impact','—')}")
                    if req.get("ai_recommendation"): st.info(f"Recommandation IA : {req['ai_recommendation']}")
                    if status=="AUTO_APPROVED":
                        st.markdown('<div style="padding:.7rem .9rem;background:rgba(58,143,212,.06);border:1px solid rgba(58,143,212,.15);border-radius:8px;font-size:.8rem;color:#3A8FD4;margin-top:.5rem;">Approuvée automatiquement par le système selon les règles configurées.</div>',unsafe_allow_html=True)
                    if status=="PENDING":
                        st.markdown("---")
                        ca,cb=st.columns(2)
                        with ca:
                            if st.button("Approuver",key=f"app_{req['id']}_{idx}"):
                                approver=st.session_state.current_user.get("username","user")
                                code,body=make_api_request_raw(f"/approval-requests/{req['id']}/approve","POST",
                                    {"approved":True,"approver":approver,"comments":"Approuvé via interface"})
                                if code==200:
                                    st.success(f"Approuvé par {approver}."); time.sleep(0.8); st.rerun()
                                else:
                                    st.error(f"Erreur API {code}: {body}")
                        with cb:
                            reason=st.text_input("Motif de refus",key=f"rsn_{req['id']}_{idx}")
                            if st.button("Rejeter",key=f"rej_{req['id']}_{idx}"):
                                approver=st.session_state.current_user.get("username","user")
                                code,body=make_api_request_raw(f"/approval-requests/{req['id']}/approve","POST",
                                    {"approved":False,"approver":approver,"comments":reason or "Rejeté via interface"})
                                if code==200:
                                    st.success("Rejeté."); time.sleep(0.8); st.rerun()
                                else:
                                    st.error(f"Erreur API {code}: {body}")

# ══════════════════════════════════════════════════════════
#  AI LEARNING
# ══════════════════════════════════════════════════════════
def display_ai_learning():
    page_header("ML OPS","AI Learning Analytics","Performance et apprentissage du moteur prédictif")
    data=make_api_request("/ai-learning/summary")
    if not data: st.error("Données indisponibles."); return
    k1,k2,k3,k4=st.columns(4)
    with k1: st.metric("Taux de succès",f"{data.get('success_rate',0):.1%}")
    with k2: st.metric("Taux dérogation",f"{data.get('human_override_rate',0):.1%}")
    with k3: st.metric("Confiance moyenne",f"{data.get('average_confidence',0):.1%}")
    with k4: st.metric("Retours positifs",f"{data.get('positive_feedback_rate',0):.1%}")
    thresholds=data.get("confidence_thresholds",{})
    if thresholds:
        st.markdown("## Seuils de Confiance")
        vals=list(thresholds.values()); labels=[k.replace("_"," ").title() for k in thresholds.keys()]
        fig=go.Figure(go.Bar(x=labels,y=[v*100 for v in vals],
            marker=dict(color=[f"rgba(0,200,150,{.25+v*.75})" for v in vals],line=dict(color="rgba(0,200,150,.4)",width=1)),
            text=[f"{v:.0%}" for v in vals],textposition="outside",textfont=dict(color="#E2E8E4",size=11)))
        fig.update_layout(**PLOT_LAYOUT,yaxis=dict(title="Seuil (%)",gridcolor=GRIDCOLOR,range=[0,115],ticksuffix="%",color="#4A5A54",zeroline=False),xaxis=dict(color="#4A5A54",zeroline=False),height=275)
        st.plotly_chart(fig,use_container_width=True)
    recs=data.get("recommendations",[])
    if recs:
        st.markdown("## Recommandations")
        for r in recs:
            if r["type"]=="warning": st.warning(r['message']); st.info(f"Suggestion : {r.get('suggestion','')}")
            else: st.info(r['message'])
    else: st.success("Performance optimale — aucune action requise.")
    fb=make_api_request("/ai-learning/feedback")
    if fb and fb.get("feedback"):
        st.markdown("## Historique des Retours")
        dff=pd.DataFrame(fb["feedback"])
        st.dataframe(dff[["feedback_type","provided_by","timestamp","impact_score"]],
            column_config={"feedback_type":st.column_config.TextColumn("Type",width=120),"provided_by":st.column_config.TextColumn("Fourni par",width=120),"timestamp":st.column_config.DatetimeColumn("Date"),"impact_score":st.column_config.NumberColumn("Impact",format="%.2f")},
            hide_index=True,use_container_width=True)
    c1,c2=st.columns(2)
    with c1:
        if st.button("Actualiser"): st.rerun()
    with c2:
        if st.button("Générer rapport"):
            report=make_api_request("/ai-learning/performance-report")
            if report:
                st.download_button("Télécharger",data=json.dumps(report,indent=2),
                    file_name=f"rapport_ia_{datetime.now(ZoneInfo('Africa/Casablanca')).strftime('%Y%m%d_%H%M%S')}.json",mime="application/json")

# ══════════════════════════════════════════════════════════
#  TEST WORKFLOW
# ══════════════════════════════════════════════════════════
def display_test_workflow():
    page_header("QA / VALIDATION","Test Workflow","Validation bout-en-bout du pipeline IA")
    eq_opts={"10-AG-002":"AGITATEUR_HEAD-STATION","10-PU-002":"POMPE_TRAIN_A_HEAD-STATION","10-TK-001":"TANK_HEAD-STATION","10-PU-012":"POMPE_TRAIN_B_HEAD-STATION","10-PIPE-16":"Pipeline_HEAD-STATION_TO_TERMINAL"}
    sensor_opts={"VIBRATION":"Vibration (mm/s)","TEMPERATURE":"Température (°C)","PRESSURE":"Pression (KPA)","FLOW_RATE":"Débit (m³/h)","Densite":"Densité(kg/m³)"}
    normal_r={"VIBRATION":(0.5,2.0),"TEMPERATURE":(60,80),"PRESSURE":(30,45),"FLOW_RATE":(100,150),"Densite":(800,1000)}
    anomaly_r={"VIBRATION":(3.0,8.0),"TEMPERATURE":(85,120),"PRESSURE":(50,80),"FLOW_RATE":(180,250),"Densite":(1000,1200)}
    st.sidebar.markdown('<div class="nav-label" style="margin-top:1rem;">Configuration</div>',unsafe_allow_html=True)
    sel_eq=st.sidebar.selectbox("Équipement",list(eq_opts.keys()))
    sel_sen=st.sidebar.selectbox("Capteur",list(sensor_opts.keys()))
    unit_lbl=sensor_opts[sel_sen].split("(")[1].rstrip(")")
    nm,nx=normal_r[sel_sen]; am,ax=anomaly_r[sel_sen]
    val_opt=st.sidebar.radio("Type de valeur",["Normal","Anomalie","Personnalisé"])
    if val_opt=="Normal": sensor_value=st.sidebar.slider(f"({unit_lbl})",float(nm),float(nx),float((nm+nx)/2),.1)
    elif val_opt=="Anomalie": sensor_value=st.sidebar.slider(f"({unit_lbl})",float(am),float(ax),float(am),.1)
    else: sensor_value=st.sidebar.number_input(f"({unit_lbl})",0.0,1000.0,float(nm),.1)
    location=st.sidebar.text_input("Site","Head station")
    if st.sidebar.button("Lancer le test E2E",type="primary"):
        with st.spinner("Test en cours…"):
            st.session_state.workflow_steps=[]
            steps=[("Envoi données capteur",f"{sel_sen} = {sensor_value} pour {sel_eq}","/sensor-data","POST",{"equipment_id":sel_eq,"equipment_type":eq_opts[sel_eq].upper(),"sensor_type":sel_sen,"value":sensor_value,"unit":unit_lbl,"location":location}),
                   ("Vérification alertes","Recherche des alertes générées","/alerts","GET",None),
                   ("Vérification tickets","Recherche des tickets générés","/maintenance-tickets","GET",None),
                   ("Vérification approbations","Recherche des approbations","/approval-requests","GET",None),
                   ("Métriques IA","Mise à jour de l'apprentissage","/ai-learning/summary","GET",None)]
            for i,(action,detail,ep,mth,payload) in enumerate(steps,1):
                st.session_state.workflow_steps.append({"step":i,"action":action,"status":"running","details":detail})
                res=make_api_request(ep,method=mth,data=payload)
                st.session_state.workflow_steps[-1]["status"]="completed" if res else "failed"
                st.session_state.workflow_steps[-1]["details"]+=" — OK" if res else " — ERREUR"
                if i==1 and not res: break
                if i==1: time.sleep(2)
        st.success("Test terminé.")
    if st.sidebar.button("Effacer"): st.session_state.workflow_steps=[]; st.rerun()
    btn="Arrêter simulation" if st.session_state.simulation_running else "Démarrer simulation"
    if st.sidebar.button(btn): st.session_state.simulation_running=not st.session_state.simulation_running; st.rerun()
    if st.session_state.simulation_running:
        if "last_sim_t" not in st.session_state: st.session_state.last_sim_t=time.time()
        if time.time()-st.session_state.last_sim_t>5:
            st.session_state.last_sim_t=time.time()
            r_eq=random.choice(list(eq_opts.keys())); r_sen=random.choice(list(sensor_opts.keys()))
            rmin,rmax=(anomaly_r if random.random()<.3 else normal_r)[r_sen]
            make_api_request("/sensor-data","POST",{"equipment_id":r_eq,"equipment_type":eq_opts[r_eq].upper(),"sensor_type":r_sen,"value":round(random.uniform(rmin,rmax),2),"unit":sensor_opts[r_sen].split("(")[1].rstrip(")"),"location":"Auto"})
    st.markdown("## Résultats du Test")
    if st.session_state.workflow_steps:
        for s in st.session_state.workflow_steps:
            clr_m={"running":"var(--info)","completed":"var(--success)","failed":"var(--danger)"}
            lbl_m={"running":"···","completed":"OK","failed":"ERR"}
            clr=clr_m.get(s["status"],"var(--text-2)"); lbl=lbl_m.get(s["status"],"")
            st.markdown(f'<div class="wf-step"><div class="wf-step-n">{s["step"]:02d}</div><div><div class="wf-step-title">{s["action"]} &nbsp;<span style="font-family:var(--font-mono);font-size:.62rem;color:{clr};">{lbl}</span></div><div class="wf-step-desc" style="color:{clr};">{s["details"]}</div></div></div>',unsafe_allow_html=True)
    else:
        for n,t,d in [("01","Données capteur","Réception de la mesure"),("02","Détection anomalie","Analyse vs seuils"),("03","Génération alerte","Alerte si anomalie"),("04","Éval. approbation","Validation humaine"),("05","Ticket maintenance","Recommandations IA"),("06","Apprentissage IA","Mise à jour métriques")]:
            st.markdown(f'<div class="wf-step"><div class="wf-step-n">{n}</div><div><div class="wf-step-title">{t}</div><div class="wf-step-desc">{d}</div></div></div>',unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
#  AI ASSISTANT
# ══════════════════════════════════════════════════════════
def display_chatbot():
    page_header("NLP INTERFACE","AI Assistant","Interrogez vos données de maintenance en langage naturel")
    st.markdown('<div style="background:rgba(0,200,150,.04);border:1px solid rgba(0,200,150,.15);border-radius:10px;padding:.7rem 1rem;margin-bottom:1.5rem;display:flex;align-items:center;gap:.75rem;"><div style="width:7px;height:7px;background:#00C896;border-radius:50%;flex-shrink:0;"></div><span style="font-size:.81rem;color:var(--accent);font-weight:500;">Assistant IA connecté — posez vos questions sur les équipements, alertes et tickets.</span></div>',unsafe_allow_html=True)
    if not st.session_state.chat_history:
        st.markdown("## Suggestions")
        suggestions=["Quels équipements ont des alertes critiques ?","Résumé de l'état du parc industriel","Tickets de maintenance priorité haute ouverts","Tendances de température sur 24h"]
        c1,c2=st.columns(2)
        for i,sug in enumerate(suggestions):
            col=c1 if i%2==0 else c2
            with col:
                if st.button(sug,key=f"sug_{i}",use_container_width=True):
                    st.session_state.chat_history.append({"role":"user","content":sug}); st.rerun()
    if st.session_state.chat_history:
        st.markdown("## Conversation")
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                content=msg["content"]
                is_err=any(x in content for x in ["Error code","insufficient_quota","429","Error:"])
                if msg["role"]=="assistant" and is_err:
                    st.markdown('<div class="chat-error">Le service IA est temporairement indisponible.<br>Vérifiez la configuration et le quota de l\'API LLM dans votre fichier .env.</div>',unsafe_allow_html=True)
                else:
                    st.markdown(content)
                    if msg.get("resp_time"): st.caption(f"Réponse en {msg['resp_time']:.2f}s")
    if prompt:=st.chat_input("Posez une question sur vos équipements…"):
        st.session_state.chat_history.append({"role":"user","content":prompt})
        with st.chat_message("user"): st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Analyse en cours…"):
                t0=time.time(); res=make_api_request("/chat","POST",{"message":prompt,"session_id":st.session_state.session_id}); elapsed=time.time()-t0
            if res and "response" in res:
                content=res["response"]; resp_t=res.get("response_time",elapsed)
                is_err=any(x in content for x in ["Error code","insufficient_quota","429","Error:"])
                if is_err:
                    clean="Le service IA est temporairement indisponible (quota API dépassé)."
                    st.markdown(f'<div class="chat-error">{clean}</div>',unsafe_allow_html=True)
                    st.session_state.chat_history.append({"role":"assistant","content":clean})
                else:
                    st.markdown(content); st.caption(f"Réponse en {resp_t:.2f}s")
                    st.session_state.chat_history.append({"role":"assistant","content":content,"resp_time":resp_t})
            else:
                err="Service IA indisponible. Vérifiez la connexion au backend."
                st.markdown(f'<div class="chat-error">{err}</div>',unsafe_allow_html=True)
                st.session_state.chat_history.append({"role":"assistant","content":err})
    if st.session_state.chat_history:
        st.markdown("<br>",unsafe_allow_html=True)
        c1,_,_=st.columns([1,3,3])
        with c1:
            if st.button("Effacer"):
                st.session_state.chat_history=[]; st.session_state.session_id=str(uuid.uuid4()); st.rerun()

# ══════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════
def main():
    if not st.session_state.authenticated: display_login(); return
    selected=build_sidebar()
    {"Dashboard":display_dashboard,"Equipment Details":display_equipment_details,
     "Active Alerts":display_alerts,"Maintenance Tickets":display_maintenance_tickets,
     "Approval Requests":display_approval_requests,"AI Learning":display_ai_learning,
     "Test Workflow":display_test_workflow,"AI Assistant":display_chatbot}[selected]()

if __name__=="__main__":
    main()