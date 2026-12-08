Da, sigur. **O luăm de la zero**, fără să presupun că știi deja Python. Ideea importantă este să înțelegi ce reprezintă fiecare parte din cod, nu să memorezi rândurile pe de rost.

## 1. Cum citești codul Python

```python
salariu = 3000
```

`salariu` este numele unei variabile, iar `=` îi atribuie valoarea `3000`. Pentru a **compara** două valori, folosești `==`:

```python
salariu == 3000   # rezultat: True sau False
```

Textele se scriu între ghilimele, iar parantezele pătrate apar des când lucrezi cu liste sau coloane:

```python
nume = 'Alba'
coloane = ['Judet', 'Sal']
```

În Python, indentarea — spațiile de la începutul rândului — contează. Codul indentat poate face parte dintr-o funcție sau condiție.

## 2. Ce sunt Pandas și un DataFrame?

Pandas este biblioteca pe care o folosești pentru tabele. Gândește-te la un `DataFrame` ca la o foaie de calcul: coloanele au nume, iar fiecare rând reprezintă o observație.

```python
import pandas as pd

df = pd.DataFrame({
    'Judet': ['Alba', 'Cluj', 'Iasi'],
    'Sal': [3000, 5000, 4000],
    'Regiune': ['Centru', 'Centru', 'Nord-Est']
})
```

- `import pandas as pd` încarcă biblioteca și îi dă prescurtarea `pd`.
- `pd.DataFrame(...)` construiește tabelul.
- `df` este doar un nume ales pentru tabel; poate avea și alt nume.

Ca să citești un CSV:

```python
df = pd.read_csv('date.csv')
```

Pentru a vedea ce ai încărcat:

```python
df.head()       # primele rânduri
df.shape        # numărul de rânduri și coloane
df.info()       # tipurile coloanelor și valorile completate
```

În Python, `.` înseamnă că apelezi ceva asociat obiectului respectiv. De exemplu, `df.head()` apelează metoda `head` a tabelului `df`. Parantezele `()` spun: „execută metoda”.

## 3. Cum alegi coloane și rânduri?
! Pentru filtrare pe coloane folosesc:

```python
df['Sal']  #practic intre [] am conditie de filtrare a DataFrame si da Output la coloanele ce respecta conditiile
```

Alege o singură coloană, `Sal`. Rezultatul este o coloană Pandas, numită **Series**.

```python
df[['Judet', 'Sal']]
```

Alege două coloane. Parantezele pătrate duble apar fiindcă lista de coloane este ea însăși scrisă în `[]`.

! Pentru filtrare pe randuri folosesc:
- `loc` selectează folosind etichete sau condiții.
- `iloc` selectează folosind poziții numerice.

```python
df.loc[df['Judet'] == 'Cluj']  # rândurile unde Judet este Cluj
df.iloc[0:5]                   # rândurile de pe pozițiile 0,1,2,3,4
```

## 4. Cum funcționează un filtru?

```python
media = df['Sal'].mean()
peste_medie = df[df['Sal'] > media]
```

Citit pe bucăți:

1. `df['Sal']` ia coloana salariilor.
2. `.mean()` calculează media ei.
3. `df['Sal'] > media` compară fiecare salariu cu media și produce valori `True` sau `False`.
4. Parantezele exterioare `df[...]` păstrează rândurile unde rezultatul este `True`.

Pentru două condiții, folosește `&` pentru „și” și pune **fiecare condiție între paranteze**:(`&` inseamna SI, `|` inseamna SAU)

```python
selectat_SI = df[(df['Sal'] > 3500) & (df['Regiune'] == 'Centru')]
selectat_SAU = df[(df['Sal'] > 3500) | (df['Regiune'] == 'Centru')]
```



## 5. Cum se calculează pe rânduri sau coloane?

`axis` îți spune direcția calculului:

- `axis=1`: combină coloanele din fiecare rând. (STG + DRPT) 
```python
1+2+3
```
- `axis=0`: combină rândurile din fiecare coloană. (SUS - JOS)
```python
1
+
2
+
3
```

