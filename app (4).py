import os, glob, base64, html, math
from statistics import NormalDist
import numpy as np, pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(page_title="Spin | Who to nudge next", page_icon="🟠", layout="wide")
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "data")

# ---------- palette: Spin logo colors (cyan + orange) on a bone background; orange always means "the people who flip / what to act on" ----------
CYAN, CYAN_D, VIOL, GREEN = "#00B7CF", "#0092A8", "#7C6FEA", "#4CB89A"
ORA = "#FF6B0A"
INK, SOFT, GREY, MUTE, BORDER, BG = "#16233B", "#5B6780", "#8A94A6", "#CBD2DC", "#E8E3D8", "#F6F3EC"
PCOL = {}                 # persona -> color, filled below
DECISION = ("This dashboard helps the Marketing team at Spin decide which users to nudge first with a "
            "non-OXXO purchase incentive, given that Marketing can only reach a limited share of the base each month.")

CSS = """
.stApp {background:@BG@;}
header[data-testid="stHeader"] {background:@BG@; border-bottom:1px solid @BORDER@;}
.block-container {padding-top:4.9rem; padding-bottom:4rem; max-width:1280px;}
[data-testid="stHeading"] h1 {font-size:1.9rem !important; color:@INK@ !important; margin:0 0 .2rem 0; padding:0; scroll-margin-top:6rem;}
.herotxt {color:@SOFT@; font-size:1rem; max-width:900px; margin:0 0 .9rem 0}

/* Spin logo, fixed in the top-left corner (inside the top bar) */
.brand {position:fixed; top:.55rem; left:1.2rem; z-index:1000001; display:flex; align-items:center;}
.brand img {height:34px; display:block;}
.brand b {font-size:1.4rem; font-weight:800; color:@CYAN@;}

/* filter bar: stays on screen while you scroll */
.st-key-filters, [data-testid="stLayoutWrapper"]:has(> .st-key-filters), [data-testid="stElementContainer"]:has(> .st-key-filters)
    {position:sticky; top:3.8rem; z-index:9990;}
.st-key-filters {background:#fff; border:1px solid @BORDER@; border-radius:14px; padding:.55rem 1.1rem .35rem;
                 box-shadow:0 6px 18px rgba(22,35,59,.10); margin-bottom:.7rem;}
.st-key-filters [data-testid="stWidgetLabel"] p {font-size:.8rem; color:@SOFT@; margin-bottom:0;}

/* Back to top */
.totop {position:fixed; right:1.3rem; bottom:1.3rem; z-index:9999; background:@CYAN_D@; color:#fff !important; font-weight:700; font-size:.9rem;
        padding:.5rem 1rem; border-radius:999px; box-shadow:0 6px 18px rgba(22,35,59,.25); text-decoration:none !important;}
.totop:hover {background:@INK@;}

/* cards */
[class*="st-key-card"] {background:#fff; border:1px solid @BORDER@; border-radius:14px; padding:1rem 1.2rem; box-shadow:0 1px 3px rgba(22,35,59,.06); margin-bottom:.5rem}
[class*="st-key-card"] [data-testid="stMetricLabel"] p {color:@SOFT@; font-size:.85rem}
[class*="st-key-card"] [data-testid="stMetricValue"] {font-size:1.9rem; font-weight:800; color:@CYAN_D@}
[data-testid="stMetric"] {min-height:5.2rem;}

/* tabs */
[role="tablist"] {gap:4px; border-bottom:1px solid @BORDER@;}
[role="tablist"] [role="tab"] {padding:8px 14px;}
[role="tablist"] [role="tab"] p {font-weight:600; color:@SOFT@;}
[role="tablist"] [aria-selected="true"] p {color:@CYAN_D@;}

.ttl h4 {font-size:1.05rem !important; line-height:1.3 !important; margin:0 0 .2rem 0 !important; padding:0 !important; font-weight:700 !important; color:@INK@}
.ttl .note {display:block; font-size:.85rem; line-height:1.35;}
.note {font-size:.88rem; color:@SOFT@}
.tag {display:inline-block; padding:2px 10px; border-radius:20px; font-size:.78rem; font-weight:700; color:#fff}
.chip {display:inline-block; padding:2px 9px; margin:2px; border-radius:12px; font-size:.78rem; font-weight:700}
.chip.ok {background:#E3F6F9; color:@CYAN_D@}
.chip.pend {background:#FFE9D6; color:#B04A00}
.cyc span {display:inline-block; background:#E3F6F9; color:@CYAN_D@; font-weight:700; border-radius:10px; padding:4px 10px; margin:2px; font-size:.85rem}
.cyc i {color:@SOFT@; font-style:normal; font-weight:700}
.lg {font-size:.84rem; margin-right:1.1rem; white-space:nowrap; color:@SOFT@}
[data-testid="stTable"] table {font-size:.88rem;}
[data-testid="stTable"] th {background:@BG@;}

/* small screens: stacked columns come from Streamlit; here the sticky bar is turned off and sizes shrink */
@media (max-width: 700px) {
  .st-key-filters, [data-testid="stLayoutWrapper"]:has(> .st-key-filters), [data-testid="stElementContainer"]:has(> .st-key-filters) {position:static !important;}
  .block-container {padding-left:.8rem; padding-right:.8rem; padding-top:4.4rem;}
  .brand {left:.8rem;} .brand img {height:28px;}
  .totop {right:.7rem; bottom:.7rem; padding:.4rem .8rem; font-size:.8rem;}
  [class*="st-key-card"] [data-testid="stMetricValue"] {font-size:1.5rem}
  .lg {white-space:normal;}
}
"""
for _k, _v in {"@BG@": BG, "@BORDER@": BORDER, "@INK@": INK, "@SOFT@": SOFT, "@CYAN_D@": CYAN_D, "@CYAN@": CYAN}.items():
    CSS = CSS.replace(_k, _v)
st.markdown("<style>" + CSS + "</style>", unsafe_allow_html=True)

LOGO_B64 = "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"   # built-in copy of the Spin logo, used when assets/spin_logo.* does not exist
# ---------- Spin logo (assets/spin_logo.png|jpg|svg) ----------
def logo_html():
    files = sorted(glob.glob(os.path.join(HERE, "assets", "spin_logo.*")))
    if files:
        ext = files[0].rsplit(".", 1)[1].lower()
        mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "svg": "image/svg+xml", "webp": "image/webp"}.get(ext, "image/png")
        with open(files[0], "rb") as fh:
            b64 = base64.b64encode(fh.read()).decode()
        return f'<div class="brand"><img alt="Spin" src="data:{mime};base64,{b64}"></div>'
    return f'<div class="brand"><img alt="Spin" src="data:image/png;base64,{LOGO_B64}"></div>'
st.markdown(logo_html(), unsafe_allow_html=True)
st.markdown('<a class="totop" href="#top">&#8593; Top</a>', unsafe_allow_html=True)

_n = [0]
def nk():
    _n[0] += 1
    return f"card{_n[0]}"
def card():
    _n[0] += 1
    return st.container(key=f"card{_n[0]}")

@st.cache_data
def load():
    r = lambda f: pd.read_csv(os.path.join(D, f))
    opt = lambda f: r(f) if os.path.exists(os.path.join(D, f)) else None
    out = {k: r(f"{k}.csv") for k in ["monthly", "personas", "flip_profile", "descriptives", "pca", "models",
                                       "tree_rules", "drivers", "scores_out", "scores_in", "meta", "clustering"]}
    out["experiments"] = opt("experiments.csv"); out["systemic"] = opt("systemic.csv"); out["model_card"] = opt("model_card.csv")
    return out
