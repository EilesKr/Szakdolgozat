"""
1. lépés: az elemzési adatbázis összeállítása.

Bemenetek (a raw/ mappában):
  - Understat játékosstatisztikák szezononként (2022_23.csv ... 2025_26.csv)
  - Understat bajnoki tabellák (tabella2022_23.csv ... tabella2025_26.csv)
  - Transfermarkt (Kaggle): players.csv, clubs.csv, player_valuations.csv, appearances.csv
  - FIFA-világranglista: fifa_ranking.csv

Kimenet: minta.csv – egy sor = egy játékos egy szezonban.
Futtatás: python 1_adatok.py raw minta.csv [percküszöb, alapértelmezés: 900]
"""
import sys
import difflib
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("raw")
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("minta.csv")

SZEZONOK = [2022, 2023, 2024, 2025]          # a szezon kezdőéve (2022 = 2022/23)
MIN_PERC = int(sys.argv[3]) if len(sys.argv) > 3 else 900   # minimális bajnoki játékidő (perc)
TAMADO_POSZTOK = {                           # Transfermarkt-alposzt -> poszt
    "Centre-Forward": "Középcsatár",
    "Second Striker": "Középcsatár",
    "Left Winger": "Szélső",
    "Right Winger": "Szélső",
    "Attacking Midfield": "Támadó középpályás",
}

# Transfermarkt-klubnév -> Understat-klubnév
KLUBNEV = {
    "Arsenal FC": "Arsenal", "Aston Villa": "Aston Villa", "AFC Bournemouth": "Bournemouth",
    "Brentford FC": "Brentford", "Brighton & Hove Albion": "Brighton", "Burnley FC": "Burnley",
    "Chelsea FC": "Chelsea", "Crystal Palace": "Crystal Palace", "Everton FC": "Everton",
    "Fulham FC": "Fulham", "Ipswich Town": "Ipswich", "Leeds United": "Leeds",
    "Leicester City": "Leicester", "Liverpool FC": "Liverpool", "Luton Town": "Luton",
    "Manchester City": "Manchester City", "Manchester United": "Manchester United",
    "Newcastle United": "Newcastle United", "Nottingham Forest": "Nottingham Forest",
    "Sheffield United": "Sheffield United", "Southampton FC": "Southampton",
    "Sunderland AFC": "Sunderland", "Tottenham Hotspur": "Tottenham",
    "West Ham United": "West Ham", "Wolverhampton Wanderers": "Wolverhampton Wanderers",
}

# Transfermarkt-országnév -> FIFA-országnév (csak ahol eltér)
ORSZAGNEV = {
    "Cote d'Ivoire": "Côte d'Ivoire", "DR Congo": "Congo DR", "Korea, South": "Korea Republic",
    "United States": "USA", "Turkey": "Türkiye", "Ireland": "Republic of Ireland",
    "Iran": "IR Iran", "China": "China PR", "Czech Republic": "Czechia",
    "Cape Verde": "Cabo Verde", "Curacao": "Curaçao", "Gambia": "The Gambia",
    "Bosnia-Herzegovina": "Bosnia and Herzegovina",
}


def egyszerusit(s):
    """Ékezet nélküli, kisbetűs név az összepárosításhoz."""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return " ".join(s.lower().replace("-", " ").replace("'", "").split())


def hasonlosag(a, b):
    """0–1 közötti névhasonlóság: azonos név 1; ha az egyik név a másik része
    (pl. 'Thiago' – 'Igor Thiago'), 0,95; egyébként a karaktersorozatok hasonlósága."""
    a, b = egyszerusit(a).split(), egyszerusit(b).split()
    if a == b:
        return 1.0
    if set(a) <= set(b) or set(b) <= set(a):
        return 0.95
    return difflib.SequenceMatcher(None, " ".join(a), " ".join(b)).ratio()


# --- Beolvasás -----------------------------------------------------------------
players = pd.read_csv(RAW / "players.csv")
klubok = pd.read_csv(RAW / "clubs.csv")
ertekek = pd.read_csv(RAW / "player_valuations.csv", parse_dates=["date"])
fifa = pd.read_csv(RAW / "fifa_ranking.csv", parse_dates=["rank_date"])
megj = pd.read_csv(RAW / "appearances.csv", parse_dates=["date"],
                   usecols=["player_id", "player_club_id", "date", "player_name",
                            "competition_id", "minutes_played"])
megj = megj[megj.competition_id == "GB1"].sort_values("date")       # csak Premier League
klub_id_nev = dict(zip(klubok.club_id, klubok.name.map(KLUBNEV)))


def szezon_utolso_meccse(ev):
    return megj[(megj.date >= f"{ev}-07-01") & (megj.date <= f"{ev + 1}-06-30")].date.max()


