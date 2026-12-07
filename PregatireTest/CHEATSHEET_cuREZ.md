# Cheat sheet — Analiza datelor cu Python

Ghid rapid pentru seminariile 2–3 și exercițiile recapitulative. Exemplele sunt orientative: adaptează numele coloanelor la cerință.

## Cuprins rapid

- [Ce conține fiecare material](#ce-conține-fiecare-material)
- [Pornire și explorare](#pornire-și-explorare)
- [Selectare și filtrare](#selectare-și-filtrare)
- [Valori lipsă](#valori-lipsă)
- [Coloane noi, categorii și ranguri](#coloane-noi-categorii-și-ranguri)
- [Grupare: agg, transform, pivot](#grupare-agg-transform-pivot)
- [NumPy: tablouri, statistici și măști](#numpy-tablouri-statistici-și-măști)
- [Matplotlib](#matplotlib)
- [Seminarul 3: join-uri și indicatori](#seminarul-3-join-uri-și-indicatori)
- [Recapitulare WDI](#recapitulare-wdi)
- [Modulul functii.py](#modulul-functiipy)
- [Capcane frecvente la test](#capcane-frecvente-la-test)

## Ce conține fiecare material

| Material | Date | Idei principale |
|---|---|---|
| `Seminarii/seminar2/seminar2.ipynb` | Județe, `Teritorial_2022.csv` | Pandas, valori lipsă, grupări, NumPy, grafice |
| `Seminarii/seminar3/seminar3.ipynb` | Localități, angajați și populație | Join-uri, totaluri, ponderi, medii ponderate, indice de localizare |
| `exercitii_recapitulative/exercitii_pandas.ipynb` | 217 țări, `WDI_2010.csv` | Curățare, imputare, variabile noi, `agg` și `transform` |
| `Seminarii/seminar2/data_in/functii.py` | Funcții ajutătoare | Imputare NumPy, salvare CSV, inerție |

Notebook-urile citesc fișiere folosind căi relative, de exemplu `./data_in/Teritorial_2022.csv`. Rulează notebook-ul din folderul lui, ca aceste căi să se rezolve corect. Recapitularea și seminarul 3 au multe celule de exerciții fără soluții completate.

## Pornire și explorare

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

df = pd.read_csv('./data_in/Teritorial_2022.csv')
```

- `DataFrame` = tabel; `Series` = o coloană.
- `head()` / `tail()` = primele / ultimele rânduri.
- `shape` = `(număr_rânduri, număr_coloane)`.
- `info()` = tipuri și valori nenule.
- `describe()` = statistici pentru coloane numerice.

```python
df.head()       # primele randuri
df.shape        # (randuri, coloane)
df.info()       # tipuri si valori completate
df.describe()   # statistici numerice
```

Dacă ai nevoie să păstrezi un identificator drept coloană sau să-l folosești ca index:

```python
df = pd.read_csv('fisier.csv')                  # identificatorul rămâne coloană
# sau
df = pd.read_csv('fisier.csv', index_col=0)     # prima coloană devine index
```

## Selectare și filtrare

```python
# Selectează coloane
df[['Judet', 'Sal', 'PIB']]

# O coloană (Series)
df['Sal']

# loc: etichete și condiții
cluj = df.loc[df['Judet'] == 'Cluj']

# iloc: poziții numerice; intervalul din dreapta nu este inclus
randuri = df.iloc[10:16]
```

Pentru mai multe condiții, fiecare condiție trebuie pusă între paranteze:

```python
media_sal = df['Sal'].mean()
mediana_csom = df['CSom'].median()

selectat = df.loc[
    (df['Macroregiunea'] == 1) & (df['Sal'] > media_sal),
    ['Judet', 'Sal']
]

# OR logic
selectat_or = df[(df['Sal'] > media_sal) | (df['PIB'] > 50000)]

# Același tip de filtrare cu query; @ indică o variabilă Python
selectat_query = df.query('Macroregiunea == 1 and CSom < @mediana_csom')
```

Folosește `&` și `|` pentru măști Pandas, nu `and`/`or` în expresiile dintre paranteze.

## Valori lipsă

```python
# Câte NaN sunt în fiecare coloană?
df.isna().sum()

# Rânduri care au cel puțin o valoare lipsă
randuri_cu_lipsuri = df[df.isna().any(axis=1)]

# Elimină rândurile cu cel puțin un NaN; df original rămâne neschimbat
fara_lipsuri = df.dropna()

# Elimină rânduri doar dacă lipsesc ambele coloane selectate
fara_pib_sau_viata = df.dropna(subset=['PIB_loc', 'SperantaViata'])
```

Înainte să înlocuiești date, copiază tabelul dacă vrei să păstrezi originalul:

```python
t = df.copy()
t['SpectatoriS'] = t['SpectatoriS'].fillna(t['SpectatoriS'].median())
```

### Imputare pe grup

`transform` repetă statistica grupului pentru fiecare rând, deci rezultatul se aliniază cu tabelul inițial.

```python
# Mediana pe regiune pentru fiecare județ/țară
mediana_grup = df.groupby('Region')['Somaj'].transform('median')
t = df.copy()
t['Somaj'] = t['Somaj'].fillna(mediana_grup)

# Mai întâi mediana regiunii; ce rămâne NaN se completează cu mediana globală
mediane_grup = df.groupby('Region')[variabile].transform('median')
t[variabile] = (
    t[variabile]
    .fillna(mediane_grup)
    .fillna(t[variabile].median())
)
```

Pentru imputare globală simultană pe mai multe coloane numerice:

```python
mediane = df[variabile].median()
t[variabile] = df[variabile].fillna(mediane)
```

`fillna` cu o serie indexată pe numele coloanelor aplică mediana corespunzătoare fiecărei coloane. Nu calcula media pe tot DataFrame-ul dacă există coloane text.

### Zéro suspect tratat ca lipsă

Dacă cerința spune că `0` înseamnă „indisponibil”, transformă numai în coloanele cerute:

```python
coloane_zero_lipsa = ['Comert', 'Investitii', 'Agricultura', 'Industrie', 'CO2_loc']
t = df.copy()
t[coloane_zero_lipsa] = t[coloane_zero_lipsa].replace(0, np.nan)
```

Apoi impută NaN-urile conform cerinței (de exemplu, mediana pe regiune).

## Coloane noi, categorii și ranguri

Operațiile pe coloane sunt vectorizate: se aplică tuturor rândurilor fără buclă.

```python
# Raport între două coloane
df['PIB_per_salariat'] = df['PIB'] / df['SalariatiC']

# Condiție simplă -> boolean
df['SporPozitiv'] = df['RS'] > 0

# Două rezultate posibile
conditie = (df['PIB_loc'] > 20000) & (df['Internet'] > 50)
df['Dezvoltata'] = np.where(conditie, 'Da', 'Nu')
```

Pentru mai multe reguli cu prioritate, folosește `np.select`:

```python
conditii = [df['Agricultura'] > 20, df['Industrie'] > 35]
valori = ['Agrara', 'Industriala']
df['Tip_economie'] = np.select(conditii, valori, default='Servicii')
```

Ordinea condițiilor contează: prima condiție adevărată câștigă.

- `cut` = intervale stabilite de tine.
- `qcut` = grupuri cu aproximativ același număr de observații.

```python
df['Categorie_venit'] = pd.cut(
    df['PIB_loc'],
    bins=[0, 5000, 20000, 50000, np.inf],
    labels=['Scazut', 'Mediu', 'Ridicat', 'Foarte ridicat']
)
df['NivelSalarial'] = pd.qcut(
    df['Sal'], q=3, labels=['scazut', 'mediu', 'ridicat']
)
```

Rang descrescător: cea mai mare valoare primește rangul 1.

```python
df['RangExport'] = df['Export'].rank(ascending=False, method='min')
top5 = df.nlargest(5, 'PIB')
ultimele5 = df.nsmallest(5, 'Sal')
```

## Grupare: agg, transform, pivot

### `groupby` și `agg`

`groupby` formează grupuri; `agg` calculează statistici și întoarce, de regulă, un rând per grup.

```python
# O statistică
df.groupby('Regiunea')['Sal'].mean()

# Statistici diferite, cu nume explicite
rezumat = df.groupby('Regiunea').agg(
    Sal_mediu=('Sal', 'mean'),
    Somaj_mediu=('CSom', 'mean'),
    PIB_median=('PIB', 'median'),
    Nr_judete=('Judet', 'count')
)

# Funcții multiple pentru aceeași coloană
df.groupby('Macroregiunea')['PIB'].agg(['mean', 'median', 'std'])
```

- `count()` numără valori nenule dintr-o coloană.
- `size()` numără rândurile grupului, inclusiv rândurile cu valori lipsă în alte coloane.
- `value_counts()` numără valorile unei singure coloane.
- `idxmax()` întoarce eticheta poziției maxime, nu valoarea maximă.

### `agg` versus `transform`

- `agg('mean')`: valoare agregată per grup; rezultat comprimat.
- `transform('mean')`: aceeași medie atribuită fiecărui membru al grupului; rezultat de aceeași lungime ca datele inițiale.

```python
# O medie per regiune
medii = df.groupby('Region')['PIB_loc'].agg('mean')

# O medie pentru fiecare țară, aliniată cu rândurile inițiale
medie_pentru_fiecare_tara = df.groupby('Region')['PIB_loc'].transform('mean')
df['PIB_rel_regiune'] = df['PIB_loc'] / medie_pentru_fiecare_tara
```

Folosire pentru standardizare în grup:

```python
grup = df.groupby('Region')['PIB_loc']
z_in_regiune = grup.transform(lambda s: (s - s.mean()) / s.std())
```

### Pivot și filtrare de grupuri

```python
# Rezumat tip tabel pivot
pd.pivot_table(df, index='Macroregiunea', values=['Sal', 'Pensie'], aggfunc='mean')

# Păstrează numai țările din regiunile cu cel puțin 30 de țări
nr_tari = df.groupby('Region')['Country'].transform('count')
tari_regiuni_mari = df[nr_tari >= 30]

# Filtrare folosind o statistică agregată pe grup
regiuni_bune = df.groupby('Region').filter(lambda g: g['SperantaViata'].mean() > 72)
```

## NumPy: tablouri, statistici și măști

```python
sal = df['Sal'].to_numpy()
X = df[['Sal', 'PIB', 'CSom', 'Pensie']].to_numpy()

sal.shape      # dimensiuni
sal.ndim       # număr de axe
sal.dtype      # tipul elementelor
```

`axis=0` calculează pe rânduri, separat pentru fiecare coloană; `axis=1` calculează separat pentru fiecare rând.

```python
# Centrare pe coloane: media fiecărei coloane devine aproximativ 0
X_centrat = X - X.mean(axis=0)

# Min-max pe coloane: fiecare coloană ajunge între 0 și 1
X_minmax = (X - X.min(axis=0)) / (X.max(axis=0) - X.min(axis=0))

# z-score cu NumPy
z = (sal - sal.mean()) / sal.std()
```

Pandas `std()` folosește implicit `ddof=1`; NumPy `np.std()` folosește implicit `ddof=0`. Pentru a potrivi Pandas:

```python
np.std(sal, ddof=1)
```

### NaN, percentilă, sortare

```python
x = df['SpectatoriS'].to_numpy()
np.mean(x)       # devine NaN dacă x conține NaN
np.nanmean(x)    # ignoră NaN
np.nanstd(x)     # ignoră NaN
np.where(np.isnan(x))[0]  # pozițiile NaN

p75 = np.percentile(sal, 75)
masca = sal > p75
nr_peste_p75 = masca.sum()

# Indicii primelor 5 valori descrescătoare
idx = np.argsort(df['Export'].to_numpy())[::-1][:5]
nume_top5 = df['Judet'].iloc[idx]
```

### Corelație și outlieri IQR

```python
coloane = ['Sal', 'PIB', 'CSom', 'Pensie']
R = np.corrcoef(df[coloane].to_numpy(), rowvar=False)
# alternativ: df[coloane].corr()

q1, q3 = df['PIB'].quantile([0.25, 0.75])
iqr = q3 - q1
limita_jos = q1 - 1.5 * iqr
limita_sus = q3 + 1.5 * iqr
outlieri = df[(df['PIB'] < limita_jos) | (df['PIB'] > limita_sus)]
```

IQR este intervalul dintre quartila 3 și quartila 1. Regula `1.5 * IQR` este un criteriu uzual de semnalare a valorilor extreme, nu dovada că datele sunt greșite.

## Matplotlib

```python
# Histogramă
plt.hist(df['Sal'], bins=10, edgecolor='black')
plt.axvline(df['Sal'].mean(), color='red', linestyle='--')
plt.xlabel('Salariu')
plt.ylabel('Număr de județe')
plt.title('Distribuția salariilor')
plt.show()

# Scatter: relația dintre salariu și PIB
plt.scatter(df['Sal'], df['PIB'], c=df['Macroregiunea'], cmap='viridis')
plt.xlabel('Sal')
plt.ylabel('PIB')
plt.colorbar(label='Macroregiunea')
plt.show()
```

- Histogramă: forma distribuției unei variabile.
- `bar` / `barh`: comparații între categorii.
- Scatter: relația dintre două variabile numerice.
- Boxplot: compară distribuția între grupuri și poate evidenția valori extreme.
- `fig, axes = plt.subplots(2, 2)`: creează patru zone de desen într-o figură.
- `fig.tight_layout()` reduce suprapunerile; `fig.savefig('rezumat.png', dpi=150)` salvează figura.
- Scala logaritmică poate face vizibile valori mici când datele au un interval foarte larg; folosește-o când datele sunt pozitive.

Regresie liniară simplă din seminar:

```python
panta, intercept = np.polyfit(df['Sal'], df['PIB'], 1)
x_linie = np.linspace(df['Sal'].min(), df['Sal'].max(), 100)
y_linie = intercept + panta * x_linie
```

Panta descrie schimbarea estimată a lui `PIB` pentru o unitate în plus la `Sal`; asocierea nu demonstrează cauzalitate.

## Seminarul 3: join-uri și indicatori

Fișierele seminarului:

- `IndustriaAlimentara.csv`: `Siruta`, localitate și numărul angajaților pe activități.
- `PopulatieLocalitati.csv`: `Siruta`, `Judet`, `Populatie`.
- `Coduri_Judete.csv`: `IndicativJudet`, `NumeJudet`, `Regiune`.
- `Coduri_Regiuni.csv`: maparea regiune–macroregiune.

Cheile principale sunt `Siruta` pentru localități și codul județului pentru județe. Verifică numele coloanelor din fișiere înainte de `merge`.

```python
activitati = ['Carne', 'Peste', 'LegumeFructe', 'Uleiuri',
              'Lactate', 'Morarit', 'Panificatie']

combinat = industria.merge(
    populatie[['Siruta', 'Judet', 'Populatie']], on='Siruta'
)
combinat = combinat.merge(
    coduri_judete[['IndicativJudet', 'Regiune']],
    left_on='Judet', right_on='IndicativJudet'
)
```

**1. Localități cu angajați:** însumează activitățile pe rând și filtrează totalul pozitiv.

```python
total = industria[activitati].sum(axis=1)
cu_angajati = industria.loc[total > 0]
```

**2. Procent din totalul localității:** împarte fiecare activitate la totalul rândului.

```python
total = industria[activitati].sum(axis=1)
procente = industria[activitati].div(total, axis=0) * 100
```

**3. Ponderea angajaților în populație pe județ:** însumează angajații și populația după județ, apoi împarte. Asigură-te că numărătorul și numitorul sunt la aceeași unitate (județ).

```python
angajati_judet = combinat.groupby('Judet')[activitati].sum().sum(axis=1)
populatie_judet = combinat.groupby('Judet')['Populatie'].sum()
pondere = angajati_judet / populatie_judet
```

**4. Activitate dominantă:** întâi agregă angajații pe județ, apoi obține numele coloanei maxime.

```python
pe_judet = combinat.groupby('Judet')[activitati].sum()
activitate_dominanta = pe_judet.idxmax(axis=1)  # numele activității
valoare_maxima = pe_judet.max(axis=1)            # numărul de angajați
```

**5. Medie ponderată pe regiune:** ponderea fiecărei localități este populația sa.

```python
weighted = combinat[activitati].mul(combinat['Populatie'], axis=0)
suma_ponderata = weighted.groupby(combinat['Regiune']).sum()
suma_pop = combinat.groupby('Regiune')['Populatie'].sum()
media_ponderata = suma_ponderata.div(suma_pop, axis=0)
```

Formula pentru fiecare activitate: `sum(angajati_localitate * populatie_localitate) / sum(populatie_localitate)`.

**6. Indicele de localizare:** ponderea județului în angajații unei activități, împărțită la ponderea județului în populația națională.

```python
A = pe_judet[activitati]  # rânduri = județe, coloane = activități
P = populatie_judet
pondere_A = A.div(A.sum(axis=0), axis=1)
pondere_P = P / P.sum()
IL = pondere_A.div(pondere_P, axis=0)

specializare_max = IL.max(axis=1)
activitate_max = IL.idxmax(axis=1)
```

`IL > 1` înseamnă o concentrare a activității mai mare decât ar sugera ponderea județului în populație. `idxmax` returnează activitatea asociată indicelui maxim.

Încălzirea cu magazine folosește aceeași logică: aduci populația cu `merge`, calculezi totaluri pe oraș și verifici ponderile. Suma ponderilor magazinelor din același oraș ar trebui să fie 1.

## Recapitulare WDI

În `exercitii_pandas.ipynb`, datele sunt încărcate cu codul țării ca index. `variabile` conține coloanele numerice; `Country` și `Region` sunt text.

### Indicatori noi

```python
t = df.copy()
t['Servicii'] = 100 - t['Agricultura'] - t['Industrie']
t['PIB_log'] = np.log(t['PIB_loc'])
t['Raport_Natalitate_Fertilitate'] = (
    t['Natalitate'] / t['Fertilitate']
).round(2)
t['Speranta_peste_75'] = t['SperantaViata'] > 75
```

`np.log` este logaritm natural. Verifică dacă variabila este pozitivă înainte de logaritm.

### Discretizare și tabele de frecvență

```python
t['Categorie_venit'] = pd.cut(
    t['PIB_loc'], [0, 5000, 20000, 50000, np.inf],
    labels=['Scazut', 'Mediu', 'Ridicat', 'Foarte ridicat']
)
pd.crosstab(t['Categorie_venit'], t['Quartila_speranta'])
```

`crosstab` numără combinațiile dintre două categorii.

### Eliminarea coloanelor

```python
# Prin nume
t1 = df.drop(columns=['ISD', 'Comert'])

# Păstrează coloanele numerice
numerice = df.select_dtypes(include='number')

# Elimină coloanele cu prea multe valori lipsă
procent_lipsa = df.isna().mean()
coloane_pastrate = procent_lipsa[procent_lipsa <= 0.15].index
t2 = df[coloane_pastrate]
```

`isna().mean()` dă proporția de lipsuri, pentru că `True` se comportă ca 1 și `False` ca 0.

### Corelații puternice o singură dată

Matricea de corelație este simetrică, deci perechea A–B apare și ca B–A. Triunghiul superior evită dublurile:

```python
corr = t[variabile].corr()
upper = corr.where(np.triu(np.ones(corr.shape, dtype=bool), k=1))
perechi_puternice = upper.stack()[lambda s: s.abs() > 0.85]
```

### Grupuri și ranguri

```python
# Media PIB pe regiune: un rând per regiune
medii = t.groupby('Region')['PIB_loc'].agg('mean')

# Țara primește media regiunii sale; un rând per țară
media_tarii = t.groupby('Region')['PIB_loc'].transform('mean')

# Câte țări sunt în fiecare combinație regiune–categorie
numar = t.groupby(['Region', 'Categorie_venit'], observed=True).size()

# Rang 1 = valoarea cea mai mare
rang = df.dropna(subset=['PIB_loc', 'SperantaViata']).assign(
    Rang_PIB=lambda x: x['PIB_loc'].rank(ascending=False),
    Rang_Speranta=lambda x: x['SperantaViata'].rank(ascending=False)
)
```

`observed=True` cere grupurile observate efectiv pentru categorii; util când o categorie posibilă nu apare în date.

## Modulul `functii.py`

- `nan_replace(x)` încearcă să completeze NaN dintr-un tablou cu media coloanei. Modifică tabloul transmis și nu returnează un tablou nou.
- `salvare_matrice(x, ...)` creează un DataFrame cu etichete opționale și îl scrie în CSV.
- `calcul_inertii(x, y)` calculează suma distanțelor euclidiene la pătrat față de centre. În calculul pe grupuri, codul pare să folosească din greșeală toate rândurile `x`, nu doar rândurile grupului `x_`; pentru inerția în interiorul grupului, distanțele ar trebui calculate pe `x_`.

## Capcane frecvente la test

1. `loc` = etichete/condiții; `iloc` = poziții numerice.
2. Pune paranteze în jurul fiecărei condiții combinate cu `&` sau `|`.
3. `axis=1` = calcule pe rând; `axis=0` = calcule pe coloană.
4. `max()` dă valoarea; `idxmax()` dă eticheta/coloana unde apare valoarea.
5. `agg` comprimă grupul; `transform` păstrează câte un rezultat pentru fiecare rând inițial.
6. `cut` folosește praguri alese; `qcut` creează grupuri pe cuantile.
7. `np.mean` propagă NaN; `np.nanmean` îl ignoră.
8. `pandas.std()` și `np.std()` au implicit valori diferite pentru `ddof`.
9. `merge` cere chei compatibile; după join verifică `shape`, coloanele și eventual valorile lipsă.
10. Lucrează pe `.copy()` dacă trebuie să păstrezi datele inițiale.
11. Nu interpreta corelația ca dovadă de cauzalitate.
12. La medii ponderate, verifică explicit formula și coloana folosită ca pondere.

### Mini-șablon de rezolvare

Pentru orice cerință, identifică mai întâi:

1. **Unitatea:** rând, coloană, grup, județ, localitate sau țară?
2. **Operația:** filtrare, agregare, transformare, join sau grafic?
3. **Forma așteptată:** un rezultat pe grup (`agg`) sau unul pe fiecare rând (`transform`)?
4. **Lipsuri și index:** cum sunt tratate valorile NaN și ce cheie aliniază tabelele?
5. **Verificare:** folosește `head()`, `shape`, `isna().sum()` sau compară două metode echivalente.

# Anexa: exerciții tipice rezolvate

Exemplele de mai jos modelează tipuri de cerințe care apar în seminarii și recapitulare. Codul este intenționat apropiat de exercițiile din materiale, dar trebuie să adaptezi numele coloanelor și fișierelor la cerința de la test. Presupune că ai rulat importurile `pandas`, `numpy` și, pentru grafice, `matplotlib.pyplot`.

## A. Citește datele, verifică dimensiunea și filtrează

**Cerință posibilă:** Citește datele județelor, afișează forma tabelului și păstrează doar județele din macroregiunea 1 cu salariul peste media națională.

```python
df = pd.read_csv('./data_in/Teritorial_2022.csv')
print(df.shape)
print(df[['Judet', 'Macroregiunea', 'Sal']].head())

media_sal = df['Sal'].mean()
rezultat = df.loc[
    (df['Macroregiunea'] == 1) & (df['Sal'] > media_sal),
    ['Judet', 'Sal']
]
```

**De ce funcționează:** media este calculată o dată; masca selectează rândurile care îndeplinesc ambele condiții; lista de coloane limitează rezultatul la ce cere întrebarea.

## B. Numără și completează valori lipsă

**Cerință posibilă:** Afișează numărul de NaN pentru fiecare coloană, apoi completează `SpectatoriS` cu mediana globală și `SalariatiC` cu media regiunii.

```python
print(df.isna().sum())

completat = df.copy()
completat['SpectatoriS'] = completat['SpectatoriS'].fillna(
    completat['SpectatoriS'].median()
)
media_regiune = completat.groupby('Regiunea')['SalariatiC'].transform('mean')
completat['SalariatiC'] = completat['SalariatiC'].fillna(media_regiune)

print(completat[['SpectatoriS', 'SalariatiC']].isna().sum())
```

**Verificare:** dacă încă există NaN, verifică dacă anumite regiuni nu au nicio valoare validă pentru acea coloană. `transform` este ales pentru că întoarce o valoare aliniată fiecărui rând.

## C. Creează o variabilă, categorii și rang

**Cerință posibilă:** Calculează PIB per salariat, împarte salariile în trei niveluri și clasifică județele după export.

```python
df['PIB_per_salariat'] = df['PIB'] / df['SalariatiC']
df['NivelSalarial'] = pd.qcut(
    df['Sal'], q=3,
    labels=['scazut', 'mediu', 'ridicat']
)
df['RangExport'] = df['Export'].rank(ascending=False, method='min')

print(df.nlargest(5, 'PIB_per_salariat')[
    ['Judet', 'PIB_per_salariat', 'NivelSalarial', 'RangExport']
])
```

**De ce `qcut`:** împarte județele în trei grupuri de mărime apropiată. Dacă cerința dă praguri exacte, alege `pd.cut`, nu `qcut`.

## D. Rezumat pe grup și grupul cu totalul maxim

**Cerință posibilă:** Calculează salariul mediu, salariul median și PIB-ul total pe regiune; află regiunea cu PIB total maxim.

```python
pe_regiune = df.groupby('Regiunea').agg(
    Sal_mediu=('Sal', 'mean'),
    Sal_median=('Sal', 'median'),
    PIB_total=('PIB', 'sum')
)
regiune_max = pe_regiune['PIB_total'].idxmax()
print(pe_regiune)
print('Regiunea cu PIB total maxim:', regiune_max)
```

`idxmax()` returnează eticheta rândului cu valoarea maximă; `max()` ar returna doar valoarea numerică.

## E. Adaugă media grupului la fiecare rând

**Cerință posibilă:** Adaugă media PIB-ului regiunii la fiecare țară și marchează țările care sunt peste media regiunii.

```python
media_regiune = tari.groupby('Region')['PIB_loc'].transform('mean')
tari['PIB_mediu_regiune'] = media_regiune
tari['Peste_media_regiunii'] = tari['PIB_loc'] > media_regiune

numar_peste = tari.groupby('Region')['Peste_media_regiunii'].sum()
```

`sum()` pe valori booleene numără câte `True` sunt. Folosește `agg` dacă vrei numai rezumatul regional; `transform` dacă vrei rezultatul repetat pentru fiecare țară.

## F. Tabel de frecvență / pivot

**Cerință posibilă:** Numără țările pe fiecare combinație regiune și categorie de venit.

```python
numar = tari.groupby(
    ['Region', 'Categorie_venit'], observed=True
).size()

# Categorii de venit pe coloane; combinațiile absente devin 0
tabel = numar.unstack(fill_value=0)

# Alternativ, direct cu pivot_table
tabel2 = tari.pivot_table(
    index='Region', columns='Categorie_venit',
    values='Country', aggfunc='count', fill_value=0,
    observed=True
)
```

`size()` numără rândurile. `count()` numără valorile nenule ale coloanei alese.

## G. Standardează datele cu Pandas sau NumPy

**Cerință posibilă:** Calculează scorurile z pentru PIB, apoi verifică media și abaterea standard.

```python
pib = df['PIB'].to_numpy()
z = (pib - pib.mean()) / pib.std()
print(z.mean(), z.std())  # aproximativ 0 și 1
```

Pentru mai multe variabile, pe coloane:

```python
coloane = ['Sal', 'PIB', 'CSom', 'Pensie']
X = df[coloane].to_numpy()
X_z = (X - X.mean(axis=0)) / X.std(axis=0)
```

Dacă trebuie să potrivești abaterea standard Pandas, folosește `X.std(axis=0, ddof=1)`. Dacă tabloul poate conține NaN, folosește `np.nanmean` și `np.nanstd` sau curăță/impută valorile înainte.

## H. Detectează valori extreme cu IQR

**Cerință posibilă:** Găsește județele cu PIB în afara limitelor IQR.

```python
q1, q3 = df['PIB'].quantile([0.25, 0.75])
iqr = q3 - q1
limita_jos = q1 - 1.5 * iqr
limita_sus = q3 + 1.5 * iqr

masca_outlier = (df['PIB'] < limita_jos) | (df['PIB'] > limita_sus)
outlieri = df.loc[masca_outlier, ['Judet', 'PIB']]
```

Operatorul `|` înseamnă „sub limita de jos sau peste limita de sus”. Păstrează parantezele în jurul fiecărei comparații.

## I. Combină datele de localitate prin join

**Cerință posibilă:** Adu populația și județul lângă numărul de angajați din industria alimentară.

```python
industria = pd.read_csv('./data_in/IndustriaAlimentara.csv')
populatie = pd.read_csv('./data_in/PopulatieLocalitati.csv')

combinat = industria.merge(
    populatie[['Siruta', 'Judet', 'Populatie']],
    on='Siruta', how='left'
)
print(combinat.shape)
print(combinat[['Siruta', 'Localitate', 'Judet', 'Populatie']].head())
```

`how='left'` păstrează toate rândurile din `industria`, chiar dacă nu se găsește o potrivire în tabelul populației. Verifică după join dacă `Populatie` are valori lipsă; poate însemna că anumite coduri nu s-au potrivit.

## J. Procentul fiecărei activități într-o localitate

**Cerință posibilă:** Calculează ce procent din angajații localității lucrează în fiecare activitate.

```python
activitati = ['Carne', 'Peste', 'LegumeFructe', 'Uleiuri',
              'Lactate', 'Morarit', 'Panificatie']
total = industria[activitati].sum(axis=1)

# Fiecare celulă se împarte la totalul rândului corespunzător
procente = industria[activitati].div(total, axis=0) * 100

# Opțional, atașează procentele la identificatorul localității
rezultat = pd.concat([industria[['Siruta', 'Localitate']], procente], axis=1)
```

Dacă totalul este zero, procentele nu sunt definite. Filtrează întâi localitățile cu total pozitiv, dacă așa cere enunțul.

## K. Găsește activitatea dominantă pe județ

**Cerință posibilă:** Afișează, pentru fiecare județ, activitatea care are cei mai mulți angajați.

```python
# `combinat` trebuie să conțină coloanele activităților și `Judet`
pe_judet = combinat.groupby('Judet')[activitati].sum()
dominanta = pe_judet.idxmax(axis=1)
maxim = pe_judet.max(axis=1)

rezultat = pd.DataFrame({
    'Activitate_dominanta': dominanta,
    'Nr_angajati': maxim
})
```

Se însumează mai întâi activitățile pentru toate localitățile din județ. `idxmax(axis=1)` caută numele coloanei maxime pe fiecare rând.

## L. Calculează o medie ponderată pe regiune

**Cerință posibilă:** Calculează media ponderată a angajaților pe activitate, folosind populația localității ca pondere.

```python
# `combinat` trebuie să aibă `Regiune`, `Populatie` și activitățile
weighted = combinat[activitati].mul(combinat['Populatie'], axis=0)
suma_weighted = weighted.groupby(combinat['Regiune']).sum()
suma_populatie = combinat.groupby('Regiune')['Populatie'].sum()
media_ponderata = suma_weighted.div(suma_populatie, axis=0)
```

Pentru o activitate, formula este `sum(x_localitate * populatie_localitate) / sum(populatie_localitate)`. Nu confunda media ponderată cu media simplă a valorilor localităților.

## M. Calculează indicele de localizare și specializarea maximă

**Cerință posibilă:** Pentru fiecare județ și activitate, compară ponderea județului în angajații naționali ai activității cu ponderea județului în populația națională.

```python
# `A`: tabel județe x activități, cu totaluri de angajați
# `pop_judet`: Series indexat cu același cod de județ
pondere_angajati = A.div(A.sum(axis=0), axis=1)
pondere_populatie = pop_judet / pop_judet.sum()
IL = pondere_angajati.div(pondere_populatie, axis=0)

rezultat = pd.DataFrame({
    'Indice_maxim': IL.max(axis=1),
    'Activitate': IL.idxmax(axis=1)
}).sort_values('Indice_maxim', ascending=False)
```

Verifică alinierea indicilor: indexul lui `A` și al lui `pop_judet` trebuie să folosească aceleași coduri de județ. `IL > 1` indică specializare relativă mai mare decât ponderea populației.

## N. Fă un grafic și salvează-l

**Cerință posibilă:** Compară distribuția salariilor și marchează media.

```python
fig, ax = plt.subplots(figsize=(8, 5))
ax.hist(df['Sal'].dropna(), bins=10, edgecolor='black')
ax.axvline(df['Sal'].mean(), color='red', linestyle='--', label='Media')
ax.set(title='Distribuția salariilor', xlabel='Salariu', ylabel='Număr de județe')
ax.legend()
fig.tight_layout()
fig.savefig('distributie_salarii.png', dpi=150, bbox_inches='tight')
plt.show()
```

Pentru grafice comparative, poți grupa întâi datele (`groupby`) și apoi desena valorile agregate. `dropna()` în histograma de mai sus evită transmiterea valorilor lipsă la grafic.

## O. Salvează rezultatul într-un CSV

**Cerință posibilă:** Scrie tabelul final în fișierul cerut.

```python
rezultat.to_csv('Cerinta1.csv', index=False)
```

Folosește `index=False` dacă indexul tabelului nu trebuie să devină o coloană suplimentară. Dacă indexul conține codurile de județ/regiune cerute în rezultat, păstrează-l sau resetează-l explicit:

```python
rezultat.reset_index().to_csv('Cerinta1.csv', index=False)
```

## P. Șablon de răspuns în timpul testului

1. Citește enunțul și notează **unitatea** rezultatului: rând, localitate, județ, regiune sau țară.
2. Identifică **cheile** de grupare sau de join.
3. Scrie întâi operația de bază: mască, `groupby`, `merge`, `transform` sau calcul vectorizat.
4. Verifică rezultatul: `head()`, `shape`, `isna().sum()` și, dacă e cazul, totalurile/procentele.
5. Salvează doar după ce forma și coloanele sunt corecte.
