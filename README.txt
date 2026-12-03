A SZAKDOLGOZAT ELEMZÉSI KÓDJA
Futtatási útmutató és a kimenetek leírása
==========================================================================

Eiles Kristóf: A pályán mért teljesítménymutatók szerepe az angol labdarúgó
Premier League támadójátékosainak piaci értékében (2022/23 - 2025/26).
Szakdolgozat, 2026.

Ez a leírás bemutatja, hogyan állíthatók elő a dolgozat táblázatai és ábrái
a nyers adatokból. A kód három Python-szkriptből áll, és saját gépen (Python
3.9 vagy újabb) vagy Google Colabban futtatható. A teljes futás kb. 20-60
másodperc.

  1_adatok.py       A nyers adatok összekapcsolása és szűrése, az elemzési
                    adatbázis elkészítése.
                    Kimenet: minta.csv

  2_elemzes.py      A fő modellek (M1-M3), a hipotézisek vizsgálata és a
                    gyakorlati példák (4.1-4.4. és 4.6. alfejezet).
                    Kimenet: eredmenyek mappa

  3_ellenorzes.py   A három alternatív modell (4.5. alfejezet).
                    Kimenet: eredmenyek_ellenorzes mappa

A GitHub-tároló a három szkriptet, ezt a leírást, valamint a futás
eredményét (minta.csv, eredmenyek és eredmenyek_ellenorzes mappa)
tartalmazza. A nyers adatokat tartalmazó Források - adatok.zip mérete
(kb. 243 MB) meghaladja a GitHub fájlonkénti korlátját, ezért az nem a
tárolóban, hanem annak Releases oldalán tölthető le (jobb oldalon a
"Releases" hivatkozás, majd az Assets résznél a zip fájl).


==========================================================================
1. HELYI FUTTATÁS
==========================================================================

1.1 A szükséges programkönyvtárak telepítése

pip install pandas numpy statsmodels scikit-learn matplotlib adjustText

1.2 Az adatok kibontása és a raw mappa előkészítése

A Releases oldalról letöltött Források - adatok.zip fájlt és a három
szkriptet ugyanabba a mappába kell másolni, és ebben a mappában kell
megnyitni a parancssort (terminált). A zip az alábbi paranccsal bontható
ki (Windows, macOS és Linux alatt egyaránt működik, és az ékezetes
mappanevet is helyesen kezeli):

python -m zipfile -e "Forrasok.-.adatok.zip" adatok

A kód a szükséges fájlokat egyetlen raw mappában várja. A raw mappa
létrehozása és a fájlok átmásolása macOS és Linux alatt:

mkdir -p raw
cp "adatok/Források - adatok/Understat/"20*.csv raw/
cp "adatok/Források - adatok/Understat/Tabella/"tabella*.csv raw/
cp "adatok/Források - adatok/kaggle_transfermarkt/players.csv" raw/
cp "adatok/Források - adatok/kaggle_transfermarkt/clubs.csv" raw/
cp "adatok/Források - adatok/kaggle_transfermarkt/player_valuations.csv" raw/
cp "adatok/Források - adatok/kaggle_transfermarkt/appearances.csv" raw/
cp "adatok/Források - adatok/kaggle_transfermarkt/transfers.csv" raw/
cp "adatok/Források - adatok/fifa_ranking.csv" raw/

Ugyanez Windows alatt (PowerShell):

New-Item -ItemType Directory -Force -Path raw
Copy-Item "adatok\Források - adatok\Understat\20*.csv" raw
Copy-Item "adatok\Források - adatok\Understat\Tabella\tabella*.csv" raw
Copy-Item "adatok\Források - adatok\kaggle_transfermarkt\players.csv" raw
Copy-Item "adatok\Források - adatok\kaggle_transfermarkt\clubs.csv" raw
Copy-Item "adatok\Források - adatok\kaggle_transfermarkt\player_valuations.csv" raw
Copy-Item "adatok\Források - adatok\kaggle_transfermarkt\appearances.csv" raw
Copy-Item "adatok\Források - adatok\kaggle_transfermarkt\transfers.csv" raw
Copy-Item "adatok\Források - adatok\fifa_ranking.csv" raw

(A fájlok fájlkezelővel is átmásolhatók.) A raw mappában ezután a
következő 14 fájlnak kell szerepelnie: 2022_23.csv ... 2025_26.csv,
tabella2022_23.csv ... tabella2025_26.csv, players.csv, clubs.csv,
player_valuations.csv, appearances.csv, transfers.csv, fifa_ranking.csv.