L = load(); MON, PER, FP, DS, PCA, MOD, TREE, DRV, META, CLU = (L[k] for k in
    ["monthly", "personas", "flip_profile", "descriptives", "pca", "models", "tree_rules", "drivers", "meta", "clustering"])
SYS = L["systemic"]
meta = dict(zip(META["key"], META["value"]))
PERSONAS = list(PER.sort_values("users", ascending=False)["persona"])
for p, c in zip(PERSONAS, [CYAN, VIOL, GREEN]): PCOL[p] = c
MONTHS = sorted(MON["month"].unique())

NICE = {"oxxo_tx_ratio_m": "Share of purchases at OXXO", "ecommerce_tx_ratio_m": "Share of purchases online",
        "decline_ratio_m": "Share of declined payments", "tx_count_m": "Purchases per month",
        "merchant_entropy_m": "Variety of merchants", "oxxo_diff1": "Change in OXXO share vs last month",
        "tx_count_delta_m": "Change in purchases vs last month", "cash_funding_ratio_m": "Share of top-ups made in cash",
        "tx_log": "Purchase volume (log scale)", "oxxo_roll3": "OXXO share, 3-month average",
        "tx_roll3": "Purchases, 3-month average", "tenure_months": "Months since first purchase", "active_3m": "Active months in last 3",
        "oxxo_lag1": "OXXO share last month", "oxxo_ratio_delta_m": "Change in OXXO share vs last month",
        "gap_vs_avg3": "Gap vs 3-month average OXXO share", "oxxo_x_activity": "OXXO share x activity"}
PCT = {"oxxo_tx_ratio_m", "ecommerce_tx_ratio_m", "decline_ratio_m", "cash_funding_ratio_m", "oxxo_roll3", "oxxo_diff1", "oxxo_lag1"}
def nice(c): return NICE.get(c, c.replace("_", " ").replace(" m", "").capitalize())
def fmt(c, v): return f"{v*100:.1f}%" if c in PCT else f"{v:,.2f}"
def short(p): return p.replace(" Users", "")

def action_for(p):
    p = p.lower()
    if "oxxo" in p: return "Reward the first purchase outside OXXO"
    if "commerce" in p or "single" in p: return "Fix payment declines, then offer cashback online"
    return "Offer a loyalty program to keep them diverse"
SPEC = [("E3", "cash_funding_ratio_m", "oxxo_tx_ratio_m"), ("E5", "decline_ratio_m", "oxxo_tx_ratio_m"), ("E6", "ecommerce_tx_ratio_m", "oxxo_tx_ratio_m"),
        ("E7", "merchant_entropy_m", "oxxo_tx_ratio_m"), ("E8", "oxxo_tx_ratio_m", "flip_out"), ("E9", "tx_count_m", "flip_out"),
        ("E10", "decline_ratio_m", "flip_out"), ("E11", "merchant_entropy_m", "flip_out"), ("E12", "flip_out", "flip_in"),
        ("E13", "oxxo_tx_ratio_m", "flip_in"), ("E14", "merchant_entropy_m", "flip_in")]
def spear(a, b):
    # Spearman correlation = Pearson correlation of the ranks (no scipy needed)
    return float(a.rank().corr(b.rank()))
def systemic_from_aggregates():
    """Evidence for the arrows when the user-level file (systemic.csv) is not in data/: computed from the aggregated tables only."""
    sd = DS.set_index("variable")["std"]; rows = []
    for g in ["All personas"] + PERSONAS:
        fpg = FP if g == "All personas" else FP[FP["persona"] == g]
        mg = MON if g == "All personas" else MON[MON["persona"] == g]
        fpo = fpg[fpg["behavior"] == "Flip-Out"]
        for lid, x, y in SPEC:
            if x == "flip_out":                                   # E12: do Flip-Out and Flip-In move together by persona and month?
                if len(mg) < 8: continue
                rows.append([g, lid, x, y, len(mg), spear(mg["flip_out"], mg["flip_in"]), np.nan,
                             "Spearman correlation across persona-months between the Flip-Out and Flip-In rates"])
            elif y in ("flip_out", "flip_in") and x in FP.columns:   # does the flipper differ from the non-flipper in x?
                d_ = fpg[fpg["behavior"] == ("Flip-Out" if y == "flip_out" else "Flip-In")]
                a_, b_ = d_[d_["flipper"] == 1], d_[d_["flipper"] == 0]
                s_ = float(sd.get(x, np.nan))
                if len(a_) < 3 or len(b_) < 3 or not s_ > 0: continue
                z = ((a_[x] * a_["n"]).sum() / a_["n"].sum() - (b_[x] * b_["n"]).sum() / b_["n"].sum()) / s_
                rows.append([g, lid, x, y, int(d_["n"].sum()), z / math.sqrt(z * z + 4), np.nan,
                             f"users who flip vs users who do not differ by {z:+.2f} standard deviations in '{nice(x)}'"])
            elif x in FP.columns and y in FP.columns and len(fpo) >= 8:   # x -> OXXO share: how do they move together?
                rows.append([g, lid, x, y, len(fpo), spear(fpo[x], fpo[y]), np.nan,
                             "Spearman correlation across persona-month averages"])
    return pd.DataFrame(rows, columns=["group", "link", "x", "y", "n", "rho", "gap_pp", "ev"])
SYS_SRC = "file"
if SYS is None:
    SYS = systemic_from_aggregates(); SYS_SRC = "aggregates"

H = 300   # one height for every chart that sits next to another one, so they always line up
def style(fig, h=H):
    fig.update_layout(template="plotly_white", height=h, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=10, r=10, t=14, b=10), font=dict(color=INK, size=13), legend=dict(orientation="h", y=-0.22))
    fig.update_xaxes(showgrid=False, linecolor=MUTE); fig.update_yaxes(gridcolor="#EDF0F4", zeroline=False)
    return fig
def title(t, sub=None, pair=False):
    # pair=True reserves the same height for the title block, so two cards side by side start their chart at the same line
    mh = "min-height:4.6rem;" if pair else ""
    s = f'<span class="note">{html.escape(sub, quote=False)}</span>' if sub else ""
    st.markdown(f'<div class="ttl" style="{mh}"><h4>{html.escape(t, quote=False)}</h4>{s}</div>', unsafe_allow_html=True)

# ---------- header + global filters (every chart below reacts to these; the bar stays on screen while you scroll) ----------
st.title("Who should Marketing nudge next?", anchor="top")
st.markdown(f'<p class="herotxt">{DECISION}</p>', unsafe_allow_html=True)
with st.container(key="filters"):
    f1, f2, f3 = st.columns([1.1, 1.6, 1.3])
    beh = f1.radio("Behavior to watch", ["Flip-Out", "Flip-In"], horizontal=True, key="beh",
                   help="Flip-Out: the OXXO share of a user's purchases drops by 0.05 or more next month (the user starts to leave OXXO). "
                        "Flip-In: the user's average ticket grows by 10% or more next month (the user starts to spend more).")
    m_lo, m_hi = f2.select_slider("Months", options=MONTHS, value=(MONTHS[0], MONTHS[-1]), key="months")
    focus = f3.selectbox("Focus on a persona", ["All personas"] + PERSONAS, key="focus")
sel_m = [m for m in MONTHS if m_lo <= m <= m_hi]
inP = PERSONAS if focus == "All personas" else [focus]
col = "flip_out" if beh == "Flip-Out" else "flip_in"
mon = MON[MON["month"].isin(sel_m) & MON["persona"].isin(inP)]
def wmean(df, c, w="user_months"): return float((df[c] * df[w]).sum() / df[w].sum())

t1, t2, t3, t4, t5, t6, t7 = st.tabs(["1 · Our users", "2 · Who flips", "3 · Personas", "4 · Target list",
                                       "5 · The model", "6 · Why it happens", "7 · Act"])

