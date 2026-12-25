"""FuzzyLab: aplicație demonstrativă pentru modelul din referat."""
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from fuzzy_model import (TERMS, GRID, TABLE_GRID, Parameters, Tolerances,
                         ideal, model, errors, experiment, summarize, nominal_checks)

ROOT = Path(__file__).resolve().parent
COLORS = ("#1764B0", "#D97706", "#098777")
NAV = ("Simulare interactivă", "Arhitectură și model", "Analiza toleranțelor", "Validare")
ERR_NAMES = ["Eroarea max. a unui canal [mV]", "Abaterea max. ΣV [mV]", "Abaterea max. ΣI [µA]"]

st.set_page_config(page_title="FuzzyLab | Analog Fuzzification", page_icon="∿", layout="wide")
st.markdown("""
<style>
    .block-container { max-width: 1280px; padding-top: 2rem; padding-bottom: 3rem; }
    [data-testid="stSidebar"] { border-right: 1px solid #dfe7ef; }
    [data-testid="stSidebar"] h1 { font-size: 1.8rem; letter-spacing: -.045em; }
    h1 { letter-spacing: -.04em; font-weight: 720; }
    h2 { letter-spacing: -.025em; }
    [data-testid="stMetric"] { border-radius: 12px; }
    [data-testid="stMetricValue"] { font-variant-numeric: tabular-nums; }
    .stCaption { line-height: 1.5; }
    [data-testid="stMetricLabel"] { font-size: .9rem; }
    .concept-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(168px,1fr)); gap:12px; margin:4px 0 18px; }
    .term-card { background:#fff; border:1px solid #dbe5ed; border-top:4px solid var(--accent); border-radius:10px; padding:14px 16px; }
    .term-name { color:var(--accent); font-size:.8rem; font-weight:700; letter-spacing:.06em; }
    .term-main { color:#172a3d; font-size:1.75rem; font-weight:680; font-variant-numeric:tabular-nums; line-height:1.35; }
    .term-label { color:#526678; font-size:.82rem; }
    .term-secondary { color:#172a3d; font-weight:600; font-variant-numeric:tabular-nums; }
    .term-bar { height:6px; background:#e8eff4; border-radius:4px; margin-top:12px; overflow:hidden; }
    .term-bar div { height:100%; background:var(--accent); border-radius:4px; }
    @media(max-width:600px) { .block-container {padding-top:1rem;} }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("FuzzyLab")
    st.caption("Simularea unui bloc de fuzzificare analogic")
    page = st.radio("Navigare", NAV, label_visibility="collapsed")
    st.divider()
    st.markdown("**Parametrii din tema de proiectare**")
    st.markdown("Intrare: **0–2 V**  \nIeșiri: **0–1 V**  \nCurent de normalizare: **100 µA**  \nAlimentare nominală AO: **±5 V**  \nRezistențe de conversie: **10 kΩ**")
    st.divider()
    st.caption("Ana-Maria Băiașu · SD-ETTI · 2027")
    st.caption("Model matematic și comportamental, nu simulator SPICE.")


def fig_style(fig, height=380):
    fig.update_layout(
        template="plotly_white", height=height, margin=dict(l=12, r=16, t=30, b=10),
        font=dict(family="Arial, sans-serif", size=13, color="#263D50"),
        paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
        legend=dict(orientation="h", x=0, y=1.14),
        hovermode="x unified",
    )
    fig.update_xaxes(gridcolor="#E8EEF4", zeroline=False)
    fig.update_yaxes(gridcolor="#E8EEF4", zeroline=False)
    return fig


def chart(f, key):
    st.plotly_chart(f, width="stretch", key=key, theme=None, config={"displaylogo": False, "responsive": True})


def csv_bytes(frame):
    return frame.to_csv(index=False, float_format="%.12g").encode("utf-8-sig")


def sweep_frame(x, v, i):
    mu = ideal(x)
    data = {"x_V": x}
    for k, term in enumerate(TERMS):
        data[f"mu_{term}_ideal"] = mu[k]
        data[f"V_{term}_V"] = v[k]
        data[f"I_{term}_uA"] = i[k]
    data["sum_mu_ideal"] = mu.sum(axis=0)
    data["sum_V_V"] = v.sum(axis=0)
    data["sum_I_uA"] = i.sum(axis=0)
    return pd.DataFrame(data)


def term_cards(mu, v, i):
    cards = []
    for k, name in enumerate(TERMS):
        cards.append(f"""<div class="term-card" style="--accent:{COLORS[k]}">
        <div class="term-name">{name}</div>
        <div class="term-main">{v[k]:.3f} V</div>
        <div class="term-label">Grad ideal μ: <span class="term-secondary">{mu[k]:.3f}</span></div>
        <div class="term-label">Curent: <span class="term-secondary">{i[k]:.2f} µA</span></div>
        <div class="term-bar"><div style="width:{100*v[k]:.3f}%"></div></div></div>""")
    st.markdown('<div class="concept-grid">' + "".join(cards) + "</div>", unsafe_allow_html=True)


def membership_plot(x, v, selected_x, selected_v, perturbed):
    f = go.Figure()
    for k, name in enumerate(TERMS):
        f.add_scatter(x=x, y=v[k], name=name, mode="lines",
                      line=dict(color=COLORS[k], width=3), hovertemplate=f"{name}: %{{y:.4f}} V<extra></extra>")
        if perturbed:
            f.add_scatter(x=x, y=ideal(x)[k], mode="lines", name=f"{name} nominal",
                          line=dict(color=COLORS[k], width=1.4, dash="dot"), opacity=.65,
                          hovertemplate=f"{name} nominal: %{{y:.4f}} V<extra></extra>")
        f.add_scatter(x=[selected_x], y=[selected_v[k]], mode="markers", showlegend=False,
                      marker=dict(color=COLORS[k], size=10, line=dict(color="white", width=1.5)),
                      hoverinfo="skip")
    f.add_vline(x=selected_x, line_color="#44566A", line_dash="dash", line_width=1.5)
    f.update_xaxes(title="Tensiune de intrare x [V]", range=[0, 2], dtick=.25)
    f.update_yaxes(title="Tensiune de ieșire [V]", range=[-.03, 1.07], dtick=.25)
    return fig_style(f, 395)


def current_plot(x, i, selected_x):
    f = go.Figure()
    for k, name in enumerate(TERMS):
        f.add_scatter(x=x, y=i[k], mode="lines", name=name, line=dict(color=COLORS[k], width=2.3))
    f.add_scatter(x=x, y=i.sum(axis=0), mode="lines", name="ΣI", line=dict(color="#283F54", dash="dash", width=2))
    f.add_hline(y=100, line_color="#9BA9B6", line_dash="dot", line_width=1)
    f.add_vline(x=selected_x, line_color="#44566A", line_dash="dash", line_width=1)
    f.update_xaxes(title="Tensiune de intrare [V]", range=[0,2], dtick=.5)
    f.update_yaxes(title="Curent [µA]", rangemode="tozero")
    return fig_style(f, 330)


def number_error(label, key, low, high, step, unit):
    return st.number_input(f"{label} [{unit}]", min_value=float(low), max_value=float(high),
                           value=0.0, step=float(step), key=key, format="%.3f")


if page == NAV[0]:
    st.title("Simulare interactivă")
    st.caption("Modifică tensiunea de intrare pentru a calcula gradele de apartenență, tensiunile și curenții celor trei canale.")
    left, right = st.columns([2, 1], gap="large")
    with right:
        mode = st.radio("Regim de simulare", ["Nominal", "Cu abateri"], horizontal=True)
        x0 = st.slider("Tensiune de intrare x [V]", 0.0, 2.0, 0.75, step=0.01, format="%.2f")
        params = Parameters()
        if mode == "Cu abateri":
            with st.expander("Parametrii modelului", expanded=True):
                ref = number_error("Abatere referință", "ref", -10, 10, .1, "mV")
                rg = tuple(number_error(f"Rampă {k} — eroare câștig", f"rg{k}", -2, 2, .05, "%") for k in (1, 2))
                ro = tuple(number_error(f"Rampă {k} — offset", f"ro{k}", -10, 10, .1, "mV") for k in (1, 2))
                st.caption("Abateri ale canalelor de ieșire")
                hg, eo, rr = [], [], []
                for t in TERMS:
                    with st.container(border=True):
                        st.markdown(f"**{t}**")
                        hg.append(number_error("Câștig", f"hg{t}", -2, 2, .05, "%"))
                        eo.append(number_error("Offset", f"eo{t}", -10, 10, .1, "mV"))
                        rr.append(number_error("Rezistență", f"rr{t}", -2, 2, .05, "%"))
                params = Parameters(rg, ro, tuple(hg), tuple(eo), tuple(rr), ref)
        mu0 = ideal([x0])[:, 0]
        v0, i0 = params.evaluate([x0])
        v0, i0 = v0[:, 0], i0[:, 0]
        term_cards(mu0, v0, i0)
        a,b = st.columns(2)
        a.metric("ΣV", f"{v0.sum():.4f} V", border=True)
        b.metric("ΣI", f"{i0.sum():.3f} µA", border=True)
        if abs(v0.sum()-1) < 1e-12 and abs(i0.sum()-100) < 1e-9:
            st.success("Normalizare nominală la intrarea selectată.")
        else:
            st.info(f"Abatere ΣV: {(v0.sum()-1)*1000:+.3f} mV · Abatere ΣI: {i0.sum()-100:+.3f} µA.")
        st.caption("Tensiunile sunt exprimate pe scala nominală 1 V. În regimul cu abateri, acestea nu reprezintă probabilități.")
    v, i = params.evaluate(GRID)
    with left:
        st.subheader("Caracteristicile de transfer")
        chart(membership_plot(GRID, v, x0, v0, mode == "Cu abateri"), "membership")
        st.subheader("Curenții de ieșire")
        chart(current_plot(GRID, i, x0), "current")
    st.divider()
    st.subheader("Verificarea pe întregul domeniu")
    errs = errors(GRID, v, i)
    for c, name, value, unit in zip(st.columns(3), ERR_NAMES, errs, ["mV","mV","µA"]):
        c.metric(name.split(" [")[0], f"{value:.3f} {unit}", border=True)
    st.subheader("Rezultate la pasul impus de 0,25 V")
    vt, it = params.evaluate(TABLE_GRID)
    table = sweep_frame(TABLE_GRID, vt, it)
    visible = ["x_V", "mu_MIC_ideal", "mu_MEDIU_ideal", "mu_MARE_ideal", "V_MIC_V", "V_MEDIU_V", "V_MARE_V",
               "I_MIC_uA", "I_MEDIU_uA", "I_MARE_uA", "sum_mu_ideal", "sum_V_V", "sum_I_uA"]
    labels = ["x [V]", "μ MIC", "μ MEDIU", "μ MARE", "V MIC [V]", "V MEDIU [V]", "V MARE [V]",
              "I MIC [µA]", "I MEDIU [µA]", "I MARE [µA]", "Σμ ideal", "ΣV [V]", "ΣI [µA]"]
    display = table[visible].rename(columns=dict(zip(visible, labels)))
    st.dataframe(display.round(4), hide_index=True, width="stretch")
    d1, d2 = st.columns(2)
    d1.download_button("Descarcă cele 9 puncte (CSV)", data=csv_bytes(table), file_name="fuzzy_puncte_025V.csv", mime="text/csv")
    d2.download_button("Descarcă baleiajul complet (CSV)", data=csv_bytes(sweep_frame(GRID,v,i)), file_name="fuzzy_baleiaj_2001.csv", mime="text/csv")

elif page == NAV[1]:
    st.title("Arhitectură și model")
    st.caption("Soluție de principiu pentru funcțiile de apartenență, pe baza amplificatoarelor operaționale.")
    st.subheader("Blocul de fuzzificare")
    st.image(str(ROOT/"assets/fuzzificator.png"), width="stretch")
    with st.container(border=True):
        st.latex(r"C_{V_R}(y)=\min(V_R,\max(0,y)),\qquad V_R=1\ \mathrm{V}")
        st.latex(r"u=C_{V_R}(x),\quad v=C_{V_R}(x-V_R)")
        st.latex(r"V_{MIC}=V_R-u,\quad V_{MEDIU}=u-v,\quad V_{MARE}=v")
        st.latex(r"\sum V_i=V_R,\qquad I_i=V_i/R_I,\quad R_I=10\ \mathrm{k}\Omega")
    st.caption("Relația de conversie presupune o ieșire bufferizată conectată prin rezistența de 10 kΩ la un nod menținut la 0 V (masă virtuală).")
    left,right=st.columns([1.1,1], gap="large")
    with left:
        st.subheader("Amplificator diferențial")
        st.image(str(ROOT/"assets/amplificator_diferential.png"), width="stretch")
        st.latex(r"V_o=K(V_2-V_1),\quad K=\frac{R_2}{R_1}=\frac{R_4}{R_3}=1")
        st.caption("Schemă funcțională ideală; alimentarea și decuplarea nu sunt reprezentate.")
    with right:
        st.subheader("Etajele circuitului")
        st.dataframe(pd.DataFrame([
            ["A₁","Rampă limitată","u = C(x)"],
            ["A₂","Diferență și limitare","v = C(x − 1 V)"],
            ["A₃","Diferență","1 V − u"],
            ["A₄","Diferență","u − v"],
            ["A₅","Buffer","v"],
        ],columns=["Bloc","Operație","Ieșire"]),hide_index=True,width="stretch")
        st.markdown("Rezistențe nominale în amplificatorul diferențial: **4 × 10 kΩ**. Amplificator candidat: **OPAx197**, conform referatului. Alimentare: ±5 V.")
    st.divider()
    st.subheader("Încadrarea în regulatorul fuzzy")
    st.image(str(ROOT/"assets/regulator.png"), width="stretch")
    st.caption("Aplicația simulează numai etapa de fuzzificare. Inferența, regulile, defuzzificarea și procesul controlat nu sunt implementate.")
    st.subheader("Forme clasice ale funcțiilor de apartenență")
    a,b=st.columns(2)
    a.image(str(ROOT/"assets/functii_liniare.png"),caption="Triunghiulară și trapezoidală",width="stretch")
    b.image(str(ROOT/"assets/functii_netede.png"),caption="Gaussiană și sigmoidale S/Z",width="stretch")
    st.info("Modelul de fuzzificare analogică utilizează aproximări liniare pe porțiuni ale funcțiilor de tip S și Z. Reprezentările funcțiilor gaussiene și sigmoidale constituie referințe teoretice și nu sunt utilizate în simularea numerică a circuitului.")

elif page == NAV[2]:
    st.title("Analiza toleranțelor")
    st.caption("Experiment Monte Carlo, cu distribuții uniforme independente și maxime absolute calculate pe 2.001 puncte.")
    st.markdown("**Configurează experimentul**")
    with st.form("mc_config"):
        a,b,c=st.columns(3)
        n=a.number_input("Număr de realizări",min_value=100,max_value=5000,value=1000,step=100)
        seed=b.number_input("Seed",min_value=0,max_value=2147483647,value=42,step=1)
        gain=c.number_input("Toleranță câștig [%]",min_value=0.0,max_value=2.0,value=0.2,step=.05,format="%.2f")
        a,b,c=st.columns(3)
        offset=a.number_input("Toleranță offset [mV]",min_value=0.0,max_value=10.0,value=1.0,step=.1,format="%.2f")
        ref=b.number_input("Toleranță referință [mV]",min_value=0.0,max_value=10.0,value=1.0,step=.1,format="%.2f")
        resistor=c.number_input("Toleranță rezistență [%]",min_value=0.0,max_value=2.0,value=.1,step=.05,format="%.2f")
        submitted=st.form_submit_button("Rulează simularea",type="primary")
    @st.cache_data(show_spinner=False)
    def run_mc(n,seed,gain,offset,ref,resistor):
        return experiment(n,seed,Tolerances(gain,offset,ref,resistor))
    # Keep displayed output tied to the last submitted settings, even if an input is edited.
    if submitted or "mc_run" not in st.session_state:
        st.session_state.mc_run = (int(n),int(seed),float(gain),float(offset),float(ref),float(resistor)) if submitted else (1000,42,.2,1.,1.,.1)
    run=st.session_state.mc_run
    with st.spinner("Se calculează distribuțiile..."):
        dat=run_mc(*run)
    st.caption(f"Rezultatul afișat: {run[0]:,} realizări, seed {run[1]}; câștig ±{run[2]:g}%, offset ±{run[3]:g} mV, referință ±{run[4]:g} mV, rezistență ±{run[5]:g}%.")
    summary=summarize(dat)
    for c,name,row,unit in zip(st.columns(3),ERR_NAMES,summary,["mV","mV","µA"]):
        c.metric(f"P95 — {name.split(' [')[0]}",f"{row[1]:.3f} {unit}",border=True)
    st.subheader("Distribuțiile abaterilor maxime")
    for col,k in zip(st.columns(3),range(3)):
        with col:
            f=go.Figure(go.Histogram(x=dat[:,k],nbinsx=25,marker=dict(color=COLORS[k],line=dict(color="white",width=.7)),hovertemplate="Interval: %{x:.4f}<br>Realizări: %{y}<extra></extra>"))
            f.add_vline(x=summary[k,0],line_color="#34465a",line_width=2,annotation_text="Mediană",annotation_position="top left")
            f.add_vline(x=summary[k,1],line_color="#C15C08",line_dash="dash",line_width=2,annotation_text="P95",annotation_position="top right")
            f.update_layout(showlegend=False,hovermode="closest")
            f.update_xaxes(title=ERR_NAMES[k])
            f.update_yaxes(title="Realizări",rangemode="tozero")
            chart(fig_style(f,300),f"hist{k}")
    df=pd.DataFrame(summary,columns=["Mediană","P95","Maxim observat"])
    df.insert(0,"Indicator",ERR_NAMES)
    st.subheader("Rezumatul experimentului")
    st.dataframe(df.round(3),hide_index=True,width="stretch")
    raw=pd.DataFrame(dat,columns=["max_channel_error_mV","max_sum_voltage_error_mV","max_sum_current_error_uA"])
    raw.insert(0,"trial",np.arange(1,len(raw)+1))
    for label,value in zip(["n","seed","gain_pct","offset_mV","reference_mV","resistance_pct"],run):raw[label]=value
    d1,d2=st.columns(2)
    d1.download_button("Descarcă toate realizările (CSV)",data=csv_bytes(raw),file_name="fuzzy_monte_carlo.csv",mime="text/csv")
    d2.download_button("Descarcă rezumatul (CSV)",data=csv_bytes(df),file_name="fuzzy_monte_carlo_rezumat.csv",mime="text/csv")
    st.info("P95 reprezintă, pentru fiecare indicator, valoarea care nu este depășită de aproximativ 95% dintre abaterile maxime simulate. Rezultatele caracterizează modelul de toleranțe analizat și nu constituie limite garantate sau măsurători experimentale. Caracteristicile electrice reale ale componentelor semiconductoare, zgomotul electronic, răspunsul dinamic și influența temperaturii nu sunt incluse explicit în modelul de simulare.")

else:
    st.title("Validarea cerințelor")
    st.caption("Verificarea modelului nominal pe 2.001 de puncte, cu pasul de 1 mV. Calcul analitic și verificare numerică.")
    checks=nominal_checks()
    passed=sum(r[3] for r in checks)
    c1,c2,c3=st.columns(3)
    c1.metric("Criterii îndeplinite",f"{passed}/{len(checks)}",border=True)
    c2.metric("Puncte de validare","2.001",border=True)
    c3.metric("Pas de baleiaj","1 mV",border=True)
    if passed == len(checks):st.success(f"Validarea numerică confirmă îndeplinirea tuturor celor {len(checks)} criterii evaluate pentru modelul nominal.")
    else:st.error("Modelul nominal nu îndeplinește toate criteriile de validare numerică.")
    data=pd.DataFrame([(a,b,c,"PASS" if ok else "FAIL") for a,b,c,ok in checks],
                      columns=["Criteriu","Cerință","Rezultat numeric","Stare"])
    st.dataframe(data,hide_index=True,width="stretch")
    st.subheader("Demonstrația algebrică")
    c1,c2=st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("**0 ≤ x ≤ 1 V**")
            st.latex(r"\mu_{MIC}=1-z,\quad \mu_{MEDIU}=z,\quad \mu_{MARE}=0")
            st.latex(r"\sum_i\mu_i=(1-z)+z+0=1")
    with c2:
        with st.container(border=True):
            st.markdown("**1 ≤ x ≤ 2 V**")
            st.latex(r"\mu_{MIC}=0,\quad \mu_{MEDIU}=2-z,\quad \mu_{MARE}=z-1")
            st.latex(r"\sum_i\mu_i=0+(2-z)+(z-1)=1")
    st.caption("z = x/(1 V), variabilă adimensională. Intersecțiile sunt la 0,5 V și 1,5 V, ambele la μ = 0,5.")
    st.subheader("Tabel de referință – model nominal")
    nominal=ideal(TABLE_GRID)
    f=pd.DataFrame({"x [V]":TABLE_GRID,"μ MIC":nominal[0],"μ MEDIU":nominal[1],"μ MARE":nominal[2],
                    "Σμ":nominal.sum(axis=0),"I MIC [µA]":100*nominal[0],"I MEDIU [µA]":100*nominal[1],"I MARE [µA]":100*nominal[2],"ΣI [µA]":100*nominal.sum(axis=0)})
    st.dataframe(f,hide_index=True,width="stretch")
    st.download_button("Descarcă raportul verificărilor (CSV)",data=csv_bytes(data),file_name="fuzzy_validare.csv",mime="text/csv")
    st.info("Verificarea confirmă modelul matematic și comportamental nominal. Pentru validarea unui montaj fizic sunt necesare simularea circuitului și măsurători.")