1.3 A három szkript futtatása (ebben a sorrendben)

python 1_adatok.py raw minta.csv
python 2_elemzes.py minta.csv raw eredmenyek
python 3_ellenorzes.py minta.csv raw eredmenyek_ellenorzes

Ha a python parancs nem található: macOS és Linux alatt python3 (és pip3),
Windows alatt py használható helyette.

A paraméterek sorrendje:
  1_adatok.py      <nyers adatok mappája> <kimeneti minta.csv> [percküszöb, alapértelmezés: 900]
  2_elemzes.py     <minta.csv> <nyers adatok mappája> <eredmények mappája>
  3_ellenorzes.py  <minta.csv> <nyers adatok mappája> <eredmények mappája>

A 2_elemzes.py azért kapja meg a raw mappát, mert a 4.6.2. alfejezet két
átigazolási példájához beolvassa a transfers.csv fájlt.


==========================================================================
2. FUTTATÁS GOOGLE COLABBAN
==========================================================================

Otthon asztali gépen és egy gyengébb laptopon is dolgoztam a szakdolgozat
megírásán, így segítség volt a felhő alapú egységes futtatás.

2.1 Feltöltés

A /content mappába a következő fájlokat kell feltölteni:
  - Forrasok.-.adatok.zip (a Releases oldalról)
  - 1_adatok.py, 2_elemzes.py, 3_ellenorzes.py

2.2 Előkészítés (egy kódcellában)

!unzip -q "/content/Források - adatok.zip" -d /content/adatok
!pip install -q adjustText

!mkdir -p /content/raw
!cp "/content/adatok/Források - adatok/Understat/"20*.csv /content/raw/
!cp "/content/adatok/Források - adatok/Understat/Tabella/"tabella*.csv /content/raw/
!cp "/content/adatok/Források - adatok/kaggle_transfermarkt/players.csv" /content/raw/
!cp "/content/adatok/Források - adatok/kaggle_transfermarkt/clubs.csv" /content/raw/
!cp "/content/adatok/Források - adatok/kaggle_transfermarkt/player_valuations.csv" /content/raw/
!cp "/content/adatok/Források - adatok/kaggle_transfermarkt/appearances.csv" /content/raw/
!cp "/content/adatok/Források - adatok/kaggle_transfermarkt/transfers.csv" /content/raw/
!cp "/content/adatok/Források - adatok/fifa_ranking.csv" /content/raw/
!ls /content/raw

Az ls parancs után a raw mappában az 1.2. pontban felsorolt 14 fájlnak kell
szerepelnie.

Megjegyzés: ha kibontás után a mappa neve "Forr#U00e1sok - adatok" formában
jelenik meg (ékezetkódolási hiba, ami nem UTF-8 karakterkódolású gépen
fordulhat elő), a mappát az alábbi paranccsal kell átnevezni, majd a
másolási parancsokat újra le kell futtatni:
!mv "/content/adatok/Forr#U00e1sok - adatok" "/content/adatok/Források - adatok"

A pandas, numpy, statsmodels, scikit-learn és matplotlib könyvtár a Colabban
alapból telepítve van, csak az adjustText telepítése szükséges.

2.3 A három szkript futtatása (ebben a sorrendben)

!python /content/1_adatok.py /content/raw /content/minta.csv
!python /content/2_elemzes.py /content/minta.csv /content/raw /content/eredmenyek
!python /content/3_ellenorzes.py /content/minta.csv /content/raw /content/eredmenyek_ellenorzes

A paraméterek jelentését az 1.3. pont írja le.


==========================================================================
3. A FUTÁS VÁRT EREDMÉNYE
==========================================================================

1_adatok.py: a képernyőn a következő két sor jelenik meg:
    Hiányzó értékek: {'ertek_kov': 127}
    Mentve: ... – 422 játékos-szezon, 206 játékos
  A 127 hiányzó "következő szezon végi" érték rendben van: ebből 111 a
  2025/26-os szezoné (annak a következő szezonja még nem ért véget), 16 pedig
  a korábbi szezonoké, főleg kieső csapatok játékosaié (részletesen:
  4.3.2. alfejezet). Ha egy Understat-játékos nem párosítható, a szkript
  "párosítatlan: ..." sort ír ki; a Releases oldalon közzétett adatokkal
  ilyen sor nem jelenik meg.