# ================= 1. OUR USERS =================
with t1:
    k1, k2, k3, k4 = st.columns(4)
    with k1.container(key=nk()): st.metric("Users in the sample", f"{int(mon['users'].sum() / max(len(sel_m),1)):,}", help="Average active users per month in the selection")
    with k2.container(key=nk()): st.metric("Purchases made at OXXO", f"{wmean(mon, 'oxxo')*100:.0f}%")
    with k3.container(key=nk()): st.metric(f"{beh} rate (per month)", f"{wmean(mon, col)*100:.1f}%")
    with k4.container(key=nk()): st.metric("Personas found", f"{len(PERSONAS)}")

    a, b = st.columns(2)
    def _pick_persona():
        # runs BEFORE the page reruns, so it is allowed to change the "focus" filter
        try:
            pts = st.session_state["share_chart"]["selection"]["points"]
            if pts: st.session_state["focus"] = pts[0]["y"]
        except Exception: pass
    with a.container(key=nk()):
        sh = mon.groupby("persona")["users"].sum().reindex(PERSONAS).dropna().sort_values(ascending=False)
        title(f"{short(sh.idxmax())} users are the largest group ({sh.max()/sh.sum()*100:.0f}% of users)",
              "Click a bar to focus the whole dashboard on that persona.", pair=True)
        fig = go.Figure(go.Bar(y=sh.index, x=sh.values / sh.sum() * 100, orientation="h", marker_color=[PCOL[p] for p in sh.index],
                               text=[f"{v/sh.sum()*100:.0f}%" for v in sh.values], textposition="outside", cliponaxis=False,
                               hovertemplate="%{y}: %{x:.1f}% of users<extra></extra>"))
        fig.update_xaxes(visible=False, range=[0, float(sh.max() / sh.sum() * 100) * 1.3]); fig.update_yaxes(autorange="reversed")
        st.plotly_chart(style(fig), width="stretch", on_select=_pick_persona, selection_mode="points", key="share_chart")
    with b.container(key=nk()):
        g = mon.groupby("month").apply(lambda d: pd.Series({"oxxo": wmean(d, "oxxo"), "rate": wmean(d, col)}), include_groups=False).reset_index()
        title(f"OXXO usage {'fell' if g['oxxo'].iloc[-1] < g['oxxo'].iloc[0] else 'rose'} while {beh} stayed near {g['rate'].mean()*100:.0f}% a month",
              "Orange = the behavior we want to predict. Blue = how much of the spend is at OXXO.", pair=True)
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Scatter(x=g["month"], y=g["oxxo"] * 100, name="Purchases at OXXO (%)", line=dict(color=CYAN, width=3)), secondary_y=False)
        fig.add_trace(go.Scatter(x=g["month"], y=g["rate"] * 100, name=f"{beh} rate (%)", line=dict(color=ORA, width=3), mode="lines+markers"), secondary_y=True)
        fig.update_yaxes(title_text="OXXO share (%)", secondary_y=False); fig.update_yaxes(title_text=f"{beh} (%)", secondary_y=True, showgrid=False)
        st.plotly_chart(style(fig), width="stretch")

    with st.expander("How we found the personas (descriptive statistics, PCA and clustering)"):
        s1, s2, s3 = st.tabs(["Descriptive statistics", "PCA", "Clustering quality"])
        with s1:
            d = DS.copy(); d["Variable"] = d["variable"].map(nice)
            for c in ["mean", "median", "std", "min", "max"]: d[c] = d.apply(lambda r, c=c: fmt(r["variable"], r[c]), axis=1)
            st.dataframe(d[["Variable", "mean", "median", "std", "min", "max"]].rename(columns=str.capitalize), hide_index=True, width="stretch")
            st.markdown("""
- **Share of purchases at OXXO / online**: part of a user's monthly purchases made in that channel.
- **Share of declined payments**: part of payment attempts that were refused (friction).
- **Variety of merchants**: how spread the purchases are across different merchants (higher = more variety).
- **Change vs last month**: this month minus last month.
- **Flip-Out / Flip-In**: see tab 2.""")
        with s2:
            n80 = int((PCA["cumulative"] < 0.8).sum() + 1)
            title(f"{n80} components keep 80% of the information of all features")
            fig = make_subplots(specs=[[{"secondary_y": True}]])
            fig.add_trace(go.Bar(x=PCA["component"], y=PCA["explained"] * 100, marker_color="#B9E8F0", name="Each component (%)"), secondary_y=False)
            fig.add_trace(go.Scatter(x=PCA["component"], y=PCA["cumulative"] * 100, line=dict(color=CYAN_D, width=3), name="Accumulated (%)"), secondary_y=True)
            fig.update_yaxes(title_text="Information explained (%)", secondary_y=False); fig.update_yaxes(range=[0, 105], showgrid=False, secondary_y=True)
            st.plotly_chart(style(fig), width="stretch")
        with s3:
            c = CLU.copy(); best = c.loc[c["Silhouette"].idxmax(), "Method"]
            title("Three groups is the simplest split that stays stable", f"Best separation score: {best}. Higher silhouette = clearer groups; lower Davies-Bouldin = clearer groups.")
            st.dataframe(c.round(3), hide_index=True, width="stretch")
            st.markdown('<span class="note">Groups are moderately stable: user boundaries can shift a little between runs, so use personas as a guide, not a label for life.</span>', unsafe_allow_html=True)

# ================= 2. WHO FLIPS =================
with t2:
    with card():
        title("How we spot a flip", "We compare each user's behavior this month with the next month.")
        x1, x2 = st.columns(2)
        x1.markdown(f'<span class="tag" style="background:{ORA}">Flip-Out</span>  The OXXO share of a user\'s purchases drops by 0.05 or more next month: the user starts to leave OXXO.', unsafe_allow_html=True)
        x2.markdown(f'<span class="tag" style="background:{CYAN_D}">Flip-In</span>  The average ticket of a user grows by 10% or more next month: the user starts to spend more.', unsafe_allow_html=True)

    fpd = FP[(FP["behavior"] == beh) & FP["month"].isin(sel_m) & FP["persona"].isin(inP)]
    feats = [c for c in NICE if c in FP.columns]
    with card():
        c1, c2 = st.columns([2, 1])
        pick = c2.selectbox("Compare on", feats, format_func=nice, index=0, key="feat")
        mm = c1.multiselect("Months to compare (side by side)", sel_m, default=sel_m[-3:], key="mm")
        mm = mm or sel_m[-3:]
        def agg(flag):
            d = fpd[(fpd["flipper"] == flag) & fpd["month"].isin(mm)]
            return d.groupby("month").apply(lambda x: float((x[pick] * x["n"]).sum() / x["n"].sum()), include_groups=False).reindex(mm)
        fl, nf = agg(1), agg(0)
        scale = 100 if pick in PCT else 1
        gap = (fl.mean() - nf.mean()) * scale
        title(f"{beh} users show {abs(gap):.1f}{'pp' if pick in PCT else ''} {'higher' if gap > 0 else 'lower'} '{nice(pick)}' than users who stay",
              "Same scale on both sides so the bars can be compared at a glance.")
        lo_ = min(0, float(min(fl.min(), nf.min())) * scale * 1.2); top = max(fl.max(), nf.max()) * scale * 1.18
        L_, R_ = st.columns(2)
        for colx, ser, nm, clr in [(L_, fl, f"Users who {beh.lower()}", ORA), (R_, nf, "Users who did not", MUTE)]:
            with colx:
                st.markdown(f"**{nm}**")
                fig = go.Figure(go.Bar(x=ser.index, y=ser.values * scale, marker_color=clr, text=[f"{v*scale:.1f}" for v in ser.values], textposition="outside", cliponaxis=False))
                fig.update_yaxes(range=[lo_, top]); fig.update_xaxes(type="category"); st.plotly_chart(style(fig, 260), width="stretch")
    ga, gb = st.columns(2)
    with ga.container(key=nk()):
        fa = fpd[fpd["month"].isin(mm)]
        rows = []
        for c in feats:
            a_ = fa[fa["flipper"] == 1]; b_ = fa[fa["flipper"] == 0]
            if len(a_) and len(b_):
                rows.append((nice(c), (a_[c] * a_["n"]).sum() / a_["n"].sum(), (b_[c] * b_["n"]).sum() / b_["n"].sum(), c))
        title("What makes a flipper different: biggest gaps first", "Gap in standard deviations. Right of 0: flippers have more; left: less.", pair=True)
        if rows:
            r = pd.DataFrame(rows, columns=["name", "fl", "nf", "c"])
            sc = DS.set_index("variable")["std"]
            r["z"] = [(row.fl - row.nf) / (sc[row.c] if row.c in sc.index and sc[row.c] > 0 else 1) for row in r.itertuples()]
            r = r.reindex(r["z"].abs().sort_values().index)
            fig = go.Figure(go.Bar(y=r["name"], x=r["z"], orientation="h", marker_color=[ORA if z > 0 else CYAN for z in r["z"]],
                                   hovertemplate="%{y}: %{x:.2f} std. dev.<extra></extra>"))
            fig.add_vline(x=0, line_color=INK); st.plotly_chart(style(fig, 340), width="stretch")
    with gb.container(key=nk()):
        g = mon.groupby(["month", "persona"]).apply(lambda d: wmean(d, col), include_groups=False).reset_index(name="rate")
        title(f"{beh} peaks for {short(g.loc[g['rate'].idxmax(), 'persona'])} users", "Each line is a persona: who to target changes with the month.", pair=True)
        fig = go.Figure()
        for p in inP:
            d = g[g["persona"] == p]; fig.add_trace(go.Scatter(x=d["month"], y=d["rate"] * 100, name=short(p), line=dict(color=PCOL[p], width=3), mode="lines+markers"))
        fig.update_yaxes(title_text=f"{beh} rate (%)"); st.plotly_chart(style(fig, 340), width="stretch")

