"""
3. lépés: alternatív modellek (4.5 alfejezet).
Bemenet: minta.csv (az 1_adatok.py kimenete) és a raw/transfers.csv (Transfermarkt-átigazolások).
Kimenet: ellenorzes.txt és három kis táblázat (CSV) a megadott mappában.
Futtatás: python 3_ellenorzes.py minta.csv raw eredmenyek_ellenorzes

A fő modell (M3) ugyanaz, mint a 2_elemzes.py-ban. Ez a szkript hipotézisenként egy alternatívát számol ki:
  1 – H1: véletlen erdő a lineáris regresszió helyett, a korábbi szezonokon becsülve és a következőn mérve
  2 – H2: tényleges átigazolási díjak a Transfermarkt-érték változása helyett
  3 – H3: az angol szövetség (FA) öt sávja a top 20-as határ helyett
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score

BE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("minta.csv")
RAW = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("raw")
KI = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("eredmenyek_ellenorzes")
KI.mkdir(exist_ok=True)
jelentes = []


def ki(*sorok):
    """Kiírás a képernyőre és az ellenorzes.txt-be."""
    for s in sorok:
        print(s)
        jelentes.append(str(s))


def szazalek(x):
    """Logaritmikus különbség átváltása százalékra."""
    return 100 * (np.exp(x) - 1)


# --- Adatok és a fő modell (M3) ----------------------------------------------
d = pd.read_csv(BE)
d["ln_ertek"] = np.log(d.ertek)
d["meccs"] = d.perc / 90
d["kor2"] = d.kor ** 2
d["m_eur"] = d.ertek / 1e6

PALYAN = "meccs + npg + golpassz + npxg + xa"
KIVUL = "kor + kor2 + top20 + helyezes"
M3 = f"ln_ertek ~ {PALYAN} + {KIVUL} + C(szezon)"


def becsles(formula, adat):
    return smf.ols(formula, adat).fit(cov_type="cluster", cov_kwds={"groups": adat.player_id})


m3 = becsles(M3, d)
# Az eltérés (negatív = alulárazott) jövőbeli adatok nélkül, ahogy a 2_elemzes.py utólagos ellenőrzésében:
# egy szezon eltérését az adott szezonnal bezárólag becsült M3 modell adja.
d["elteres"] = np.nan
for ev in sorted(d.ev.unique()):
    eddig = d[d.ev <= ev]
    keplet = M3 if eddig.szezon.nunique() > 1 else M3.replace(" + C(szezon)", "")
    m = smf.ols(keplet, eddig).fit()
    d.loc[d.ev == ev, "elteres"] = d.ln_ertek[d.ev == ev] - m.predict(d[d.ev == ev])

# --- 1. H1: véletlen erdő a lineáris regresszió helyett ----------------------
# Mindkét modellt csak a korábbi szezonokon becsüljük, és a következő szezonon mérjük (2023/24-et a
# 2022/23-asból, 2024/25-öt az első kettőből, 2025/26-ot az első háromból), így a becslés nem lát
# jövőbeli adatot. A szezon-dummyk kimaradnak, mert a következő szezon árszintje a becsléskor nem ismert.
VALTOZOK = ["meccs", "npg", "golpassz", "npxg", "xa", "kor", "top20", "helyezes"]
d["becs_linearis"], d["becs_erdo"] = np.nan, np.nan
for ev in sorted(d.ev.unique())[1:]:
    tanito, teszt = d[d.ev < ev], d[d.ev == ev]
    linearis = smf.ols(f"ln_ertek ~ {PALYAN} + {KIVUL}", tanito).fit()
    erdo = RandomForestRegressor(n_estimators=500, random_state=0).fit(tanito[VALTOZOK], tanito.ln_ertek)
    d.loc[teszt.index, "becs_linearis"] = linearis.predict(teszt)
    d.loc[teszt.index, "becs_erdo"] = erdo.predict(teszt[VALTOZOK])
teszt = d.dropna(subset=["becs_linearis"])
sorok = [{"Szezon": szezon, "N": len(a), "R2 lineáris": r2_score(a.ln_ertek, a.becs_linearis),
          "R2 véletlen erdő": r2_score(a.ln_ertek, a.becs_erdo)} for szezon, a in teszt.groupby("szezon")]
sorok.append({"Szezon": "Együtt", "N": len(teszt), "R2 lineáris": r2_score(teszt.ln_ertek, teszt.becs_linearis),
              "R2 véletlen erdő": r2_score(teszt.ln_ertek, teszt.becs_erdo)})
t1 = pd.DataFrame(sorok)
t1.round(3).to_csv(KI / "e1_veletlen_erdo.csv", index=False)
ki("1) H1 – lineáris modell és véletlen erdő a következő szezonon, a korábbiakon becsülve (R²)", t1.round(3).to_string(index=False),
   f"   Az M3 R²-e a teljes mintán: {m3.rsquared:.3f}",
   f"   2025/26: a korábbi szezonokon becsült lineáris modell átlagos eltérése (tényleges a becsülthöz képest): "
   f"{szazalek((teszt.ln_ertek - teszt.becs_linearis)[teszt.ev == 2025].mean()):+.1f}%")

# --- 2. H2: tényleges átigazolási díjak ----------------------------------------
# tényleges díjak: a szezon utáni nyáron (június 1. – szeptember 5.) díj ellenében klubot váltó játékosok
atig = pd.read_csv(RAW / "transfers.csv", parse_dates=["transfer_date"])
atig = atig[atig.transfer_fee > 0]
sorok = []
for _, r in d.iterrows():
    nyari = atig[(atig.player_id == r.player_id) & (atig.transfer_date >= f"{r.ev + 1}-06-01")
                 & (atig.transfer_date <= f"{r.ev + 1}-09-05")].sort_values("transfer_date")
    if len(nyari):
        sorok.append({"szezon": r.szezon, "jatekos": r.jatekos, "ertek_m_eur": r.m_eur, "elteres": r.elteres,
                      "dij_m_eur": nyari.transfer_fee.iloc[0] / 1e6, "hova": nyari.to_club_name.iloc[0]})
t3 = pd.DataFrame(sorok)
t3["dij_per_ertek"] = t3.dij_m_eur / t3.ertek_m_eur
n = len(t3)   # harmadok a rangsor alapján, ahogy a 2_elemzes.py-ban
t3["harmad"] = pd.cut(t3.elteres.rank(method="first"), [0, 1 + (n - 1) / 3, 1 + 2 * (n - 1) / 3, n],
                      labels=["alulárazott", "középső", "túlárazott"])
t3.round(3).to_csv(KI / "e2_atigazolasi_dijak.csv", index=False)
# A díjat a Transfermarkt-érték és a modell szerinti eltérés együtt magyarázza. A Transfermarkt-érték
# együtthatóját a regresszió becsüli, így az eltérés együtthatója azt mutatja, hogy azonos
# Transfermarkt-érték mellett mennyivel többet fizettek a modell szerint alulárazott játékosokért.
dijmodell = smf.ols("np.log(dij_m_eur) ~ np.log(ertek_m_eur) + elteres", t3).fit(cov_type="HC1")
ki("2) H2 – tényleges átigazolási díjak", f"   Tényleges díjak: {len(t3)} átigazolás; díj / Transfermarkt-érték mediánja: {t3.dij_per_ertek.median():.2f}",
   "   díj / Transfermarkt-érték mediánja a modell szerinti harmadokban:",
   t3.groupby("harmad", observed=True).dij_per_ertek.agg(["size", "median"]).round(2).to_string(),
   f"   ln(díj) = a + b1 × ln(TM-érték) + b2 × eltérés: b1 = {dijmodell.params['np.log(ertek_m_eur)']:.3f}, "
   f"b2 = {dijmodell.params.elteres:+.3f} (p = {dijmodell.pvalues.elteres:.3f})")

# --- 3. H3: az FA öt sávja a top 20-as határ helyett -------------------------
d["fa_sav"] = pd.cut(d.fifa_hely, [0, 10, 20, 30, 50, 250], labels=["1-10", "11-20", "21-30", "31-50", "51+"])
fa = becsles(f"ln_ertek ~ {PALYAN} + kor + kor2 + helyezes + C(fa_sav) + C(szezon)", d)
t4 = pd.DataFrame([{"FA-sáv": s, "N": int((d.fa_sav == s).sum()), "Játékos": d[d.fa_sav == s].player_id.nunique(),
                    "Különbség az 1-10. helyhez (%)": szazalek(fa.params[f"C(fa_sav)[T.{s}]"]),
                    "p": fa.pvalues[f"C(fa_sav)[T.{s}]"]} for s in ["11-20", "21-30", "31-50", "51+"]])
t4.round(3).to_csv(KI / "e3_fa_savok.csv", index=False)
ki("", "3) H3 – az FA öt sávja (viszonyítás: 1–10. hely; N = %d)" % int((d.fa_sav == "1-10").sum()), t4.round(3).to_string(index=False),
   f"   Fő modell (FIFA top 20): {szazalek(m3.params.top20):+.1f}% (p = {m3.pvalues.top20:.3f})")

(KI / "ellenorzes.txt").write_text("\n".join(jelentes), encoding="utf-8")