2_elemzes.py: a képernyőre kiírja az osszegzes.json tartalmát és a három
  modell együtthatótábláját.

3_ellenorzes.py: a képernyőre és az ellenorzes.txt fájlba kiírja a három
  alternatív modell eredményét.

Az eredmények determinisztikusak: a véletlen erdő rögzített véletlenmaggal
(random_state=0) fut, a 6. ábra pontjainak vízszintes szórása is rögzített
maggal készül, és a modell szerinti harmadokat a kód a rangsor alapján képzi,
így ugyanazokkal a programkönyvtárakkal minden futás ugyanazokat a számokat
adja. Más programkönyvtár-verzióval (pl. a Colab frissítése után) a
véletlen erdő R²-e a harmadik tizedesjegyben eltérhet (a dolgozat két
tizedesjegyre kerekítve közli), az ábrák betűképe pedig kissé különbözhet.


==========================================================================
4. A BEMENŐ ADATOK
==========================================================================

2022_23.csv ... 2025_26.csv
    Forrás: Understat (játékosstatisztikák szezononként)
    Felhasználás: perc, büntető nélküli gól (NPG), gólpassz, npxG, xA

tabella2022_23.csv ... tabella2025_26.csv
    Forrás: Understat (bajnoki tabellák)
    Felhasználás: a klub bajnoki helyezése

players.csv
    Forrás: Transfermarkt (Kaggle, Cariboo, 2026)
    Felhasználás: poszt, születési dátum, állampolgárság

clubs.csv
    Forrás: Transfermarkt (Kaggle)
    Felhasználás: klubnevek

appearances.csv
    Forrás: Transfermarkt (Kaggle)
    Felhasználás: a játékosok párosítása (klub, percek), a szezon utolsó
    fordulójának dátuma

player_valuations.csv
    Forrás: Transfermarkt (Kaggle)
    Felhasználás: piaci értékek

transfers.csv
    Forrás: Transfermarkt (Kaggle)
    Felhasználás: ténylegesen kifizetett átigazolási díjak

fifa_ranking.csv
    Forrás: FIFA-világranglista (Kaggle, Roche, 2026)
    Felhasználás: a nemzet FIFA-helyezése a szezon végén

A zip kaggle_transfermarkt mappájának többi fájlját (club_games.csv,
competitions.csv, countries.csv, games.csv, game_events.csv,
game_lineups.csv, national_teams.csv) a kód nem használja.


==========================================================================
5. A KIMENETEK ÉRTELMEZÉSE
==========================================================================

Általános tudnivalók:
  - A CSV-fájlokban tizedespont szerepel (a dolgozatban tizedesvessző).
  - Az "M€" millió eurót jelent.
  - Az eltérés (rez, elteres) a tényleges és a modell által becsült érték
    különbsége logaritmikus skálán: negatív = alulárazott, pozitív =
    túlárazott. A ..._szazalek végű oszlopok ugyanezt százalékban mutatják:
    a -50 azt jelenti, hogy a tényleges érték a becsült érték fele.
  - A "következő szezon végi" érték az egy évvel későbbi szezonvégi
    Transfermarkt-érték.
  - Jövőbeli adat nélküli eltérés: az utólagos ellenőrzés (t5, t8, t9, t10,
    osszegzes.json "validalas" és "validalas_kozos_tag_nelkul") és a
    tényleges díjak vizsgálata (e2) olyan eltérést használ, amely csak az
    adott szezon végéig ismert adatokból számolódik: egy szezon eltérését
    az adott szezonnal bezárólag becsült M3 modell adja (2022/23-ra csak
    abból az egy szezonból). A 2025/26-os listák (t4, t4b), a 7. ábra és
    Szoboszlai táblázata (t7) a teljes mintán becsült M3 modellt használja;
    a 2025/26-os szezonnál a kettő megegyezik.

--------------------------------------------------------------------------
5.1 minta.csv - az elemzési adatbázis (1_adatok.py)
--------------------------------------------------------------------------

Egy sor = egy játékos egy szezonban (422 sor, 206 játékos).

szezon, ev
    A szezon (pl. 2022/23) és a kezdőéve (2022).
player_id
    Transfermarkt-azonosító.
jatekos, us_nev
    A játékos neve a Transfermarktban, illetve az Understatban.