# ================= 3. PERSONAS =================
with t3:
    cols = st.columns(len(PERSONAS))
    for cx, p in zip(cols, PERSONAS):
        r = PER[PER["persona"] == p].iloc[0]
        with cx.container(key=nk()):
            st.markdown(f'<span class="tag" style="background:{PCOL[p]}">{p}</span>', unsafe_allow_html=True)
            st.metric("Share of users", f"{r['users']/PER['users'].sum()*100:.0f}%")
            st.markdown(f"**{beh} rate:** {r[col]*100:.1f}%  \n**OXXO share:** {r['oxxo']*100:.0f}%  \n**Online share:** {r['ecom']*100:.0f}%")
            st.markdown(f'<div style="min-height:3.4rem"><b>Suggested action:</b> {action_for(p)}</div>', unsafe_allow_html=True)
    with card():
        metrics = ["oxxo", "ecom", "decl", "entropy", "tx"]; lab = ["OXXO share", "Online share", "Declines", "Merchant variety", "Purchases"]
        title("Personas side by side", "Same scale for all, so the differences are real. The color shows how high each value is compared with the other personas.")
        h = PER.set_index("persona")[metrics].copy(); h.columns = lab
        z = (h - h.mean()) / h.std().replace(0, 1)
        fig = go.Figure(go.Heatmap(z=z.values, x=lab, y=[short(p) for p in h.index], colorscale=[[0, "#F4F8FB"], [1, "#5CCBDD"]],
                                   text=[[(f"{v*100:.0f}%" if i < 3 else f"{v:,.2f}") for i, v in enumerate(row)] for row in h.values],
                                   texttemplate="%{text}", showscale=False, xgap=3, ygap=3))
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(style(fig, 260), width="stretch")

# ================= 4. TARGET LIST =================
with t4:
    S = L["scores_out"] if beh == "Flip-Out" else L["scores_in"]
    S = S[S["month"].isin(sel_m) & S["persona"].isin(inP)].sort_values("score", ascending=False).reset_index(drop=True)
    if S.empty:
        with card():
            st.info("The target list covers only the most recent months (the ones the model has not seen). "
                    "Widen the Months filter up to the latest months, or pick another persona, to see the list.")
    else:
        with card():
            q1, q2 = st.columns([2, 1])
            cap = q1.slider("How much of the base can Marketing reach this month? (%)", 5, 30, 10, key="cap")
            dec = q2.multiselect("Score decile (1 = highest scores)", list(range(1, 11)), default=[1], key="dec")
            k = max(1, int(len(S) * cap / 100)); got = int(S["actual_event"].head(k).sum()); tot = max(int(S["actual_event"].sum()), 1)
            rnd = tot * cap / 100
            m1, m2, m3 = st.columns(3)
            m1.metric("Users to contact", f"{k:,}"); m2.metric(f"{beh} users captured", f"{got/tot*100:.0f}%", f"{(got-rnd)/max(rnd,1e-9)*100:.0f}% more than random")
            m3.metric("Random contact would capture", f"{cap}%")
        T = S.head(k); T = T[T["decile"].isin(dec)] if dec else T
        ca, cb = st.columns(2)
        with ca.container(key=nk()):
            x = np.arange(1, 101); ss = S["actual_event"].values
            cum = np.cumsum(ss) / tot; idx = (x / 100 * len(S)).astype(int).clip(1, len(S)) - 1
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x, y=cum[idx] * 100, name="Ranked by score", line=dict(color=ORA, width=4)))
            fig.add_trace(go.Scatter(x=x, y=x, name="Random contact", line=dict(color=MUTE, width=3, dash="dash")))
            fig.add_vrect(x0=1, x1=cap, fillcolor=CYAN, opacity=.14, line_width=0)
            fig.update_xaxes(title_text="% of users contacted"); fig.update_yaxes(title_text=f"% of {beh} users reached")
            title(f"Contacting {cap}% of users with the best score reaches {got/tot*100:.0f}% of the {beh} users", "Shaded area = your capacity.", pair=True)
            st.plotly_chart(style(fig), width="stretch")
        with cb.container(key=nk()):
            E = S.head(k)  # users inside the contact capacity
            verb = beh.lower().replace("-", " ")
            prec = float(E["actual_event"].mean()) * 100; base = tot / len(S) * 100
            cut = float(S["score"].iloc[k - 1])
            lo_s, hi_s = float(S["score"].min()), float(S["score"].max())
            if hi_s - lo_s < 1e-6: hi_s = lo_s + 1e-3
            edges = np.linspace(lo_s, hi_s, 41); ctr = (edges[:-1] + edges[1:]) / 2; wd = (edges[1] - edges[0]) * 0.96
            hit, _ = np.histogram(S["score"].iloc[:k], bins=edges)
            miss, _ = np.histogram(S["score"].iloc[k:], bins=edges)
            title(f"Distribution of the {beh} score", f"Top {cap}% contacted. {prec:.0f}% of them did {verb} (base rate {base:.0f}%).", pair=True)
            fig = go.Figure()
            fig.add_trace(go.Bar(x=ctr, y=miss, width=wd, name=f"Not contacted ({100-cap}%, {len(S)-k:,} users)", marker_color=CYAN))
            fig.add_trace(go.Bar(x=ctr, y=hit, width=wd, name=f"Contacted: top {cap}% ({k:,} users)", marker_color=ORA))
            fig.add_vline(x=cut, line_dash="dash", line_color=INK, line_width=2,
                          annotation_text=f"Cut-off = {cut:.3f}", annotation_position="top right", annotation_font_color=INK)
            fig.update_layout(barmode="stack"); fig.update_xaxes(title_text=f"Predicted {beh} score"); fig.update_yaxes(title_text="Number of users")
            st.plotly_chart(style(fig), width="stretch")
        with card():
            bp = T["persona"].value_counts().reindex(inP).fillna(0)
            title(f"{short(bp.idxmax()) if bp.sum() else '—'} users make up most of the list", "Who is on the list you would send to Marketing.")
            fig = go.Figure(go.Bar(x=[short(p) for p in bp.index], y=bp.values, marker_color=[PCOL[p] for p in bp.index],
                                   text=bp.values.astype(int), textposition="outside", cliponaxis=False))
            fig.update_yaxes(range=[0, max(float(bp.max()) * 1.2, 1)])
            st.plotly_chart(style(fig, 300), width="stretch")
        with card():
            title("The list", "Ranked by score. Anonymous user keys only.")
            out = T.head(500).copy(); out["Rank"] = np.arange(1, len(out) + 1)
            out["Score"] = (out["score"] * 100).round(1).astype(str) + "%"; out["Suggested action"] = out["persona"].map(action_for)
            st.dataframe(out[["Rank", "user_key", "month", "persona", "Score", "decile", "Suggested action"]].rename(columns={"user_key": "User (anonymous)", "month": "Month", "persona": "Persona", "decile": "Decile"}),
                         hide_index=True, width="stretch", height=300)
            st.download_button("Download this list (CSV)", out[["user_key", "month", "persona", "score", "decile"]].to_csv(index=False), "target_list.csv")