# --- 1. Understat-sorok párosítása a Transfermarkt-játékosokkal ---------------
sorok = []
for ev in SZEZONOK:
    cimke = f"{ev}_{str(ev + 1)[-2:]}"
    us = pd.read_csv(RAW / f"{cimke}.csv", sep=";")
    us = us[us["min"] >= MIN_PERC]

    # a szezon PL-mérkőzésein pályára lépett Transfermarkt-játékosok
    m = megj[(megj.date >= f"{ev}-07-01") & (megj.date <= f"{ev + 1}-06-30")]
    tm = m.groupby("player_id").agg(tm_nev=("player_name", "last"),
                                    tm_perc=("minutes_played", "sum"),
                                    klub_id=("player_club_id", "last")).reset_index()
    tm["klub"] = tm.klub_id.map(klub_id_nev)      # a szezon végén képviselt klub

    for _, r in us.iterrows():
        # jelöltek: ugyanannál a klubnál játszott, legfeljebb 400 perc eltéréssel
        jel = tm[tm.klub.isin(r.team.split(",")) & ((tm.tm_perc - r["min"]).abs() <= 400)].copy()
        jel["h"] = jel.tm_nev.map(lambda x: hasonlosag(x, r.player))
        jel["elteres"] = (jel.tm_perc - r["min"]).abs()
        jel = jel.sort_values(["h", "elteres"], ascending=[False, True])
        if jel.empty or jel.h.iloc[0] < 0.6:
            print(f"  párosítatlan: {cimke} {r.player} ({r.team})")
            continue
        legjobb = jel.iloc[0]
        sorok.append({"szezon": f"{ev}/{str(ev + 1)[-2:]}", "ev": ev, "us_nev": r.player,
                      "player_id": legjobb.player_id, "klub": legjobb.klub,
                      "perc": r["min"], "npg": r.NPG, "golpassz": r.a,
                      "npxg": r.NPxG, "xa": r.xA})

df = pd.DataFrame(sorok)

# --- 2. Poszt (szűrés), életkor, állampolgárság -------------------------------
df = df.merge(players[["player_id", "name", "sub_position", "date_of_birth",
                       "country_of_citizenship"]], on="player_id", how="left")
df = df[df.sub_position.isin(TAMADO_POSZTOK)].copy()
df["poszt"] = df.sub_position.map(TAMADO_POSZTOK)
szezon_vege = pd.to_datetime((df.ev + 1).astype(str) + "-06-30")
df["kor"] = (szezon_vege - pd.to_datetime(df.date_of_birth)).dt.days / 365.25

# --- 3. A klub bajnoki helyezése az adott szezonban ---------------------------
helyezes = {}
for ev in SZEZONOK:
    tab = pd.read_csv(RAW / f"tabella{ev}_{str(ev + 1)[-2:]}.csv", sep=";")
    helyezes.update({(ev, t): n for t, n in zip(tab.team, tab.number)})
df["helyezes"] = [helyezes.get((e, k)) for e, k in zip(df.ev, df.klub)]


# --- 4. Piaci érték a szezon végén (és egy szezonnal később) -----------------
def szezonvegi_ertek(player_id, ev):
    """A szezon utolsó PL-fordulója utáni első Transfermarkt-érték, legkésőbb augusztus 31-ig."""
    e = ertekek[(ertekek.player_id == player_id)
                & (ertekek.date > szezon_utolso_meccse(ev))
                & (ertekek.date <= f"{ev + 1}-08-31")]
    return e.sort_values("date").market_value_in_eur.iloc[0] if len(e) else np.nan


df["ertek"] = [szezonvegi_ertek(p, e) for p, e in zip(df.player_id, df.ev)]
df["ertek_kov"] = [szezonvegi_ertek(p, e + 1) if e < max(SZEZONOK) else np.nan
                   for p, e in zip(df.player_id, df.ev)]


# --- 5. Az állampolgárság szerinti ország FIFA-helyezése a szezon végén -------
def fifa_helyezes(orszag, ev):
    f = fifa[(fifa.country_name == ORSZAGNEV.get(orszag, orszag))
             & (fifa.rank_date <= f"{ev + 1}-06-30")]
    return f.sort_values("rank_date")["rank"].iloc[-1] if len(f) else np.nan


df["fifa_hely"] = [fifa_helyezes(o, e) for o, e in zip(df.country_of_citizenship, df.ev)]
df["top20"] = (df.fifa_hely <= 20).astype(int)

# --- Mentés ------------------------------------------------------------------
df = df.rename(columns={"name": "jatekos", "country_of_citizenship": "allampolgarsag"})
df = df[["szezon", "ev", "player_id", "jatekos", "us_nev", "poszt", "klub", "helyezes",
         "allampolgarsag", "fifa_hely", "top20", "kor",
         "perc", "npg", "golpassz", "npxg", "xa", "ertek", "ertek_kov"]]
hiany = df.isna().sum()
print("Hiányzó értékek:", hiany[hiany > 0].to_dict())
df.to_csv(OUT, index=False)
print(f"Mentve: {OUT} – {len(df)} játékos-szezon, {df.player_id.nunique()} játékos")
