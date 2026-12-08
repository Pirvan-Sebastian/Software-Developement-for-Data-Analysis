# Test seminar - Varianta 3

## Date

In directorul `data_in` se afla urmatoarele fisiere:

- *IndustriaAlimentara.csv* - numarul de angajati din industria alimentara la nivel de localitate: *Siruta* (codul localitatii), *Localitate*, iar *Carne*, *Peste*, *LegumeFructe*, *Uleiuri*, *Lactate*, *Morarit*, *Panificatie* - numarul de angajati pe fiecare activitate;
- *PopulatieLocalitati.csv* - *Siruta*, *Localitate*, *Judet* (indicativul judetului) si *Populatie*;
- *Coduri_Judete.csv* - *IndicativJudet*, *NumeJudet*, *Regiune*;
- *Coduri_Regiuni.csv* - *Regiune*, *MacroRegiune*.

Rezultatele se salveaza in directorul `data_out`. Fisierele de iesire nu trebuie sa contina coloana de index generata automat de pandas.

**Timp de lucru:** 30 de minute. **Punctaj:** 1.5 + 1.5 + 2 + 2 + 2 puncte, 1 punct din oficiu.

## Cerinte

1. Sa se calculeze, pentru fiecare activitate din industria alimentara, numarul total de angajati la nivel national si numarul de localitati in care activitatea este prezenta (are cel putin un angajat). Rezultatul se salveaza in fisierul *Cerinta1.csv*, sortat descrescator dupa numarul total de angajati, cu coloanele: *Activitate*, *TotalAngajati*, *NrLocalitati*.

2. Sa se adauge o coloana noua *Total*, egala cu numarul total de angajati din industria alimentara al fiecarei localitati. Sa se salveze in fisierul *Cerinta2.csv* localitatile cu o populatie mai mare de 50000 de locuitori, sortate descrescator dupa populatie, cu coloanele: *Siruta*, *Localitate*, *Populatie*, *Total*.

3. Sa se scrie o functie proprie care primeste numarul de angajati pe activitati ai unui judet si intoarce ponderea activitatii *Panificatie* in totalul angajatilor judetului. Functia se aplica fiecarui judet, iar rezultatul se salveaza in fisierul *Cerinta3.csv*, sortat descrescator dupa pondere, cu coloanele: *Judet*, *Pondere*.

4. Sa se determine, pentru fiecare judet, localitatea cu cel mai mare numar total de angajati in industria alimentara. Rezultatul se salveaza in fisierul *Cerinta4.csv*, cu coloanele: *Judet*, *Localitate*, *Total*.

5. Sa se calculeze, pentru fiecare regiune, numarul de angajati la 1000 de locuitori pe fiecare activitate si sa se salveze rezultatul in fisierul *Cerinta5.csv*, cu coloanele: *Regiune*, *Carne*, *Peste*, *LegumeFructe*, *Uleiuri*, *Lactate*, *Morarit*, *Panificatie*.

   $$x_{r,j} = \frac{A_{r,j}}{P_r} \cdot 1000$$

   unde $A_{r,j}$ este numarul de angajati din activitatea $j$ in regiunea $r$, iar $P_r$ este populatia regiunii $r$.