# ================= 5. THE MODEL =================
with t5:
    M = MOD[MOD["behavior"] == beh]; _s = M[M["selected"] == "yes"]; sel = _s.iloc[0] if len(_s) else M[M["selected"] != "explainer"].sort_values("test_pr_auc", ascending=False).iloc[0]
    v1, v2, v3, v4 = st.columns(4)
    with v1.container(key=nk()): st.metric("Model version", meta.get("model_version", "v1.0"), help="Saved on " + str(meta.get("date", "")))
    with v2.container(key=nk()): st.metric("Precision-recall quality (PR-AUC)", f"{sel['test_pr_auc']:.2f}")
    with v3.container(key=nk()): st.metric("Captured in top 10%", f"{sel['capture10']*100:.0f}%")
    with v4.container(key=nk()): st.metric("Times better than random", f"{sel['lift10']:.1f}×")
    a, b = st.columns(2)
    with a.container(key=nk()):
        best = M.sort_values("test_pr_auc", ascending=False).iloc[0]
        title(f"{best['model']} finds {beh} users best among the models we tried", "Higher is better. The decision tree is the simple one we use to explain.", pair=True)
        fig = go.Figure(go.Bar(y=M["model"], x=M["test_pr_auc"], orientation="h", text=M["test_pr_auc"].round(2), textposition="outside", cliponaxis=False,
                               marker_color=[ORA if m_ == sel["model"] else MUTE for m_ in M["model"]]))
        fig.update_yaxes(autorange="reversed"); fig.update_xaxes(title_text="PR-AUC on unseen months", range=[0, max(M["test_pr_auc"]) * 1.2])
        st.plotly_chart(style(fig), width="stretch")
    with b.container(key=nk()):
        d = DRV[DRV["behavior"] == beh].sort_values("importance", ascending=False); d = d[d["importance"] > 0].head(8).iloc[::-1]
        title(f"'{nice(d.iloc[-1]['feature']) if len(d) else ''}' is what the model looks at first", "Orange: the higher the value, the more likely to flip. Blue: the opposite.", pair=True)
        fig = go.Figure(go.Bar(y=[nice(c) for c in d["feature"]], x=d["importance"], orientation="h", marker_color=[ORA if v > 0 else CYAN for v in d["direction"]]))
        st.plotly_chart(style(fig), width="stretch")
    with card():
        title("Delivery 1 vs Delivery 2 (Flip-Out model, out-of-time test)", "The final model is frozen and was evaluated once on the test months, which it never saw.")
        MC = L["model_card"]
        if MC is not None and len(MC):
            tb = MC.copy()
            tb["Delivery"] = np.where(tb["status"] == "current", "Delivery 2 (final)", "Delivery 1")
            if len(tb) == 1: tb["Delivery"] = "Delivery 1 = Delivery 2 (no experiment beat it)"
            tb = tb.rename(columns={"model": "Model", "n_features": "Features", "test_pr_auc": "PR-AUC", "test_roc_auc": "ROC-AUC",
                                    "test_capture_top10": "Captured in top 10%", "test_lift_top10": "Lift", "change": "What changed"})
            tb["Captured in top 10%"] = (tb["Captured in top 10%"] * 100).round(1).astype(str) + "%"
            st.dataframe(tb[["Delivery", "Model", "Features", "PR-AUC", "ROC-AUC", "Captured in top 10%", "Lift", "What changed"]].round(3), hide_index=True, width="stretch")
        else:
            st.dataframe(pd.DataFrame([{"Delivery": "Final model (frozen)", "Model": sel["model"], "PR-AUC": round(float(sel["test_pr_auc"]), 3), "ROC-AUC": round(float(sel["test_roc_auc"]), 3),
                                        "Captured in top 10%": f"{sel['capture10']*100:.1f}%", "Lift": round(float(sel["lift10"]), 2)}]), hide_index=True, width="stretch")
    with st.expander("Decision tree rules (the simple model we use to explain)"):
        T_ = TREE[TREE["behavior"] == beh].sort_values("rate", ascending=False).copy()
        T_["Rule"] = T_["rule"].apply(lambda s: " AND ".join(f"{nice(p.split(' ')[0])} {p.split(' ')[1]} {float(p.split(' ')[2])*(100 if p.split(' ')[0] in PCT else 1):.1f}{'%' if p.split(' ')[0] in PCT else ''}" for p in s.split(" AND ")))
        T_["Flip rate"] = (T_["rate"] * 100).round(1).astype(str) + "%"; T_["Share of users"] = (T_["share"] * 100).round(1).astype(str) + "%"
        st.table(T_[["Rule", "Flip rate", "Share of users"]].set_index("Rule"))
    with st.expander("Experiment log and what changed since Delivery 1"):
        E = L["experiments"]
        if E is not None: st.dataframe(E, hide_index=True, width="stretch")
        st.markdown("""
**Dashboard (Delivery 2)**
- Beige background, Spin logo in the top-left corner and a lighter palette that follows the logo colors.
- Charts that sit side by side have the same size and start at the same line.
- The filter bar stays on screen while you scroll, and a *Top* button is always visible.
- Simpler pages: less text per page, details moved into expanders.
- New tab 6 *Why it happens* (systemic view) and tab 7 *Act* (prioritized actions, pilot design and restrictions).""")

# ================= 6. WHY IT HAPPENS (systemic view) =================
SHORT = {"payroll": "Payroll cycle", "cash": "Cash-In", "spei": "SPEI", "chan": "Online / card mix", "oxxo": "OXXO share",
         "decl": "Payment declines", "merch": "Merchant variety", "act": "Activity", "fout": "Flip-Out", "fin": "Flip-In"}
