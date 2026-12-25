# FuzzyLab — Analog Fuzzification Simulator

FuzzyLab este o aplicație interactivă de modelare, simulare și validare numerică a unui bloc de fuzzificare analogică, bazat pe amplificatoare operaționale. Aplicația evidențiază corespondența dintre funcțiile de apartenență fuzzy și reprezentarea lor prin tensiuni și curenți electrici, precum și influența toleranțelor componentelor asupra răspunsului modelului.

Proiectul a fost dezvoltat în cadrul disciplinei **Circuite electronice pentru implementarea sistemelor inteligente**, având ca temă implementarea analogică a funcțiilor de apartenență pentru un regulator fuzzy.

**Autoare:** Ana-Maria Băiașu · Școala Doctorală SD-ETTI · 2027

## Arhitectura funcțională

![Încadrarea blocului de fuzzificare în arhitectura regulatorului fuzzy](assets/regulator.png)

FuzzyLab modelează etapa de fuzzificare, în care o tensiune de intrare este asociată celor trei termeni lingvistici **MIC**, **MEDIU** și **MARE**. Soluția de principiu utilizează două rampe limitate și trei etaje de ieșire pentru generarea caracteristicilor de transfer.

| Parametru nominal | Valoare |
| --- | ---: |
| Domeniul tensiunii de intrare | 0–2 V |
| Domeniul tensiunilor de ieșire | 0–1 V |
| Referința de normalizare | 1 V |
| Curentul total de normalizare | 100 µA |
| Rezistența de conversie tensiune–curent | 10 kΩ |
| Alimentarea nominală propusă pentru amplificatoarele operaționale | ±5 V |

## Funcționalități

- **Simulare interactivă** — analiza gradelor de apartenență, a tensiunilor și a curenților de ieșire, în regim nominal și în prezența abaterilor parametrice.
- **Arhitectură și model** — prezentarea schemelor funcționale, a relațiilor matematice și a principiilor de realizare analogică a funcțiilor de apartenență.
- **Analiza toleranțelor** — evaluarea statistică prin metoda Monte Carlo a influenței variațiilor câștigului, tensiunii de offset, referinței și rezistențelor de conversie. Indicatorii analizați includ eroarea maximă de canal și abaterile maxime ale sumelor tensiunilor și curenților.
- **Validare numerică** — verificarea automată a celor opt criterii ale modelului nominal, completată de demonstrația algebrică a normalizării.
- **Export de date** — disponibilitatea rezultatelor numerice, a distribuțiilor statistice și a raportului de validare în format CSV, pentru analiză și reproducibilitate.

## Metodologie și rezultate

Modelul de fuzzificare utilizează funcții de apartenență liniare pe porțiuni, cu intersecții la 0,5 V și 1,5 V, corespunzătoare gradului de apartenență μ = 0,5. În regim nominal, suma gradelor de apartenență este unitară, suma tensiunilor de ieșire este 1 V, iar suma curenților de ieșire este 100 µA.

Validarea numerică se realizează pe 2.001 puncte ale domeniului de intrare, cu pasul de 1 mV. Modelul nominal îndeplinește toate cele opt criterii evaluate.

Experimentul Monte Carlo de referință utilizează 1.000 de simulări, distribuții uniforme independente și inițializarea reproductibilă a generatorului pseudoaleatoriu (seed = 42). Pentru toleranțe de câștig de ±0,2%, offset de ±1 mV, referință de ±1 mV și rezistențe de ±0,1%, modelul furnizează următoarele rezultate:

| Indicator | Mediană | P95 | Maxim observat |
| --- | ---: | ---: | ---: |
| Eroare maximă de canal [mV] | 2,695 | 4,264 | 5,564 |
| Abatere maximă ΣV [mV] | 2,021 | 3,497 | 4,812 |
| Abatere maximă ΣI [µA] | 0,213 | 0,382 | 0,555 |

P95 reprezintă, pentru fiecare indicator, valoarea care nu este depășită de aproximativ 95% dintre abaterile maxime simulate.

## Domeniul de aplicabilitate

FuzzyLab este un instrument de analiză matematică și simulare comportamentală a etapei de fuzzificare. Modelul nu implementează motorul de inferență, baza de reguli, defuzzificarea sau procesul controlat.

Rezultatele caracterizează modelul de toleranțe analizat și nu constituie limite garantate sau măsurători experimentale. Caracteristicile electrice reale ale componentelor semiconductoare, zgomotul electronic, răspunsul dinamic și influența temperaturii nu sunt incluse explicit în modelul de simulare. Validarea unui circuit fizic necesită simulare electronică la nivel de circuit și măsurători experimentale.

## Tehnologii

Python · Streamlit · NumPy · pandas · Plotly