poszt
    Középcsatár / Szélső / Támadó középpályás.
klub, helyezes
    A szezon végén képviselt klub és annak bajnoki helyezése (1-20).
allampolgarsag, fifa_hely, top20
    Állampolgárság; a nemzet helyezése a szezon június 30-áig közzétett
    utolsó FIFA-ranglistáján; 1 = top 20-as nemzet.
kor
    Életkor a szezon június 30-án (év).
perc, npg, golpassz, npxg, xa
    Bajnoki percek, büntető nélküli gólok, gólpasszok, büntető nélküli
    várható gólok, várható gólpasszok.
ertek
    Szezonvégi Transfermarkt-érték (euró): a szezon utolsó Premier League-
    fordulója utáni első értékelés, legkésőbb augusztus 31-ig. Ez a függő
    változó.
ertek_kov
    Ugyanez egy szezonnal később (euró). A 2025/26-os szezonra üres, és akkor
    is üres, ha a játékosnak a következő nyáron nincs értékelése.

--------------------------------------------------------------------------
5.2 eredmenyek mappa (2_elemzes.py)
--------------------------------------------------------------------------

Táblázatok:

t1_minta.csv  ->  1. táblázat
    Elemszám szezon és poszt szerint.

t2_leiro.csv  ->  3. táblázat
    Leíró statisztikák (átlag, medián, szórás, minimum, maximum).

t3_regresszio.csv  ->  4. táblázat
    Az M1-M3 modell együtthatói, zárójelben a játékosonként klaszterezett
    standard hibák; *** p < 0,01, ** p < 0,05, * p < 0,1; R², korrigált R², N.
    A 4. táblázat "M3: százalékos különbség" oszlopa az osszegzes.json
    M3_hatas_szazalek mezőjéből származik.

m1_korrelacio.csv  ->  13. táblázat
    A teljesítménymutatók páronkénti korrelációi.

m2_vif.csv  ->  14. táblázat
    Varianciainfláló tényezők (VIF) az M3 modellben.

t4_alularazott_2025_26.csv  ->  5. táblázat
    A 2025/26-os szezon 10 leginkább alulárazott játékosa.

t4b_tularazott_2025_26.csv  ->  6. táblázat
    A 2025/26-os szezon 10 leginkább túlárazott játékosa.

t5_validalas.csv  ->  8. ábra, 4.3.2. alfejezet
    Utólagos ellenőrzés a 2022/23-2024/25-ös szezonokra (ahol ismert a
    következő érték), jövőbeli adat nélküli eltéréssel. Soronként a modell
    szerinti harmadok (alulárazott / középső / túlárazott); oszlopok:
    elemszám (n), átlagos eltérés százalékban (atl_elteres), a következő
    szezon végéig mért átlagos értékváltozás logaritmikus skálán (kov_valt)
    és százalékban (kov_valt_szazalek).

t8_lista_2024_25.csv  ->  7. táblázat
    A 2024/25-ös szezon 5-5 leginkább alul- és túlárazott játékosa (azok
    közül, akiknek ismert a következő értéke; jövőbeli adat nélküli
    eltéréssel, vagyis a 2022/23-2024/25-ös szezonokon becsült modellből),
    és az értékük egy évvel később (ertek_2026 millió euróban,
    valtozas_szazalek).

t6_nemzetiseg.csv  ->  9. táblázat
    A FIFA top 20 hatása és a robusztussági változatok: együttható,
    százalékos különbség, p-érték, 95%-os konfidenciaintervallum, N.

t6b_csoportok.csv  ->  8. táblázat
    A top 20-as (top20 = 1) és a kisebb nemzetek (top20 = 0) játékosainak
    nyers összehasonlítása.

t7_szoboszlai.csv  ->  10. táblázat
    Szoboszlai Dominik szezonjai: teljesítmény, tényleges és becsült érték,
    becsült érték top 20-as nemzet játékosaként, eltérés (%).

t9_koltsegkeret.csv  ->  17. táblázat
    Költségkeretes kipróbálás (4.6.2.), 2022/23-2024/25, jövőbeli adat
    nélküli eltéréssel. Értéksávonként
    (legfeljebb 10, 10-25, 25-50, 50 M€ felett) a sávon belül szezononként
    leginkább alulárazott harmad ("jelöltek") és a többiek átlagos
    értékváltozása a következő szezon végéig (%), valamint azok aránya,
    akiknek nőtt az értéke (%).