# kind: fund = funding, behav = behavior we measure, out = what we predict, ext = not observed in our data (dashed border)
NODES = {"payroll": dict(label="<b>Payroll cycle</b><br>pay days", xy=(1.4, 4.5), kind="ext"),
         "cash":    dict(label="<b>Cash-In</b><br>cash top-ups", xy=(4.4, 6.9), kind="fund"),
         "spei":    dict(label="<b>SPEI</b><br>bank transfers in", xy=(4.4, 2.1), kind="ext"),
         "chan":    dict(label="<b>Channel &amp; card mix</b><br>online share", xy=(4.4, 4.5), kind="behav"),
         "oxxo":    dict(label="<b>OXXO share</b><br>of purchases", xy=(7.6, 4.5), kind="behav"),
         "decl":    dict(label="<b>Payment declines</b><br>friction", xy=(7.6, 8.0), kind="behav"),
         "merch":   dict(label="<b>Merchant variety</b><br>how many merchants", xy=(7.6, 1.0), kind="behav"),
         "act":     dict(label="<b>Activity</b><br>purchases per month", xy=(10.9, 8.0), kind="behav"),
         "fout":    dict(label="<b>Flip-Out</b><br>starts to leave OXXO", xy=(10.9, 6.0), kind="out"),
         "fin":     dict(label="<b>Flip-In</b><br>ticket grows", xy=(10.9, 3.0), kind="out")}
KIND = {"fund": ("#E7F5EF", GREEN), "behav": ("#E3F6F9", CYAN_D), "ext": ("#F4F5F7", GREY), "out": ("#FFEEDD", ORA)}
# id, from, to, sign, story (why it could happen), why-there-is-no-data (None = we have a variable to test it)
EDGES = [("E1", "payroll", "cash", "+", "Pay days bring a burst of top-ups, part of them in cash.", "There is no payroll variable in the file"),
         ("E2", "payroll", "spei", "+", "Pay days also bring bank transfers (SPEI).", "There is no payroll variable in the file"),
         ("E3", "cash", "oxxo", "+", "Money added in cash is spent where cash works: OXXO.", None),
         ("E4", "spei", "oxxo", "−", "Money that arrives by SPEI does not need OXXO to be spent.", "SPEI is not observed: only the cash share of top-ups exists"),
         ("E5", "decl", "oxxo", "+", "When a card or online payment fails, the user falls back to cash at OXXO.", None),
         ("E6", "chan", "oxxo", "−", "Users who pay online or by card need OXXO less.", None),
         ("E7", "merch", "oxxo", "−", "More merchants means fewer purchases concentrated at OXXO.", None),
         ("E8", "oxxo", "fout", "+", "The more a user depends on OXXO, the more room there is to leave it (partly mean reversion).", None),
         ("E9", "act", "fout", "−", "Less active users have a looser habit and drift away.", None),
         ("E10", "decl", "fout", "+", "Friction goes together with changing channel (the reasons for declines are unknown).", None),
         ("E11", "merch", "fout", "−", "Users with few merchants have a thin habit and flip more easily.", None),
         ("E12", "fout", "fin", "+", "Users who leave OXXO also change their ticket size (the order is unknown).", None),
         ("E13", "oxxo", "fin", "+", "Heavier OXXO users are more likely to grow their ticket.", None),
         ("E14", "merch", "fin", "−", "Users with few merchants are more likely to grow their ticket.", None)]
LABEL_T = {"E11": 0.72, "E13": 0.35, "E14": 0.5}      # where the +/- circle sits on the arrow (avoids overlaps)
# where each part of the system shows up in the dashboard and in the model
VIEWS = {"payroll": ("Not observed", "Not visible yet: data request in tab 7 (action 5)", []),
         "cash": ("Share of top-ups made in cash", "Tab 2 (compare on 'Share of top-ups made in cash'), tab 1 statistics", ["cash_funding_ratio_m"]),
         "spei": ("Not observed (only the cash share of top-ups exists)", "Not visible yet: data request in tab 7 (action 5)", []),
         "chan": ("Share of purchases online", "Tab 3 heatmap ('Online share'), tab 2 gaps", ["ecommerce_tx_ratio_m"]),
         "oxxo": ("Share of purchases at OXXO, change vs last month, 3-month average", "Tab 1 trend, tab 2 gaps, tab 3 persona cards, tab 5 drivers",
                  ["oxxo_tx_ratio_m", "oxxo_diff1", "oxxo_ratio_delta_m", "oxxo_roll3", "oxxo_lag1"]),
         "decl": ("Share of declined payments (reasons not available)", "Tab 3 heatmap ('Declines'), tab 2 gaps", ["decline_ratio_m"]),
         "merch": ("Variety of merchants", "Tab 3 heatmap ('Merchant variety'), tab 2 gaps", ["merchant_entropy_m"]),
         "act": ("Purchases per month and their change", "Tab 2 gaps, tab 5 drivers", ["tx_count_m", "tx_log", "tx_roll3", "tx_count_delta_m", "active_3m"]),
         "fout": ("Label: OXXO share drops 0.05 or more next month", "Tab 4 target list, tab 5 model", []),
         "fin": ("Label: average ticket grows 10% or more next month", "Tab 4 target list, tab 5 model", [])}

def edge_pt(a, b, hw=1.2, hh=0.5, gap=0.1):
    # point where the line from a to b leaves the box around a (plus a small gap)
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = min(hw / abs(dx) if dx else 1e9, hh / abs(dy) if dy else 1e9); Ln = math.hypot(dx, dy)
    return (a[0] + dx * t + gap * dx / Ln, a[1] + dy * t + gap * dy / Ln)

def verdict(eid, sign, nodata, SG):
    """Supported only if we measured it and the data moves in the direction of the arrow. Everything else is a hypothesis."""
    if nodata is not None or SG is None or eid not in SG.index:
        return "Hypothesis", (nodata or "Not enough data to test it"), 0
    r = float(SG.loc[eid, "rho"]); xv = SG.loc[eid, "x"]
    want = 1 if sign == "+" else -1
    mag = abs(r); strength = 3 if mag >= 0.30 else 2 if mag >= 0.10 else 1 if mag >= 0.05 else 0
    word = {3: "strong", 2: "moderate", 1: "weak", 0: "none"}[strength]
    custom = SG.loc[eid, "ev"] if "ev" in SG.columns else None
    if isinstance(custom, str):
        ev = f"{custom}: {r:+.2f} ({word})"
    else:
        gp = float(SG.loc[eid, "gap_pp"])
        cmp_ = "users who flip out vs those who do not" if xv == "flip_out" else f"highest vs lowest quarter of '{nice(xv)}'"
        ev = f"Spearman correlation {r:+.2f} ({word}); {cmp_}: {gp:+.1f} pp"
    if strength > 0 and np.sign(r) == want: return "Supported", ev, strength
    if strength > 0: return "Hypothesis", "Tested, but the data points the other way. " + ev, 0
    return "Hypothesis", "Tested, no clear link in the data. " + ev, 0

def rank_txt(feats, behavior):
    if not feats: return "—"
    dd = DRV[DRV["behavior"] == behavior].sort_values("importance", ascending=False).reset_index(drop=True)
    hit = dd[dd["feature"].isin(feats) & (dd["importance"] > 0)]
    if hit.empty: return "Not among the drivers"
    return f"#{int(hit.index[0]) + 1} {nice(hit.iloc[0]['feature'])}"

