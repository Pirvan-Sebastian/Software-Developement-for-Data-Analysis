# Cheat sheet rapid — Python pentru analiza datelor

Ghid scurt pentru test. Ideea de baza: **incarca tabelul → intelege coloanele → filtreaza sau grupeaza → verifica rezultatul → salveaza**.

## 1. Incarca si priveste datele

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

df = pd.read_csv('fisier.csv')
```

Un **DataFrame** este tabelul. O **coloana** este o Series.

```python
df.head()       # primele randuri
df.shape        # (randuri, coloane)
df.info()       # tipuri si valori completate
df.describe()   # statistici numerice
```

Inainte sa calculezi, intreaba-te: **ce reprezinta un rand?** Tara, judet sau localitate?

## 2. Alege coloane si filtreaza randuri

```python
df[['Judet', 'Sal', 'PIB']]       # cateva coloane
df['Sal']                         # o singura coloana

df.loc[df['Judet'] == 'Cluj']    # dupa conditie/eticheta -- df['Judet'] Valaorea de pe coloana judet este Cluj
df.iloc[0:5]                      # primele 5 pozitii
```

Mai multe conditii: pune fiecare comparatie intre paranteze. `&` inseamna SI, `|` inseamna SAU.

```python
media = df['Sal'].mean()
rezultat = df[(df['Sal'] > media) & (df['Macroregiunea'] == 1)]
```

## 3. Valori lipsa (NaN)

```python
df.isna().sum()             # cate lipsuri are fiecare coloana
df.dropna()                  # elimina randurile cu cel putin un NaN
```

`dropna(subset=['A', 'B'])` elimina randul daca lipseste **oricare** dintre A sau B. `how='all'` il elimina doar daca lipsesc **ambele**.

Completeaza lipsurile pe o copie, ca originalul sa ramana:

```python
t = df.copy()
t['Sal'] = t['Sal'].fillna(t['Sal'].median())
```

Pentru mediana regiunii, foloseste `transform`: da o mediana aliniata fiecarui rand.

```python
mediana_regiune = t.groupby('Region')['Somaj'].transform('median')
t['Somaj'] = t['Somaj'].fillna(mediana_regiune)
```

## 4. Calculeaza coloane noi si categorii

Calculele pe coloane se aplica automat pe toate randurile:

```python
df['PIB_per_salariat'] = df['PIB'] / df['SalariatiC']
df['SporPozitiv'] = df['RS'] > 0
```

Conditii:

```python
df['Dezvoltata'] = np.where(
    (df['PIB_loc'] > 20000) & (df['Internet'] > 50), 'Da', 'Nu'
)
```

Categorii cu praguri fixe folosesc `pd.cut`; grupuri de marimi apropiate folosesc `pd.qcut`:

```python
df['NivelSalariu'] = pd.qcut(df['Sal'], q=3,
                             labels=['mic', 'mediu', 'mare'])
```

Atentie la limite: `pd.cut` include implicit capatul din dreapta. Daca enuntul are praguri exacte, stabileste explicit unde intra egalitatea. Pentru regulile WDI din recapitulare:

```python
x = df['PIB_loc']
conditii = [x < 5000, x < 20000, x <= 50000]
categorii = np.select(conditii,
                      ['Scazut', 'Mediu', 'Ridicat'],
                      default='Foarte ridicat')
df['Categorie_venit'] = pd.Series(categorii, index=df.index).where(x.notna())
```

## 5. Grupeaza: `agg` sau `transform`?

- **`agg`**: un rezultat pe grup — bun pentru tabel de rezumat.
- **`transform`**: un rezultat pentru fiecare rand — bun pentru calcule/imputari pe grup.

```python
# Salariul mediu pe regiune: cate un rand per regiune
rezumat = df.groupby('Region').agg(Sal_mediu=('Sal', 'mean'))

# Media regiunii atasata fiecarei tari
media_regiune = df.groupby('Region')['PIB_loc'].transform('mean')
df['PIB_fata_de_medie'] = df['PIB_loc'] / media_regiune
```

Pentru valoarea cea mai mare: `max()` da **valoarea**; `idxmax()` da **numele coloanei/randului**. `groupby(...).size()` numara randurile grupului; `groupby(...).filter(...)` pastreaza grupuri intregi care trec conditia.

```python
df.nlargest(5, 'PIB')                 # top 5
activitati = ['Carne', 'Peste', 'LegumeFructe', 'Uleiuri',
              'Lactate', 'Morarit', 'Panificatie']
# Seminarul 3: loc este tabelul obtinut dupa merge.
dominanta = loc.groupby('Judet')[activitati].sum().idxmax(axis=1)
```

## 6. NumPy si statistici

`axis=1` = calculeaza pe rand; `axis=0` = calculeaza pe coloana.

```python
x = df['Sal'].to_numpy()
np.nanmean(x)                         # media ignorand NaN
z = (x - np.nanmean(x)) / np.nanstd(x, ddof=1)  # z-score, ca Pandas
```

Pandas `std()` foloseste `ddof=1`; NumPy `np.std()` foloseste `ddof=0`. Pentru a potrivi Pandas: `np.std(x, ddof=1)`.

**Corelatie** masoara asocierea liniara, nu cauzalitate: `df[['Sal', 'PIB', 'CSom']].corr()`. **Outlieri IQR**:

```python
q1, q3 = df['PIB'].quantile([0.25, 0.75])
iqr = q3 - q1
outlieri = df[(df['PIB'] < q1 - 1.5*iqr) | (df['PIB'] > q3 + 1.5*iqr)]
```

## 7. Seminarul 3: uneste date si calculeaza ponderi

`Siruta` leaga localitatea de populatie. `merge` spune clar ce cheie foloseste:

```python
loc = industria.merge(
    populatie[['Siruta', 'Judet', 'Populatie']], on='Siruta', how='left'
)
```

Coloanele activitatilor alimentare: `Carne`, `Peste`, `LegumeFructe`, `Uleiuri`, `Lactate`, `Morarit`, `Panificatie`.

- Total pe localitate: `total = loc[activitati].sum(axis=1)`.
- Procente pe rand: `loc[activitati].div(total, axis=0) * 100`.
- Activitatea dominanta pe judet: grupeaza si insumeaza, apoi `idxmax(axis=1)`.
- **Media ponderata**: `sum(valoare * populatie) / sum(populatie)`.
- **Indice localizare**: `(ponderea angajatilor din activitate) / (ponderea populatiei)`. Daca `IL > 1`, activitatea e concentrata peste nivelul asteptat dupa populatie.

Dupa orice join, verifica `shape`, cheile si valorile lipsa.

## 8. Grafice si salvare

- Histograma = distributie; bara = comparatii; scatter = relatie intre doua variabile; boxplot = distributii pe grupuri.

```python
plt.hist(df['Sal'].dropna(), bins=10)
plt.title('Distributia salariilor')
plt.show()
```

Salveaza un tabel cu `index=False` daca indexul nu trebuie sa devina o coloana; daca indexul contine codurile cerute, foloseste `reset_index()`.

```python
rezultat.reset_index().to_csv('Cerinta.csv', index=False)
```

## Inainte sa predai

1. Am ales corect unitatea? (tara, judet, localitate, regiune)
2. Trebuie un rezultat pe grup (`agg`) sau pe fiecare rand (`transform`)?
3. Am tratat NaN si impartirea la zero?
4. Dupa `merge`, s-au pastrat randurile asteptate?
5. Am verificat cu `head()`, `shape` sau `isna().sum()`?