t10_ket_pelda.csv  ->  12. táblázat
    A 2024/25-ös lista 2025 nyarán díj ellenében klubot váltó játékosai: új
    klub, díj, a 2024/25-ös és a 2025/26-os teljesítmény, érték 2026-ban.
    Son Heung-min elhagyta a ligát, ezért a 2025/26-os adatai üresek.

Ábrák:

abra_eloszlas.png  ->  2. ábra
    A piaci érték eloszlása eredeti és logaritmikus skálán.
abra_r2.png  ->  3. ábra
    A három modell magyarázó ereje (R²).
abra_egyutthatok.png  ->  4. ábra
    Az M3 együtthatói százalékban, 95%-os konfidenciaintervallummal
    (kék: p < 0,05).
abra_kor.png  ->  5. ábra
    Az életkor és a becsült érték kapcsolata (a csúcs = 100%).
abra_helyezes.png  ->  6. ábra
    A piaci érték a klub bajnoki helyezése szerint: szürke pontok a
    játékos-szezonok, kék vonal a helyezésenkénti medián, szürke sáv a
    kiesők.
abra_tenyleges_becsult.png  ->  7. ábra
    Tényleges és becsült érték, kiemelve a 2025/26-os szezon 10-10
    leginkább alul- és túlárazott játékosát.
abra_validalas.png  ->  8. ábra
    Átlagos értékváltozás a következő szezonban harmadonként.
abra_nemzet.png  ->  9. ábra
    A top 20-as nemzetek becsült felára a különböző változatokban.
abra_szoboszlai.png  ->  10. ábra
    Szoboszlai Dominik tényleges és becsült értéke.

Nem a szkriptekből készült: az 1. ábra (az elemzés folyamata), a 11. ábra
(a modell helye a döntésben), valamint a 2. táblázat (a változók), a 11.
táblázat (a hipotézisek összefoglalása) és a 15. táblázat (az elemzés
lépései). A 16. táblázat a 3_ellenorzes.py kimeneteiből áll össze (5.3. pont).

osszegzes.json - a dolgozat szövegében idézett számok:

n, jatekosok, orszagok, angol_n, top20_arany
    Elemszám, a játékosok és az országok száma, az angol játékos-szezonok
    száma, a top 20-as nemzetek aránya.
r2, r2_adj
    Az M1-M3 modell R²-e és korrigált R²-e.
r2_csak_szezon
    A csak szezon-dummykat tartalmazó modell R²-e.
M3_hatas_szazalek, M1_hatas_szazalek
    Az együtthatók százalékos hatásként: (e^β - 1) × 100.
M3_p
    Az M3 modell p-értékei.
kor_csucs, kor_relativ
    Az életkor szerinti csúcs (év), és a csúcshoz viszonyított érték 20, 26,
    30 és 34 évesen (%).
palyan_F
    F-próba: a pályán mért öt mutató együttes szignifikanciája az M3-ban.
kivul_F
    F-próba: a négy pályán kívüli változó (életkor, életkor², FIFA top 20,
    klubhelyezés) együttes szignifikanciája az M3-ban (4.2.1).
M3_szezon_szazalek
    Az M3 szezon-dummyjai százalékként, a 2022/23-as szezonhoz képest
    (4.2.1: 2025/26-ban +18%).
validalas
    Utólagos ellenőrzés (2022/23-2024/25, jövőbeli adat nélküli
    eltéréssel): elemszám (n), a következő érték nélkül kiesett esetek
    száma (kiesett) és átlagos eltérésük logaritmikus skálán
    (kiesettek_atl_rez), a következő évi értékváltozás regressziója az
    eltérésre (b_rez, p; negatív b = az alulárazottak értéke jobban
    alakult), harmadonkénti értékváltozás (%): harmadok_szazalek a
    logaritmikus változások átlaga százalékra váltva (mértani átlag, ez
    szerepel a dolgozatban és a 8. ábrán), harmadok_szazalek_szamtani
    ugyanez számtani átlaggal; teljes_szazalek és teljes_szazalek_szamtani
    a teljes ellenőrzési mintára (4.3.2: -14%, illetve -5,3%).
validalas_26_alatt
    Ugyanez a 26 évesnél fiatalabb játékosokra (életkor legfeljebb 26,0 év).