În Seminarul 3, fiecare rând reprezinta o localitate, iar activitățile sunt coloane:

```python
activitati = ['Carne', 'Peste', 'Lactate'] # tuplu cu titluri de coloane
total_localitate = df[activitati].sum(axis=1)
```

Asta adună  valorile de pe Coloanele `Carne`, `Peste` și `Lactate` **pentru fiecare localitate**.

## 6. Ce înseamnă valorile lipsă (NaN)?

`NaN` înseamnă că lipsește o valoare.

```python
df.isna().sum()
df.dropna()  # elimina randurile cu cel putin un NaN
```

`isna()` marchează valorile lipsă cu `True`, iar `sum()` le numără pe fiecare coloană.

Poți completa lipsurile cu o mediană:

```python
t = df.copy() # fac copie la df
t['Sal'] = t['Sal'].fillna(t['Sal'].median()) #filna(cu ce il umplu)
```

`copy()` creează o copie, ca să păstrezi `df` original. `fillna(...)` înlocuiește valorile lipsă cu valoarea din paranteze.

Pentru mediana regiunii, foloseste `transform`: pune pe fiecare rand valoarea medianei, nu doar rezultatul per grup.

```python
mediana_regiune = t.groupby('Region')['Somaj'].transform('median')
t['Somaj'] = t['Somaj'].fillna(mediana_regiune)
```

### Exemplu Inlocuire NaN cu Mediana Grup si Mediana Globala

```python
# Mai întâi mediana regiunii; ce rămâne NaN se completează cu mediana globală
mediane_grup = df.groupby('Region')['Somaj'].transform('median')

t['Somaj'] = (
    t['Somaj']
    .fillna(mediane_grup)
    .fillna(t['Somaj'].median())
)
```

Pentru imputare globală simultană pe mai multe coloane in acelasi timp:

```python
coloane=['Coloana1','Coloana2','Coloana3']

mediane = df[coloane].median()
t[coloane] = df[coloane].fillna(mediane)
```

## 7. Ce face `groupby`?

`groupby` împarte tabelul în grupuri după o coloană. Apoi poți calcula câte ceva pentru fiecare grup:

```python
df.groupby('Regiune')['Sal'].mean()
```

Se citește astfel: „grupează după regiune, ia salariile din fiecare grup și calculează media”. 

Practic face media pe bucati, bucatile fiind delimitate de a avea aceeasi regiune

### Diferența importantă: `agg` și `transform`

```python
df.groupby('Regiune')['Sal'].mean()
```

Dă **o medie pentru fiecare regiune**. -- Imi da o valoare per grup

```python
media_regiune = df.groupby('Regiune')['Sal'].transform('mean')
```

Dă **o valoare pentru fiecare rând**: media regiunii este repetată pentru fiecare județ sau țară din acea regiune.

 -- Da valoare pentru fiecare linie din tabel

Pe scurt: folosește `agg` pentru un **rezumat pe grup** și `transform` când vrei să pui rezultatul **înapoi lângă fiecare rând** — de exemplu, la imputarea valorilor lipsă pe regiune.

## 8. Coloane noi, NumPy și unirea tabelelor

Poți calcula o coloană din altele:

```python
df['PIB_per_salariat'] = df['PIB'] / df['SalariatiC']
df['SporPozitiv'] = df['RS'] > 0 #pune True/False in coloana SporPozitiv nou  creata
#Calculele pe coloane se aplica automat pe toate randurile
```

`np.where` alege între două rezultate în funcție de o condiție:
-- Practic e un if 
```python
import numpy as np

df['SporPozitiv'] = np.where(df['RS'] > 0, 'Da', 'Nu')
                   #np.where(Conditie, CAZ_TRUE, CAZ_FALSE)
```


 Folosim `pd.qcut` pentru a impartii valorile de pe o coloana în **x grupe** cu aproximativ același număr de rânduri:

