"""
2. lépés: elemzés. Bemenet: minta.csv (az 1_adatok.py kimenete).
A raw/transfers.csv-ből csak a 4.6.2 két átigazolási példájának díját olvassa be.
Kimenet: táblázatok (CSV), ábrák (PNG) és az osszegzes.json az eredmenyek/ mappában.
Futtatás: python 2_elemzes.py minta.csv raw eredmenyek

A modellek (OLS, a függő változó a piaci érték természetes logaritmusa):
  M1 – pályán mért teljesítmény:  játékidő, gól (bünt. nélkül), gólpassz, xG (bünt. nélkül), xA
  M2 – pályán kívüli tényezők:    életkor, életkor², FIFA top 20 nemzet, klub bajnoki helyezése
  M3 – a kettő együtt
Mindhárom modellben szerepelnek szezon-dummyk (a piaci árszint változása miatt).
A standard hibák játékosonként klaszterezettek (ugyanaz a játékos több szezonban is szerepel).
Az utólagos ellenőrzéshez (2. kérdés) az eltérést jövőbeli adatok nélkül számolja: egy szezon eltérését
az adott szezonnal bezárólag újrabecsült M3 modell adja.
"""
import sys
import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from adjustText import adjust_text          # névcímkék elrendezése az ábrán

TIZEDESVESSZO = FuncFormatter(lambda x, _: f"{x:g}".replace(".", ","))   # magyar tizedesjel

BE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("minta.csv")
RAW = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("raw")
KI = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("eredmenyek")
KI.mkdir(exist_ok=True)

KEK, NARANCS, SZURKE = "#2a78d6", "#eb6834", "#9a9893"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#52514e",
                     "axes.labelcolor": "#0b0b0b", "xtick.color": "#52514e",
                     "ytick.color": "#52514e", "figure.dpi": 200})

# --- Adatok ------------------------------------------------------------------
d = pd.read_csv(BE)
d["ln_ertek"] = np.log(d.ertek)
d["meccs"] = d.perc / 90                 # játékidő 90 perces egységben
d["kor2"] = d.kor ** 2
d["m_eur"] = d.ertek / 1e6

PALYAN = "meccs + npg + golpassz + npxg + xa"
KIVUL = "kor + kor2 + top20 + helyezes"
MODELLEK = {
    "M1": f"ln_ertek ~ {PALYAN} + C(szezon)",
    "M2": f"ln_ertek ~ {KIVUL} + C(szezon)",
    "M3": f"ln_ertek ~ {PALYAN} + {KIVUL} + C(szezon)",
}
NEVEK = {"meccs": "Játékidő (90 perc)", "npg": "Gól (büntető nélkül)", "golpassz": "Gólpassz",
         "npxg": "npxG", "xa": "xA", "kor": "Életkor", "kor2": "Életkor²",
         "top20": "FIFA top 20 nemzet", "helyezes": "Klub bajnoki helyezése",
         "Intercept": "Konstans"}


def becsles(formula, adat):
    return smf.ols(formula, adat).fit(cov_type="cluster", cov_kwds={"groups": adat.player_id})


eredm = {k: becsles(f, d) for k, f in MODELLEK.items()}
m3 = eredm["M3"]
osszegzes = {}

# --- 1. táblázat: minta szezon és poszt szerint ------------------------------
t1 = pd.crosstab(d.szezon, d.poszt, margins=True, margins_name="Összesen")
t1.to_csv(KI / "t1_minta.csv")

# --- 3. táblázat: leíró statisztikák -----------------------------------------
valt = {"m_eur": "Piaci érték (millió €)", "perc": "Játékidő (perc)", "npg": "Gól (bünt. nélkül)",
        "golpassz": "Gólpassz", "npxg": "npxG", "xa": "xA", "kor": "Életkor (év)",
        "fifa_hely": "FIFA-helyezés", "helyezes": "Klub bajnoki helyezése"}
t2 = d[list(valt)].describe().T[["mean", "50%", "std", "min", "max"]]
t2.index = [valt[i] for i in t2.index]
t2.columns = ["Átlag", "Medián", "Szórás", "Min.", "Max."]
t2.round(2).to_csv(KI / "t2_leiro.csv")
osszegzes["n"] = len(d)
osszegzes["jatekosok"] = int(d.player_id.nunique())
osszegzes["top20_arany"] = round(d.top20.mean(), 3)
osszegzes["angol_n"] = int((d.allampolgarsag == "England").sum())
osszegzes["orszagok"] = int(d.allampolgarsag.nunique())