validalas_kozos_tag_nelkul
    Kiegészítő ellenőrzés (4.3.2): a következő szezon végi érték logaritmusa
    a mostani érték és a modell szerint becsült érték logaritmusával
    külön-külön magyarázva (b_mostani, b_becsult, p_becsult). A mostani
    érték az eltérésben és az értékváltozásban is szerepel, itt viszont a két
    magyarázó változónak nincs közös tagja.
nemzetiseg, nyers_csoportok
    A 9. és a 8. táblázat adatai.
szoboszlai_rang
    Szoboszlai helye a szezonon belül tényleges érték, becsült érték és
    eltérés szerint; nagyobb_tobblet_szazalek: a játékosok hány százalékánál
    volt nagyobb a többlet.
olcso_idos_vagy_kieso_szazalek
    A 2022/23-2024/25-ös, legfeljebb 10 M€ értékű játékos-szezonok hány
    százalékában volt a játékos 30 éves vagy idősebb, vagy játszott kieső
    (18-20.) csapatban (4.6.2.).
helyezes_median
    Medián érték az 1-4. helyezett és a kieső (18-20.) csapatoknál.

--------------------------------------------------------------------------
5.3 eredmenyek_ellenorzes mappa (3_ellenorzes.py) - 4.5. alfejezet és
    16. táblázat
--------------------------------------------------------------------------

e1_veletlen_erdo.csv
    H1: a lineáris modell és a véletlen erdő R²-e a következő szezonon,
    ha mindkettőt csak a korábbi szezonokon becsüljük (2023/24 a 2022/23-asból,
    2024/25 az első kettőből, 2025/26 az első háromból), szezononként és a
    három szezonon együtt. A véletlen erdő 500 fából áll, alapbeállításokkal.

e2_atigazolasi_dijak.csv
    H2: a szezon utáni nyáron (június 1. - szeptember 5.) díj ellenében klubot
    váltó 50 játékos-szezon: Transfermarkt-érték, a modell szerinti
    (jövőbeli adat nélküli) eltérés, díj, új klub, díj/érték hányados, és a
    modell szerinti harmad (az 50 átigazoláson belül).

e3_fa_savok.csv
    H3: az M3 modell a top 20 változó helyett az FA öt sávjával. A fájlban a
    négy összehasonlított sáv szerepel (11-20., 21-30., 31-50., 51+); a
    viszonyítási alap az 1-10. hely (254 megfigyelés, ez az ellenorzes.txt
    fájlban látható). Oszlopok: a megfigyelések és a játékosok száma,
    különbség az 1-10. helyhez képest (%), p-érték.

ellenorzes.txt
    A három alternatív modell összefoglalója szöveges formában (ugyanaz, mint
    a képernyőre írt kimenet): a véletlen erdő és a lineáris modell R²-e, és
    összehasonlításként az M3 R²-e a teljes mintán; a korábbi szezonokon
    becsült lineáris modell átlagos eltérése 2025/26-ban (a 16. táblázat
    megjegyzésének 21%-a); a díj/érték hányados
    mediánja összesen és harmadonként; a díjregresszió eredménye: ln(díj) =
    a + b1 × ln(TM-érték) + b2 × eltérés (negatív b2 = azonos
    Transfermarkt-érték mellett az alulárazottnak becsült játékosokért többet
    fizettek; a dolgozatban b2 = -0,17, p = 0,06); az FA-sávok eredménye, és
    összehasonlításként a fő modell top 20-as hatása.


==========================================================================
6. GYAKORI HIBÁK
==========================================================================

FileNotFoundError: raw/...csv
    A raw mappa nem jött létre, vagy hiányzik belőle egy fájl. A másolási
    parancsokat újra le kell futtatni (helyben: 1.2. pont, Colabban: 2.2.
    pont).

ModuleNotFoundError: No module named 'adjustText'
    Az adjustText nincs telepítve. Helyben: pip install adjustText,
    Colabban: !pip install -q adjustText

Hibás ékezetes mappanév
    A megoldás a 2.2. pont megjegyzésében található.

Eltérő számok
    Érdemes ellenőrizni, hogy a Források - adatok.zip megegyezik-e a
    Releases oldalon közzétettel (a Transfermarkt-adatbázis 2026. szeptember 5-i,
    az Understat- és a FIFA-adatok 2026. október 6-i letöltésűek), és hogy a
    percküszöb nem lett-e átírva (alapértelmezés: 900).