```python
df['NivelSalariu'] = pd.qcut(df['Sal'], q=3, labels=['mic', 'mediu', 'mare'])

df['ColoanaNoua'] = pd.qcut(df['Coloana_verificata'],
                 q=nr_grupe,
                 labels=['nume_grupa1', 'nume_grupa2', 'nume_grupa3', ...])
```

Folosim `pd.cut` pentru  impartii valorile de pe o coloana în grupe reprezentate de **intervale** date de praguri fixe:

```python
df['NivelSalariu'] = pd.cut(
    df['Sal'],
    bins=[-float('inf'), 3000, 5000, float('inf')],
    labels=['mic', 'mediu', 'mare']
)

df['ColNoua'] = pd.cut(
    df['Col_Verif'],
    bins=['intervale_fixe'],
    labels=['nume_grupa1', 'nume_grupa2', ...]

    # exemplu intervale_fixe: (-inf,3000] , (3000,5000], (5000, +inf]
)
```

## 9. Grafice

- Histograma = distributie;

```python
plt.hist(df['Sal'].dropna(), bins=10)
plt.title('Distribuția salariilor')
plt.xlabel('Salariu')
plt.ylabel('Număr de observații')

plt.savefig('diagramaHist.png')
plt.show()
```
- Bara = comparatii;

```python
medii = df.groupby('Regiune')['Sal'].mean()

plt.bar(medii.index, medii.values)
plt.title('Salariul mediu pe regiune')
plt.xlabel('Regiune')
plt.ylabel('Salariu mediu')

plt.savefig('diagramaBara.png')
plt.show()
```
- Scatter = relatie intre doua variabile;

```python
plt.scatter(df['Sal'], df['PIB'])
plt.title('Salariu și PIB')
plt.xlabel('Salariu')
plt.ylabel('PIB')

plt.savefig('diagramaScatter.png')
plt.show()
```
- Boxplot = distributii pe grupuri.

```python
df.boxplot(column='Sal', by='Regiune')
plt.title('Distribuția salariilor pe regiune')
plt.suptitle('')
plt.xlabel('Regiune')
plt.ylabel('Salariu')

plt.savefig('diagramaBoxPlot.png')
plt.show()
```

## BONUS Salvare
Când salvezi un DataFrame în CSV, Pandas include implicit și indexul -> de obicei 0, 1, 2....

Dacă indexul e doar numerotare și nu-ți trebuie în fișier, scrii:

```python
df.to_csv('date.csv', index=False)
```
Dacă indexul conține informație importantă, de exemplu coduri sau nume de regiuni, `reset_index()` îl transformă într-o coloană obișnuită înainte de salvare:

```python
df.reset_index().to_csv('date.csv', index=False)
```

## BONUS
BONUS: În seminarul despre localități, `merge` unește tabelele folosind o cheie comună. `Siruta` identifică localitatea:

```python
loc = industria.merge(
    populatie[['Siruta', 'Judet', 'Populatie']],
    on='Siruta',
    how='left'
)
```

`how='left'` păstrează toate rândurile din tabelul din stânga (`industria`) și adaugă informațiile potrivite din `populatie`.


## !! Cum alegi metoda la test? !!

- „Calculează totalul pe localitate” → `sum(axis=1)`.
- „Calculează media pe regiune” → `groupby(...).agg(...)`.
- „Atașează media regiunii fiecărui rând” → `groupby(...).transform(...)`.
- „Găsește numele activității cu valoarea cea mai mare” → `idxmax()`.
- „Păstrează primele cinci valori” → `nlargest(5, ...)`.
- „Unește date despre localități” → `merge(..., on='Siruta')`.
- „Salvează rezultatul” → `rezultat.to_csv('fisier.csv', index=False)`.

După fiecare pas, verifică rezultatul cu `head()`, `shape` sau `isna().sum()`. Acestea te ajută să observi dacă ai selectat rândurile potrivite, dacă s-au pierdut date sau dacă au rămas valori lipsă.


# DE AICI NU AM MAI MODIFICAT EU ESTE PRELUAT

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

# Modele de Rezolvare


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
