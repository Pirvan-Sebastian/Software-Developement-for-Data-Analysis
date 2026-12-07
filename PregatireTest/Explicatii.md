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

```python
df['Sal']
```

Alege o singură coloană, `Sal`. Rezultatul este o coloană Pandas, numită **Series**.

```python
df[['Judet', 'Sal']]
```

Alege două coloane. Parantezele pătrate duble apar fiindcă lista de coloane este ea însăși scrisă în `[]`.

- `loc` selectează folosind etichete sau condiții.
- `iloc` selectează folosind poziții numerice.

```python
df.loc[df['Judet'] == 'Cluj']  # rândurile unde Judet este Cluj
df.iloc[0:2]                   # rândurile de pe pozițiile 0 și 1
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

Pentru două condiții, folosește `&` pentru „și” și pune **fiecare condiție între paranteze**:

```python
selectat = df[(df['Sal'] > 3500) & (df['Regiune'] == 'Centru')]
```

## 5. Cum se calculează pe rânduri sau coloane?

`axis` îți spune direcția calculului:

- `axis=1`: combină coloanele din fiecare rând.
- `axis=0`: combină rândurile din fiecare coloană.

În Seminarul 3, fiecare rând este o localitate, iar activitățile sunt coloane:

```python
activitati = ['Carne', 'Peste', 'Lactate']
total_localitate = df[activitati].sum(axis=1)
```

Asta adună `Carne`, `Peste` și `Lactate` **pentru fiecare localitate**.

## 6. Ce înseamnă valorile lipsă?

`NaN` înseamnă că lipsește o valoare.

```python
df.isna().sum()
```

`isna()` marchează valorile lipsă cu `True`, iar `sum()` le numără pe fiecare coloană.

Poți completa lipsurile cu o mediană:

```python
t = df.copy()
t['Sal'] = t['Sal'].fillna(t['Sal'].median())
```

`copy()` creează o copie, ca să păstrezi `df` original. `fillna(...)` înlocuiește valorile lipsă cu valoarea din paranteze.

## 7. Ce face `groupby`?

`groupby` împarte tabelul în grupuri după o coloană. Apoi poți calcula câte ceva pentru fiecare grup:

```python
df.groupby('Regiune')['Sal'].mean()
```

Se citește astfel: „grupează după regiune, ia salariile din fiecare grup și calculează media”.

### Diferența importantă: `agg` și `transform`

```python
df.groupby('Regiune')['Sal'].mean()
```

Dă **o medie pentru fiecare regiune**.

```python
media_regiune = df.groupby('Regiune')['Sal'].transform('mean')
```

Dă **o valoare pentru fiecare rând**: media regiunii este repetată pentru fiecare județ sau țară din acea regiune.

Pe scurt: folosește `agg` pentru un **rezumat pe grup** și `transform` când vrei să pui rezultatul **înapoi lângă fiecare rând** — de exemplu, la imputarea valorilor lipsă pe regiune.

## 8. Coloane noi, NumPy și unirea tabelelor

Poți calcula o coloană din altele:

```python
df['PIB_per_salariat'] = df['PIB'] / df['SalariatiC']
```

`np.where` alege între două rezultate în funcție de o condiție:

```python
import numpy as np

df['SporPozitiv'] = np.where(df['RS'] > 0, 'Da', 'Nu')
```

În seminarul despre localități, `merge` unește tabelele folosind o cheie comună. `Siruta` identifică localitatea:

```python
loc = industria.merge(
    populatie[['Siruta', 'Judet', 'Populatie']],
    on='Siruta',
    how='left'
)
```

`how='left'` păstrează toate rândurile din tabelul din stânga (`industria`) și adaugă informațiile potrivite din `populatie`.

## 9. Cum alegi metoda la test?

- „Calculează totalul pe localitate” → `sum(axis=1)`.
- „Calculează media pe regiune” → `groupby(...).agg(...)`.
- „Atașează media regiunii fiecărui rând” → `groupby(...).transform(...)`.
- „Găsește numele activității cu valoarea cea mai mare” → `idxmax()`.
- „Păstrează primele cinci valori” → `nlargest(5, ...)`.
- „Unește date despre localități” → `merge(..., on='Siruta')`.
- „Salvează rezultatul” → `rezultat.to_csv('fisier.csv', index=False)`.

După fiecare pas, verifică rezultatul cu `head()`, `shape` sau `isna().sum()`. Acestea te ajută să observi dacă ai selectat rândurile potrivite, dacă s-au pierdut date sau dacă au rămas valori lipsă.