with t6:
    grp = focus if focus != "All personas" else "All personas"
    SG = SYS[SYS["group"] == grp].set_index("link") if SYS is not None else None
    res = {e[0]: verdict(e[0], e[3], e[5], SG) for e in EDGES}
    n_sup = sum(1 for v in res.values() if v[0] == "Supported")
    with card():
        title(f"{n_sup} of {len(EDGES)} arrows are supported by our data; the other {len(EDGES) - n_sup} are hypotheses",
              f"How OXXO dependence works, for {'all personas' if grp == 'All personas' else grp}. Solid arrow = supported by data (thicker = stronger). "
              "Dashed arrow = hypothesis. Hover over a circle to see the evidence. This page does not change with the Months filter."
              + (" Evidence computed from the aggregated averages (a lighter test than user-level data)." if SYS_SRC == "aggregates" else ""))
        show = st.radio("Show", ["All arrows", "Supported by data", "Hypotheses"], horizontal=True, key="show_arrows")
        HW, HH = 1.2, 0.5
        fig = go.Figure()
        for k_, n_ in NODES.items():
            fill, line = KIND[n_["kind"]]; x_, y_ = n_["xy"]
            fig.add_shape(type="rect", x0=x_ - HW, x1=x_ + HW, y0=y_ - HH, y1=y_ + HH, fillcolor=fill, layer="below",
                          line=dict(color=line, width=2, dash="dash" if n_["kind"] == "ext" else "solid"))
            fig.add_annotation(x=x_, y=y_, text=n_["label"], showarrow=False, font=dict(size=12, color=INK), align="center")
        lx, ly, ltxt, lcol, lhov = [], [], [], [], []
        for eid, s_, d_, sign, why, nodata in EDGES:
            status, ev, strength = res[eid]
            if (show == "Supported by data" and status != "Supported") or (show == "Hypotheses" and status == "Supported"): continue
            a_, b_ = NODES[s_]["xy"], NODES[d_]["xy"]; p0, p1 = edge_pt(a_, b_, HW, HH), edge_pt(b_, a_, HW, HH)
            colr = CYAN_D if status == "Supported" else GREY; w = {0: 2.2, 1: 2.6, 2: 3.8, 3: 5.2}[strength]
            if status == "Supported":
                tail = p0
            else:   # dashed line, then a short solid piece that carries the arrow head
                tail = (p0[0] + 0.8 * (p1[0] - p0[0]), p0[1] + 0.8 * (p1[1] - p0[1]))
                fig.add_trace(go.Scatter(x=[p0[0], tail[0]], y=[p0[1], tail[1]], mode="lines", line=dict(color=colr, width=w, dash="dash"),
                                         hoverinfo="skip", showlegend=False))
            fig.add_annotation(x=p1[0], y=p1[1], ax=tail[0], ay=tail[1], xref="x", yref="y", axref="x", ayref="y", text="", showarrow=True,
                               arrowhead=2, arrowsize=1.2, arrowwidth=w, arrowcolor=colr)
            t_ = LABEL_T.get(eid, 0.5)
            lx.append(p0[0] + t_ * (p1[0] - p0[0])); ly.append(p0[1] + t_ * (p1[1] - p0[1])); ltxt.append(sign); lcol.append(colr)
            lhov.append(f"<b>{SHORT[s_]} → {SHORT[d_]}</b> ({sign})<br>{status}<br>{ev}")
        fig.add_trace(go.Scatter(x=lx, y=ly, mode="markers+text", text=ltxt, textfont=dict(size=16, color=lcol),
                                 marker=dict(size=26, color="#FFFFFF", line=dict(color=lcol, width=2.4)),
                                 hovertext=lhov, hoverinfo="text", showlegend=False))
        style(fig, 600); fig.update_layout(hoverlabel=dict(align="left"))
        fig.update_xaxes(visible=False, range=[0, 12.4], fixedrange=True); fig.update_yaxes(visible=False, range=[0, 9.1], fixedrange=True)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.markdown(f'<span class="lg"><b style="color:{CYAN_D}">━━▶</b> supported by our data</span>'
                    f'<span class="lg"><b style="color:{GREY}">╍╍▶</b> hypothesis</span>'
                    '<span class="lg"><b>+</b> more of the first means more of the second</span>'
                    '<span class="lg"><b>−</b> more of the first means less of the second</span>'
                    f'<span class="lg"><b style="color:{GREY}">┅</b> dashed box = not observed in our data</span>', unsafe_allow_html=True)
    with card():
        title("Where to see each part of the system", "Every part links to the dashboard view and to its rank among the model drivers (1 = the model looks at it first).")
        rows = []
        for k_, n_ in NODES.items():
            meas, where, feats_ = VIEWS[k_]
            rows.append({"Part of the system": SHORT[k_], "What we measure": meas, "Where to see it": where,
                         "Flip-Out model driver": rank_txt(feats_, "Flip-Out") if feats_ else "—",
                         "Flip-In model driver": rank_txt(feats_, "Flip-In") if feats_ else "—",
                         "In our data?": "No: hypothesis only" if n_["kind"] == "ext" else "Yes"})
        st.table(pd.DataFrame(rows).set_index("Part of the system"))
    with st.expander("Arrow by arrow: what the data says"):
        st.markdown('<span class="note">Correlations and quartile gaps are associations, not proof of cause. Same-month link between the two variables.</span>', unsafe_allow_html=True)
        rows = []
        for eid, s_, d_, sign, why, nodata in EDGES:
            status, ev, strength = res[eid]
            rows.append({"Arrow": f"{SHORT[s_]} → {SHORT[d_]}", "Sign": sign, "Why it could happen": why, "What our data says": ev, "Status": status})
        st.table(pd.DataFrame(rows).set_index("Arrow"))
        st.markdown('<span class="note">Blind spots: payroll, SPEI and the reasons for declines are not in our data. '
                    'The arrows that depend on them stay as hypotheses until Spin shares those fields (see tab 7, action 5).</span>', unsafe_allow_html=True)