# --- 4. táblázat: regressziós eredmények -------------------------------------
def csillag(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""


sorok = []
for v in ["meccs", "npg", "golpassz", "npxg", "xa", "kor", "kor2", "top20", "helyezes", "Intercept"]:
    sor = {"Változó": NEVEK[v]}
    for k, m in eredm.items():
        if v in m.params:
            sor[k] = f"{m.params[v]:.4f}{csillag(m.pvalues[v])}"
            sor[k + " (se)"] = f"({m.bse[v]:.4f})"
        else:
            sor[k], sor[k + " (se)"] = "", ""
    sorok.append(sor)
for nev, fv in [("R²", lambda m: f"{m.rsquared:.3f}"), ("Korrigált R²", lambda m: f"{m.rsquared_adj:.3f}"),
                ("Megfigyelések", lambda m: f"{int(m.nobs)}")]:
    sorok.append({"Változó": nev, **{k: fv(m) for k, m in eredm.items()}})
pd.DataFrame(sorok).to_csv(KI / "t3_regresszio.csv", index=False)

osszegzes["r2"] = {k: round(m.rsquared, 3) for k, m in eredm.items()}
osszegzes["r2_adj"] = {k: round(m.rsquared_adj, 3) for k, m in eredm.items()}
osszegzes["r2_csak_szezon"] = round(smf.ols("ln_ertek ~ C(szezon)", d).fit().rsquared, 3)
osszegzes["M3_hatas_szazalek"] = {v: round(100 * (np.exp(m3.params[v]) - 1), 1)
                                  for v in ["meccs", "npg", "golpassz", "npxg", "xa", "top20", "helyezes"]}
osszegzes["M1_hatas_szazalek"] = {v: round(100 * (np.exp(eredm["M1"].params[v]) - 1), 1)
                                  for v in ["meccs", "npg", "golpassz", "npxg", "xa"]}
osszegzes["M3_p"] = {v: round(m3.pvalues[v], 4) for v in m3.params.index}
osszegzes["kor_csucs"] = round(-m3.params["kor"] / (2 * m3.params["kor2"]), 1)

# F-próba: a pályán mért változók együttes szignifikanciája M3-ban
f_proba = m3.f_test("meccs = 0, npg = 0, golpassz = 0, npxg = 0, xa = 0")
osszegzes["palyan_F"] = {"F": round(float(np.squeeze(f_proba.fvalue)), 2), "p": float(f_proba.pvalue)}
# F-próba: a pályán kívüli tényezők együttes szignifikanciája M3-ban
f_kivul = m3.f_test("kor = 0, kor2 = 0, top20 = 0, helyezes = 0")
osszegzes["kivul_F"] = {"F": round(float(np.squeeze(f_kivul.fvalue)), 2), "p": float(f_kivul.pvalue)}
# a szezon-dummyk az M3-ban százalékként (viszonyítási alap: 2022/23)
osszegzes["M3_szezon_szazalek"] = {v: round(100 * (np.exp(m3.params[v]) - 1), 1)
                                   for v in m3.params.index if v.startswith("C(szezon)")}

# 1. melléklet (13. és 14. táblázat): korrelációk és VIF a teljesítménymutatókra
kor_m = d[["meccs", "npg", "golpassz", "npxg", "xa"]].corr().round(2)
kor_m.index = kor_m.columns = [NEVEK[c] for c in kor_m.columns]
kor_m.to_csv(KI / "m1_korrelacio.csv")
X = m3.model.exog
vif = pd.Series([variance_inflation_factor(X, i) for i in range(X.shape[1])],
                index=m3.model.exog_names).drop(["Intercept"]).filter(regex="^(?!C\\()")
vif = vif.drop(["kor", "kor2"])   # a négyzetes tag miatt az életkor VIF-je értelemszerűen magas
vif.index = [NEVEK[i] for i in vif.index]
vif.round(2).to_csv(KI / "m2_vif.csv", header=["VIF"])

# --- 2. kérdés: alulárazottság (reziduum) és utólagos ellenőrzés -------------
d["becsult"] = np.exp(m3.fittedvalues)
d["rez"] = m3.resid                       # ln(tényleges) − ln(becsült); negatív = alulárazott
d["elteres_szazalek"] = 100 * (np.exp(d.rez) - 1)
d["kov_valt"] = np.log(d.ertek_kov) - d.ln_ertek

# 5. és 6. táblázat: a 2025/26-os szezon leginkább alul- és túlárazott tíz-tíz játékosa
legalul = (d[d.szezon == "2025/26"].sort_values("rez").head(10)
           [["jatekos", "klub", "poszt", "kor", "npg", "golpassz", "xa", "m_eur", "becsult", "elteres_szazalek"]])
legalul["becsult"] = legalul.becsult / 1e6
legalul.round(1).to_csv(KI / "t4_alularazott_2025_26.csv", index=False)
legfelul = (d[d.szezon == "2025/26"].sort_values("rez", ascending=False).head(10)
            [["jatekos", "klub", "poszt", "kor", "npg", "golpassz", "xa", "m_eur", "becsult", "elteres_szazalek"]])
legfelul["becsult"] = legfelul.becsult / 1e6
legfelul.round(1).to_csv(KI / "t4b_tularazott_2025_26.csv", index=False)

# Utólagos ellenőrzés jövőbeli adatok nélkül: egy szezon eltérését csak az addig ismert adatokból
# számoljuk, vagyis az M3 modellt az adott szezonnal bezárólag becsüljük újra (2022/23-ra csak abból).
# A 2025/26-os szezonnál ez megegyezik a teljes mintán becsült modellel.
d["rez_elore"] = np.nan
for ev in sorted(d.ev.unique()):
    eddig = d[d.ev <= ev]
    keplet = MODELLEK["M3"] if eddig.szezon.nunique() > 1 else MODELLEK["M3"].replace(" + C(szezon)", "")
    m = smf.ols(keplet, eddig).fit()
    d.loc[d.ev == ev, "rez_elore"] = d.ln_ertek[d.ev == ev] - m.predict(d[d.ev == ev])

v = d.dropna(subset=["kov_valt"]).copy()
v["rez"] = v.rez_elore                                     # az ellenőrzés ezt az eltérést használja
v["elteres_szazalek"] = 100 * (np.exp(v.rez) - 1)
v["becsult"] = v.ertek * np.exp(-v.rez)
# harmadok a rangsor alapján: így a besorolás minden gépen ugyanaz (a pd.qcut határa itt pontosan
# egy-egy megfigyelésre esik, és a gépenként eltérő kerekítés miatt a határeset máshová kerülhetne)
n = len(v)
v["csoport"] = pd.cut(v.rez.rank(method="first"), [0, 1 + (n - 1) / 3, 1 + 2 * (n - 1) / 3, n],
                      labels=["Alulárazott harmad", "Középső harmad", "Túlárazott harmad"])
t5 = v.groupby("csoport", observed=True).agg(n=("rez", "size"), atl_elteres=("elteres_szazalek", "mean"),
                                             kov_valt=("kov_valt", "mean"))
t5["kov_valt_szazalek"] = 100 * (np.exp(t5.kov_valt) - 1)
t5.round(1).to_csv(KI / "t5_validalas.csv")
mv = smf.ols("kov_valt ~ rez + C(szezon)", v).fit(cov_type="cluster", cov_kwds={"groups": v.player_id})
kiesett = d[(d.ev < 2025) & d.kov_valt.isna()]
osszegzes["validalas"] = {"n": len(v), "kiesett": len(kiesett), "kiesettek_atl_rez": round(kiesett.rez_elore.mean(), 2),
                          "b_rez": round(mv.params["rez"], 3), "p": float(mv.pvalues["rez"]),
                          "harmadok_szazalek": t5.kov_valt_szazalek.round(1).to_dict(),
                          # ugyanez számtani átlaggal (a fenti a logaritmikus változások átlaga, vagyis mértani átlag)
                          "harmadok_szazalek_szamtani": (100 * (v.ertek_kov / v.ertek - 1)).groupby(v.csoport, observed=True)
                                                        .mean().round(1).to_dict(),
                          "teljes_szazalek": round(100 * (np.exp(v.kov_valt.mean()) - 1), 1),
                          "teljes_szazalek_szamtani": round(100 * (v.ertek_kov / v.ertek - 1).mean(), 1)}
fiatal = v[v.kor <= 26]
mvf = smf.ols("kov_valt ~ rez + C(szezon)", fiatal).fit(cov_type="cluster", cov_kwds={"groups": fiatal.player_id})
osszegzes["validalas_26_alatt"] = {"n": len(fiatal), "b_rez": round(mvf.params["rez"], 3), "p": float(mvf.pvalues["rez"])}
# Kiegészítő ellenőrzés: a mostani érték az eltérésben és az értékváltozásban is szerepel (ellentétes
# előjellel). Itt a következő értéket a mostani és a becsült érték külön-külön magyarázza, így a két
# magyarázó változónak nincs közös tagja.
v["ln_becsult"] = v.ln_ertek - v.rez
v["ln_kov"] = np.log(v.ertek_kov)
mk = smf.ols("ln_kov ~ ln_ertek + ln_becsult + C(szezon)", v).fit(cov_type="cluster", cov_kwds={"groups": v.player_id})
osszegzes["validalas_kozos_tag_nelkul"] = {"b_mostani": round(mk.params["ln_ertek"], 3),
                                          "b_becsult": round(mk.params["ln_becsult"], 3),
                                          "p_becsult": float(mk.pvalues["ln_becsult"])}

# --- 3. kérdés: nemzetiség – alapeset és robusztussági változatok ------------
d["top10"] = (d.fifa_hely <= 10).astype(int)
d["ln_fifa"] = np.log(d.fifa_hely)
alap = f"ln_ertek ~ {PALYAN} + kor + kor2 + helyezes + C(szezon)"
nem_angol = d[d.allampolgarsag != "England"]
valtozatok = [("Alapmodell (M3): FIFA top 20 nemzet", alap + " + top20", d, "top20"),
              ("FIFA top 10 nemzet", alap + " + top10", d, "top10"),
              ("FIFA-helyezés logaritmusa", alap + " + ln_fifa", d, "ln_fifa"),
              ("Angol játékosok nélkül: top 20", alap + " + top20", nem_angol, "top20"),
              ("Erling Haaland nélkül: top 20", alap + " + top20", d[d.jatekos != "Erling Haaland"], "top20")]
t6 = []
for nev, f, adat, valtozo in valtozatok:
    m = becsles(f, adat)
    t6.append({"Specifikáció": nev, "Együttható": round(m.params[valtozo], 3),
               "Különbség (%)": round(100 * (np.exp(m.params[valtozo]) - 1), 1),
               "p-érték": round(m.pvalues[valtozo], 3),
               "95% KI (%)": " – ".join(f"{100 * (np.exp(x) - 1):.1f}" for x in m.conf_int().loc[valtozo]),
               "N": int(m.nobs)})
pd.DataFrame(t6).to_csv(KI / "t6_nemzetiseg.csv", index=False)
osszegzes["nemzetiseg"] = t6
nyers = d.groupby("top20").agg(n=("ertek", "size"), median_ertek=("m_eur", "median"),
                               npg=("npg", "mean"), xa=("xa", "mean"), helyezes=("helyezes", "mean"),
                               kor=("kor", "mean"))
nyers.round(2).to_csv(KI / "t6b_csoportok.csv")
osszegzes["nyers_csoportok"] = nyers.round(2).to_dict(orient="index")

# Szoboszlai Dominik
sz = d[d.jatekos == "Dominik Szoboszlai"].copy()
sz["becsult_top20"] = sz.becsult * np.exp(m3.params["top20"])   # ha top 20 nemzet játékosa lenne
t7 = sz[["szezon", "klub", "helyezes", "fifa_hely", "kor", "perc", "npg", "golpassz", "npxg", "xa",
         "m_eur", "becsult", "becsult_top20", "elteres_szazalek"]].copy()
t7["becsult"] /= 1e6
t7["becsult_top20"] /= 1e6
t7.round(2).to_csv(KI / "t7_szoboszlai.csv", index=False)
# Szoboszlai helye a szezonon belül tényleges érték, becsült érték és eltérés szerint
sz_rang = []
for _, r in sz.iterrows():
    s = d[d.szezon == r.szezon]
    sz_rang.append({"szezon": r.szezon, "ertek_rang": int((s.ertek > r.ertek).sum() + 1),
                    "becsult_rang": int((s.becsult > r.becsult).sum() + 1),
                    "rez_rang": int((s.rez > r.rez).sum() + 1), "n": len(s),
                    "nagyobb_tobblet_szazalek": round(100 * (s.rez > r.rez).mean())})
osszegzes["szoboszlai_rang"] = sz_rang

# --- 2. kérdés a gyakorlatban: a 2024/25-ös lista egy évvel később (7. táblázat) ---
a = v[v.ev == 2024].copy()                     # a jövőbeli adatok nélküli eltéréssel
a["becsult_m_eur"] = a.becsult / 1e6
a["ertek_2026"] = a.ertek_kov / 1e6
a["valtozas_szazalek"] = 100 * (np.exp(a.kov_valt) - 1)
lista = pd.concat([a.nsmallest(5, "rez"), a.nlargest(5, "rez")])
t8_oszlopok = ["jatekos", "klub", "kor", "m_eur", "becsult_m_eur", "elteres_szazalek", "ertek_2026", "valtozas_szazalek"]
lista[t8_oszlopok].round(1).to_csv(KI / "t8_lista_2024_25.csv", index=False)

# --- 4.6.2: költségkeretes használat (17. táblázat) -----------------------------
# Egy adott értéksávban (költségkeretben) keresgélő klub a sáv leginkább alulárazott
# harmadát nézné meg. Mennyit változott ezek értéke a többiekéhez képest?
savok = {"legfeljebb 10 M€": v.m_eur <= 10, "10–25 M€": (v.m_eur > 10) & (v.m_eur <= 25),
         "25–50 M€": (v.m_eur > 25) & (v.m_eur <= 50), "50 M€ felett": v.m_eur > 50}
sorok = []
for nev, szuro in savok.items():
    s = v[szuro].copy()
    # a sáv szezononkénti rangsorának alsó harmada (egész számokkal, hogy a határeset minden gépen ugyanoda kerüljön)
    jelolt = 3 * s.groupby("szezon").rez.rank(method="first") <= s.groupby("szezon").rez.transform("size")
    jel, tobbi = s[jelolt].kov_valt, s[~jelolt].kov_valt
    sorok.append({"Értéksáv": nev, "Jelöltek (n)": len(jel), "Jelöltek: átl. változás (%)": 100 * (np.exp(jel.mean()) - 1),
                  "Jelöltek: emelkedett (%)": 100 * (jel > 0).mean(), "Többiek (n)": len(tobbi),
                  "Többiek: átl. változás (%)": 100 * (np.exp(tobbi.mean()) - 1),
                  "Többiek: emelkedett (%)": 100 * (tobbi > 0).mean()})
pd.DataFrame(sorok).round(0).to_csv(KI / "t9_koltsegkeret.csv", index=False)
olcso = v[v.m_eur <= 10]
osszegzes["olcso_idos_vagy_kieso_szazalek"] = round(100 * ((olcso.kor >= 30) | (olcso.helyezes >= 18)).mean())

# --- 4.6.2: a 2024/25-ös lista díj ellenében klubot váltó játékosai (12. táblázat) ---
atig = pd.read_csv(RAW / "transfers.csv", parse_dates=["transfer_date"])
atig = atig[(atig.transfer_fee > 0) & (atig.transfer_date >= "2025-06-01") & (atig.transfer_date <= "2025-09-05")]
dijak = atig.sort_values("transfer_date").groupby("player_id").first()
pelda = lista[lista.player_id.isin(dijak.index)].copy()
pelda["hova"] = pelda.player_id.map(dijak.to_club_name)
pelda["dij_m_eur"] = pelda.player_id.map(dijak.transfer_fee) / 1e6
kovetkezo = d[d.ev == 2025][["player_id", "perc", "npg", "golpassz"]]
pelda = pelda.merge(kovetkezo, on="player_id", how="left", suffixes=("", "_2025_26"))
pelda[["jatekos", "hova", "elteres_szazalek", "m_eur", "becsult_m_eur", "dij_m_eur", "perc", "npg", "golpassz",
       "perc_2025_26", "npg_2025_26", "golpassz_2025_26", "ertek_2026"]].round(1).to_csv(KI / "t10_ket_pelda.csv", index=False)

# --- Ábrák -------------------------------------------------------------------
# Ábra: a piaci érték eloszlása
fig, ax = plt.subplots(1, 2, figsize=(8, 3.2))
ax[0].hist(d.m_eur, bins=30, color=KEK, edgecolor="white", linewidth=1)
ax[0].set_xlabel("Piaci érték (millió €)")
ax[0].set_ylabel("Játékos-szezonok száma")
ax[0].set_title("Eredeti skálán", fontsize=10)
# ugyanaz az adat logaritmikus tengelyen: a 30 oszlop a logaritmusban egyenlő szélességű
hatarok = np.exp(np.linspace(d.ln_ertek.min(), d.ln_ertek.max(), 31)) / 1e6
ax[1].hist(d.m_eur, bins=hatarok, color=KEK, edgecolor="white", linewidth=1)
ax[1].set_xscale("log")
ax[1].set_xticks([1, 3, 10, 30, 100, 200], ["1", "3", "10", "30", "100", "200"])
ax[1].minorticks_off()
ax[1].set_xlabel("Piaci érték (millió €, logaritmikus skála)")
ax[1].set_title("Logaritmikus skálán", fontsize=10)
fig.tight_layout()
fig.savefig(KI / "abra_eloszlas.png")
plt.close(fig)

# Ábra: magyarázó erő modellenként
fig, ax = plt.subplots(figsize=(6, 3))
cimkek = ["M1\nPályán mért\nteljesítmény", "M2\nPályán kívüli\ntényezők", "M3\nEgyütt"]
ertekek = [eredm[k].rsquared for k in ["M1", "M2", "M3"]]
rudak = ax.bar(cimkek, ertekek, color=[KEK, SZURKE, NARANCS], width=0.55)
for o, e in zip(rudak, ertekek):
    ax.text(o.get_x() + o.get_width() / 2, e + 0.015, f"{e:.2f}".replace(".", ","), ha="center", fontsize=10)
ax.set_ylim(0, 1)
ax.set_ylabel("R² (magyarázott hányad)")
ax.yaxis.set_major_formatter(TIZEDESVESSZO)
ax.grid(axis="y", color="#e5e4e0", linewidth=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(KI / "abra_r2.png")
plt.close(fig)

# Ábra: tényleges és becsült érték (M3); kiemelve a 2025/26-os szezon
# leginkább alul- és túlárazott tíz-tíz játékosa (ugyanők a táblázatokban)
fig, ax = plt.subplots(figsize=(6.6, 6))
ax.scatter(d.becsult / 1e6, d.m_eur, s=13, color=SZURKE, alpha=0.4, linewidths=0,
           label="Összes játékos-szezon (2022/23–2025/26)")
utolso = d[d.szezon == "2025/26"]
cimkek = []
for csop, szin, cimke in [(utolso.nsmallest(10, "rez"), KEK, "Leginkább alulárazott 10 (2025/26)"),
                          (utolso.nlargest(10, "rez"), NARANCS, "Leginkább túlárazott 10 (2025/26)")]:
    ax.scatter(csop.becsult / 1e6, csop.m_eur, s=40, color=szin, edgecolor="white",
               linewidth=1, zorder=3, label=cimke)
    for _, r in csop.iterrows():
        nev = " ".join(r.jatekos.split()[1:]) or r.jatekos      # vezetéknév (pl. "Bruun Larsen")
        cimkek.append(ax.text(r.becsult / 1e6, r.m_eur, nev, fontsize=7, color="#0b0b0b"))
lim = [0.7, 260]
ax.plot(lim, lim, color="#52514e", linewidth=1, linestyle="--", label="tényleges = becsült")
ax.legend(frameon=False, fontsize=7.5, loc="upper left")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(lim); ax.set_ylim(lim)
ticks = [1, 3, 10, 30, 100, 200]
ax.set_xticks(ticks, [str(t) for t in ticks]); ax.set_yticks(ticks, [str(t) for t in ticks])
ax.set_xlabel("A modell (M3) által becsült érték (millió €, log. skála)")
ax.set_ylabel("Tényleges Transfermarkt-érték (millió €, log. skála)")
ax.text(2.2, 40, "Az átló fölött:\ntúlárazott", fontsize=8, color="#52514e", ha="center")
ax.text(80, 2, "Az átló alatt:\nalulárazott", fontsize=8, color="#52514e", ha="center")
# a névcímkék automatikus elrendezése, hogy ne fedjék egymást
adjust_text(cimkek, ax=ax, expand=(1.3, 1.6),
            arrowprops={"arrowstyle": "-", "color": "#52514e", "linewidth": 0.5})
fig.tight_layout()
fig.savefig(KI / "abra_tenyleges_becsult.png")
plt.close(fig)

# Ábra: utólagos ellenőrzés – következő szezonbeli értékváltozás harmadonként
fig, ax = plt.subplots(figsize=(6, 3.2))
ert = t5.kov_valt_szazalek.values
oszl = ax.bar(["Alulárazott\nharmad", "Középső\nharmad", "Túlárazott\nharmad"], ert,
              color=[KEK, SZURKE, NARANCS], width=0.55)
for o, e in zip(oszl, ert):
    ax.text(o.get_x() + o.get_width() / 2, e - 2.2, f"{e:.1f}%".replace(".", ",").replace("-", "−"), ha="center", fontsize=10)
ax.axhline(0, color="#52514e", linewidth=0.8)
ax.set_ylabel("Átlagos értékváltozás a\nkövetkező szezon végéig (%)")
ax.set_ylim(min(ert) - 6, 3)
ax.grid(axis="y", color="#e5e4e0", linewidth=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(KI / "abra_validalas.png")
plt.close(fig)

# Ábra: Szoboszlai tényleges és becsült értéke
fig, ax = plt.subplots(figsize=(6, 3.2))
x = np.arange(len(sz))
ax.bar(x - 0.2, sz.m_eur, width=0.38, color=NARANCS, label="Tényleges Transfermarkt-érték")
ax.bar(x + 0.2, sz.becsult / 1e6, width=0.38, color=KEK, label="Modell által becsült érték (M3)")
for i, (t, b) in enumerate(zip(sz.m_eur, sz.becsult / 1e6)):
    ax.text(i - 0.2, t + 2, f"{t:.0f}", ha="center", fontsize=9)
    ax.text(i + 0.2, b + 2, f"{b:.0f}", ha="center", fontsize=9)
ax.set_xticks(x, sz.szezon)
ax.set_ylabel("Millió €")
ax.set_ylim(0, max(sz.m_eur.max(), (sz.becsult / 1e6).max()) * 1.2)
ax.legend(frameon=False, fontsize=8, loc="upper left")
ax.grid(axis="y", color="#e5e4e0", linewidth=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(KI / "abra_szoboszlai.png")
plt.close(fig)

# Ábra: az M3 modell együtthatói százalékos hatásként, 95%-os konfidenciaintervallummal
hatasok = [("meccs", "+1 teljes mérkőzésnyi játékidő"), ("npg", "+1 gól (büntető nélkül)"),
           ("golpassz", "+1 gólpassz"), ("npxg", "+1 npxG"), ("xa", "+1 xA"),
           ("top20", "FIFA top 20 nemzet (a többihez képest)"), ("helyezes", "1 hellyel rosszabb klubhelyezés")]
ki = m3.conf_int()
fig, ax = plt.subplots(figsize=(6.4, 3.4))
for i, (valtozo, nev) in enumerate(hatasok[::-1]):
    p, (also, felso) = [100 * (np.exp(x) - 1) for x in (m3.params[valtozo], ki.loc[valtozo])]
    szig = m3.pvalues[valtozo] < 0.05
    ax.plot([also, felso], [i, i], color=KEK if szig else SZURKE, linewidth=2, solid_capstyle="round")
    ax.scatter(p, i, s=40, color=KEK if szig else SZURKE, edgecolor="white", linewidth=1, zorder=3)
    ax.text(felso + 0.8, i, f"{p:+.1f}%".replace(".", ",").replace("-", "−"), va="center", fontsize=8, color="#0b0b0b")
ax.axvline(0, color="#52514e", linewidth=0.8)
ax.set_yticks(range(len(hatasok)), [n for _, n in hatasok[::-1]], fontsize=8.5)
ax.set_xlabel("Különbség a piaci értékben (%)")
ax.set_xlim(-10, 22)
ax.grid(axis="x", color="#e5e4e0", linewidth=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(KI / "abra_egyutthatok.png")
plt.close(fig)

# Ábra: az életkor hatása (M3), a csúcs = 100%
korok = np.linspace(18, 36, 200)
gorbe = m3.params["kor"] * korok + m3.params["kor2"] * korok ** 2
relativ = 100 * np.exp(gorbe - gorbe.max())
csucs = osszegzes["kor_csucs"]
fig, ax = plt.subplots(figsize=(6, 3.2))
ax.plot(korok, relativ, color=KEK, linewidth=2)
ax.axvline(csucs, color="#52514e", linewidth=0.8, linestyle="--")
ax.text(csucs + 0.3, 8, f"csúcs: {csucs:.1f} év".replace(".", ","), fontsize=8, color="#52514e")
for k in [26, 30, 34]:
    y = 100 * np.exp(m3.params["kor"] * k + m3.params["kor2"] * k ** 2 - gorbe.max())
    ax.scatter(k, y, s=30, color=KEK, zorder=3)
    ax.text(k + 0.3, y + 3, f"{k} év: {y:.0f}%", fontsize=8)
ax.set_xticks(range(18, 37, 2))
ax.set_xlabel("Életkor (év)")
ax.set_ylabel("Becsült érték a csúcshoz\nképest (%)")
ax.set_ylim(0, 110)
ax.grid(axis="y", color="#e5e4e0", linewidth=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(KI / "abra_kor.png")
plt.close(fig)
osszegzes["kor_relativ"] = {k: round(float(100 * np.exp(m3.params["kor"] * k + m3.params["kor2"] * k ** 2 - gorbe.max())), 1)
                            for k in [20, 26, 30, 34]}

# Ábra: piaci érték a klub bajnoki helyezése szerint
med = d.groupby("helyezes").m_eur.median()
rng = np.random.default_rng(1)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.scatter(d.helyezes + rng.uniform(-0.25, 0.25, len(d)), d.m_eur, s=11, color=SZURKE, alpha=0.5,
           linewidths=0, label="Játékos-szezonok")
ax.plot(med.index, med.values, color=KEK, linewidth=2, marker="o", markersize=4, label="Medián érték")
ax.set_yscale("log")
ax.set_yticks([1, 3, 10, 30, 100, 200], ["1", "3", "10", "30", "100", "200"])
ax.set_xticks(range(1, 21))
ax.set_xlabel("A klub bajnoki helyezése a szezonban")
ax.set_ylabel("Piaci érték (millió €, log. skála)")
ax.axvspan(17.5, 20.5, color="#e5e4e0", alpha=0.6, linewidth=0)
ax.text(19, 1.3, "kiesők", ha="center", fontsize=8, color="#52514e")
ax.legend(frameon=False, fontsize=8, loc="upper right")
fig.tight_layout()
fig.savefig(KI / "abra_helyezes.png")
plt.close(fig)
osszegzes["helyezes_median"] = {"1-4": float(d[d.helyezes <= 4].m_eur.median()),
                                "18-20": float(d[d.helyezes >= 18].m_eur.median())}

# Ábra: a nemzetiségi hatás a különböző specifikációkban (95%-os konfidenciaintervallum)
dummy_valt = [r for r in t6 if "logaritmusa" not in r["Specifikáció"]]
fig, ax = plt.subplots(figsize=(6.4, 2.8))
for i, r in enumerate(dummy_valt[::-1]):
    also, felso = [float(x) for x in r["95% KI (%)"].split(" – ")]
    ax.plot([also, felso], [i, i], color=SZURKE, linewidth=2, solid_capstyle="round")
    ax.scatter(r["Különbség (%)"], i, s=40, color=NARANCS, edgecolor="white", linewidth=1, zorder=3)
    ax.text(felso + 0.8, i, f"{r['Különbség (%)']:+.1f}% (p = {r['p-érték']:.2f})".replace(".", ","), va="center", fontsize=8)
ax.axvline(0, color="#52514e", linewidth=0.8)
nevek = {"Alapmodell (M3): FIFA top 20 nemzet": "Alapmodell (top 20)", "FIFA top 10 nemzet": "Top 10-es határ",
         "Angol játékosok nélkül: top 20": "Angol játékosok nélkül", "Erling Haaland nélkül: top 20": "Erling Haaland nélkül"}
ax.set_yticks(range(len(dummy_valt)), [nevek[r["Specifikáció"]] for r in dummy_valt[::-1]], fontsize=8.5)
ax.set_xlabel("A nagyobb futballnemzetek játékosainak becsült felára (%)")
ax.set_xlim(-10, 34)
ax.grid(axis="x", color="#e5e4e0", linewidth=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(KI / "abra_nemzet.png")
plt.close(fig)

# --- Összegzés mentése ---------------------------------------------------------
(KI / "osszegzes.json").write_text(json.dumps(osszegzes, ensure_ascii=False, indent=2, default=float))
print(json.dumps(osszegzes, ensure_ascii=False, indent=1, default=float))
for k, m in eredm.items():
    print(k, MODELLEK[k]); print(m.summary().tables[1])