# ================= 7. ACT =================
with t7:
    P = PER.set_index("persona")
    def pfind(kw):
        for p_ in PERSONAS:
            if kw in p_.lower(): return p_
        return None
    po, pe, pdv = pfind("oxxo"), pfind("commerce"), pfind("diverse")
    order = list(P["flip_out"].sort_values(ascending=False).index)
    def pos(p_): return (["highest", "middle", "lowest"][order.index(p_)] if len(order) == 3 else f"#{order.index(p_) + 1}") + " flip-out rate"
    def pinfo(p_):
        r_ = P.loc[p_]; return dict(rate=r_["flip_out"] * 100, share=r_["users"] / P["users"].sum() * 100, decl=r_["decl"] * 100, tx=r_["tx"], pos=pos(p_))
    _mo = MOD[(MOD["behavior"] == "Flip-Out") & (MOD["selected"] == "yes")]
    mo = _mo.iloc[0] if len(_mo) else MOD[MOD["behavior"] == "Flip-Out"].sort_values("test_pr_auc", ascending=False).iloc[0]
    _mi = MOD[(MOD["behavior"] == "Flip-In") & (MOD["selected"] == "yes")]
    roc_in = float(_mi.iloc[0]["test_roc_auc"]) if len(_mi) else float("nan")
    A = []   # action, persona, impact points (3 high), effort points (3 high), impact text, effort text
    A.append(("Contact the top 10% of the Flip-Out score every month, with a different message per persona", "All personas", 2, 1,
              f"{mo['capture10']*100:.0f}% of Flip-Out users reached, {mo['lift10']:.1f}× better than random contact", "one monthly list; model and rules already built"))
    if po:
        i_ = pinfo(po)
        A.append(("Reward the first purchase outside OXXO (small incentive)", po, 3, 1,
                  f"{i_['rate']:.0f}% of these users flip out each month ({i_['pos']}); {i_['share']:.0f}% of users", "one incentive and one rule on the target list"))
    if pe:
        i_ = pinfo(pe)
        A.append(("Fix payment declines first, then offer cashback online", pe, 2, 2,
                  f"{i_['rate']:.0f}% flip out ({i_['pos']}); {i_['decl']:.0f}% of their payments are declined, which can block any offer",
                  "needs the Risk / Payments team; decline reasons are not in the data"))
    if pdv:
        i_ = pinfo(pdv)
        A.append(("Cross-category loyalty with purchase-count goals", pdv, 2, 3,
                  f"{i_['share']:.0f}% of users making {i_['tx']:.0f} purchases a month ({i_['pos']}): protects and grows the base", "a multi-merchant program to design and fund"))
    A.append(("Close the data gaps: decline reasons, payroll flags, MXN amounts and a stricter 2-month label", "All personas", 2, 2,
              f"Turns the hypotheses on tab 6 into tests; the Flip-In model is weak today (ROC-AUC {roc_in:.2f})", "data requests to Spin's data team"))
    A.append(("Design a first non-OXXO experience in the product (first online or QR payment)", po or "All personas", 2, 3,
              "Removes the barrier for OXXO-dependent users; untested, so it waits for the pilot", "product and engineering work"))
    TIER, EFF = {3: "High", 2: "Medium", 1: "Low"}, {1: "Low", 2: "Medium", 3: "High"}
    ranked = sorted(range(len(A)), key=lambda i: (-(2 * A[i][2] - A[i][3]), A[i][3], i))
    prio = {i: ("P1 · Start now" if r_ < 2 else "P2 · Next" if r_ < 4 else "P3 · Later") for r_, i in enumerate(ranked)}
    tbl = pd.DataFrame([{"Action": A[i][0], "Target persona": A[i][1], "Expected impact": f"{TIER[A[i][2]]}: {A[i][4]}",
                         "Effort": f"{EFF[A[i][3]]}: {A[i][5]}", "Priority": prio[i]} for i in ranked])
    with card():
        title("What to do first", "Actions are built on the Flip-Out model. The Flip-In model is too weak for a campaign today, so it only guides data work.")
        st.table(tbl.set_index("Action"))
        st.markdown('<span class="note">Impact = size of the opportunity in our data (team judgment); the real effect is what the pilot below measures. '
                    'Priority = 2 × impact − effort (High = 3, Medium = 2, Low = 1); ties go to the lower effort.</span>', unsafe_allow_html=True)

    with card():
        title("Pilot: prove that the action works", "A high score says a user is likely to flip, not that a message makes them flip. Only a control group can tell the two apart.")
        pl, pr = st.columns([1.35, 1])
        with pl:
            st.markdown(f"""
- **Question:** does contacting a high-score user make them leave OXXO more than doing nothing?
- **Who:** users in the top 10% of the Flip-Out score in one month, starting with {po or 'the OXXO-Dependent persona'}.
- **Split:** random 50/50 inside each persona and score decile. *Treated* gets the persona message; *control* is not contacted.
- **Why a control:** high-score users often flip anyway, partly by mean reversion. Only the gap between treated and control is the effect of the action.
- **Measure:** Flip-Out rate and share of purchases outside OXXO, in both groups.
- **Timing:** contact in month M; read the result when the labels arrive, 2 months later.
- **Decision rule:** scale up if treated minus control is at least the smallest effect worth detecting and the 95% interval is above zero; otherwise redesign or stop.""")
        with pr:
            mde = st.slider("Smallest effect worth detecting (percentage points)", 1, 10, 3, key="mde")
            p0 = float(mo["precision10"]); p1 = min(p0 + mde / 100, 0.999)
            nd = NormalDist(); n_arm = math.ceil((nd.inv_cdf(0.975) + nd.inv_cdf(0.80)) ** 2 * (p0 * (1 - p0) + p1 * (1 - p1)) / (p1 - p0) ** 2)
            S0 = L["scores_out"]; per_month = len(S0) / max(S0["month"].nunique(), 1); list10 = max(int(per_month * 0.10), 1)
            q1, q2 = st.columns(2)
            q1.metric("Users per group", f"{n_arm:,}"); q2.metric("Users in total", f"{2 * n_arm:,}")
            st.markdown(f'<span class="note">Calculated with a 95% confidence level, 80% power and a control Flip-Out rate of {p0*100:.0f}% '
                        f'(the precision of our top 10%). In this sample one monthly top-10% list has about {list10:,} users, so the sample alone would need '
                        f'about {math.ceil(2 * n_arm / list10)} month(s); the full base (about 18 million accounts) is far larger, so one monthly list should be enough.</span>', unsafe_allow_html=True)

    # ---------- restrictions ----------
    SA = (L["scores_out"] if beh == "Flip-Out" else L["scores_in"]).sort_values("score", ascending=False)
    totA = max(int(SA["actual_event"].sum()), 1)
    capt = " / ".join(f"{SA['actual_event'].head(max(1, int(len(SA) * c / 100))).sum() / totA * 100:.0f}%" for c in (5, 10, 20, 30))
    with card():
        title("What limits us, and how the product handles it", "Five real-world restrictions and what the dashboard does about each one.")
        r1, r2 = st.columns([1.2, 1])
        with r1:
            st.markdown("**The monthly cycle**")
            st.markdown('<div class="cyc"><span>1 Data refresh</span><i>→</i><span>2 Score every user</span><i>→</i><span>3 Marketing contacts the top of the list</span>'
                        '<i>→</i><span>4 Labels arrive (+2 months)</span><i>→</i><span>5 Check quality and retrain</span></div>', unsafe_allow_html=True)
            st.markdown("**Which months have a label yet?**")
            chips = "".join(f'<span class="chip {"pend" if i >= len(MONTHS) - 2 else "ok"}">{m}{" · label pending" if i >= len(MONTHS) - 2 else ""}</span>' for i, m in enumerate(MONTHS))
            st.markdown(chips, unsafe_allow_html=True)
        with r2:
            pm = MON.groupby(["month", "persona"])["users"].sum().reset_index(); pm["share"] = pm["users"] / pm.groupby("month")["users"].transform("sum") * 100
            fig = go.Figure()
            for p_ in PERSONAS:
                d_ = pm[pm["persona"] == p_]; fig.add_trace(go.Scatter(x=d_["month"], y=d_["share"], name=short(p_), line=dict(color=PCOL[p_], width=3)))
            fig.update_yaxes(title_text="Share of users (%)")
            st.markdown("**Persona mix by month (a check that needs no labels)**")
            st.plotly_chart(style(fig, 230), width="stretch")
        LIM = pd.DataFrame([
            ("Labels arrive 2 months late", "We only learn if a flip really happened 2 months after we score.",
             "The score uses only data we already have, so the list is ready the day the data refreshes. Quality is checked with a 2-month lag (the last 2 months are marked "
             "'label pending') and the model is retrained only on months whose labels have arrived. Meanwhile the persona mix chart is watched, because it needs no labels."),
            ("Data refreshes monthly", "Behavior is seen once a month, so the list cannot react in real time.",
             "One scoring run per month, right after the refresh. Every row carries its month, and tab 5 shows the model version and the date it was saved."),
            ("Contact capacity is limited", "Marketing can reach only part of the base.",
             f"Users are ranked, not cut at a 0.5 score, so any capacity works. For {beh}, contacting 5% / 10% / 20% / 30% of users reaches {capt} of the flip users "
             "(random contact reaches the same % it contacts). Tab 4 has the slider."),
            ("Privacy must be protected", "Raw Spin data cannot leave Spin's systems.",
             "The dashboard holds only aggregated tables and anonymous user keys: no names, phones, amounts or region. The downloadable list is capped at 500 rows and only "
             "the team that holds the raw data can map a key back to a customer, inside Spin."),
            ("Some data is missing (decline reasons, payroll)", "We cannot see why a payment fails or when salaries arrive.",
             "Missing values are filled with the median, months without purchases are left out, and the decline ratio is used as a friction signal. Every arrow that depends on "
             "missing data is marked as a hypothesis on tab 6, and tab 7 (action 5) lists the data to request."),
        ], columns=["Restriction", "What it means", "How the product handles it"])
        st.table(LIM.set_index("Restriction"))
st.caption("Data: aggregated tables and anonymous user IDs from a sample of Spin users. No raw Spin data is included.")
