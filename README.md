# FuzzyLab — Analog Fuzzification Simulator

Aplicație demonstrativă pentru disciplina **Circuite electronice pentru implementarea sistemelor inteligente**  
Tema: *Implementarea analogică a funcțiilor de apartenență pentru un regulator fuzzy, utilizând amplificatoare operaționale*.  
Ana-Maria Băiașu · Școala Doctorală SD-ETTI · 2027

## Publicare în Streamlit Community Cloud

1. Extrage conținutul arhivei. Creează un repository GitHub (de exemplu `FuzzyLab`).
2. Încarcă fișierele și directoarele extrase direct la rădăcina repository-ului (inclusiv `assets/`, `.streamlit/`, `app.py`, `fuzzy_model.py` și `requirements.txt`).
3. Intră la https://share.streamlit.io/ și conectează contul GitHub.
4. Selectează **Create app**, apoi opțiunea de deploy dintr-un repository existent.
5. Repository: `utilizator/FuzzyLab`; Branch: `main` (sau branch-ul utilizat); Main file path: `app.py`.
6. În **Advanced settings** selectează Python 3.12. Nu sunt necesare secrete.
7. Alege URL-ul disponibil și selectează **Deploy**.

Atenție: un repository public include și numele autoarei din aplicație. Alege vizibilitatea conform preferințelor tale. Configurația acestei arhive păstrează tema vizuală și nu impune o adresă de server locală.

## 1. Pornire locală

Ai nevoie de Python 3.12 (recomandat), de un browser și de o conexiune la internet doar pentru instalarea bibliotecilor. După instalare, simularea rulează local; datele nu sunt trimise de aplicație unui serviciu extern.

1. Dezarhivează proiectul.
2. Deschide folderul **FuzzyLab** în Visual Studio Code sau într-un terminal.
3. Verifică dacă ai Python: `python3 --version` pe macOS/Linux ori `py --version` pe Windows.
4. Rulează comenzile corespunzătoare sistemului tău.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Utilizarea directă a executabilului din mediul virtual permite evitarea schimbării politicii PowerShell pentru activarea mediului.

Browserul va afișa aplicația. Dacă nu se deschide automat, accesează adresa afișată în terminal, de regulă **http://localhost:8501**. Oprește serverul cu Ctrl+C. Dacă portul este deja ocupat, folosește `--server.port 8502`.

## 2. Scenariu de prezentare pentru evaluare

### Simulare interactivă

- Selectează regimul **Nominal**.
- Alege x = 0 V: MIC = 1, MEDIU = 0, MARE = 0.
- Alege x = 0,5 V: MIC = MEDIU = 0,5, MARE = 0; curenții sunt 50, 50, 0 µA.
- Alege x = 1 V: numai MEDIU are gradul unitar.
- Alege x = 1,5 V: MEDIU = MARE = 0,5.
- Verifică suma tensiunilor (1 V) și a curenților (100 µA), inclusiv pentru x = 1,25 V.
- Selectează **Cu abateri**. De exemplu, aplică o abatere de referință de +2 mV. Observă diferențele față de liniile nominale punctate, abaterile sumei și eroarea maximă de pe domeniu.
- Descarcă tabelul celor nouă puncte, cu pasul impus de 0,25 V, sau baleiajul complet de 2.001 puncte.

### Arhitectură și model

Explică cele două rampe limitate comune și cele trei etaje de ieșire; arată schema de principiu a amplificatorului diferențial. Distinge între un amplificator operațional în reacție negativă și un comparator. Aplicația nu implementează motorul de inferență sau defuzzificarea.

### Analiza toleranțelor

Pornește experimentul cu parametrii de referință (1.000 realizări, seed 42, câștig ±0,2%, offset ±1 mV, referință ±1 mV și rezistențe ±0,1%). Cele trei distribuții descriu maximele absolute pe întregul baleiaj, pentru fiecare realizare. Valorile reproduc tabelul 3.1 din referat (rotunjite la 3 zecimale):

| Indicator | Mediană | Percentila 95 | Maxim observat |
|---|---:|---:|---:|
| Eroare maximă canal [mV] | 2,695 | 4,264 | 5,564 |
| Abatere maximă ΣV [mV] | 2,021 | 3,497 | 4,812 |
| Abatere maximă ΣI [µA] | 0,213 | 0,382 | 0,555 |

Pentru un experiment de control, setează toate toleranțele la zero. Rezultatele trebuie să fie zero la precizia de afișare. Exportă realizările și rezumatul în CSV.

### Validare

Pagina verifică automat cele opt criterii grupate: domeniul gradelor, maximele, două intersecții, lățimea tranziției, normalizarea, tensiunile nominale și curentul total. Sunt incluse demonstrația algebrică și tabelul de referință.

## 3. Modelul matematic și convențiile

Pentru x exprimat numeric în volți, C(z)=min(1,max(0,z)), u=C(x), v=C(x−1).
Gradele nominale sunt (1−u, u−v, v). Semnalele de ieșire au scala de 1 V; curenții nominali sunt obținuți pentru R=10 kΩ și un receptor la masă virtuală.

Modelul perturbat urmează expresiile și ordinea eșantionării din anexa A.1: două câștiguri și două offseturi ale rampelor, trei câștiguri și trei offseturi de ieșire, trei erori relative ale rezistențelor și abaterea referinței; ieșirile au limitare ideală între 0 și 1 V. Rezultatele includ efectele acestor ipoteze ilustrative, nu efectele detaliate ale AO, zgomotului sau temperaturii. Nu sunt rezultate LTspice sau măsurători hardware.

## 4. Structura proiectului

- `app.py` — interfață, grafice interactive, tabele, exporturi.
- `fuzzy_model.py` — model ideal și perturbat, Monte Carlo, validare.
- `test_model.py` — teste numerice și de reproducibilitate.
- `test_ui.py` — teste de interfață cu Streamlit AppTest.
- `assets/` — figurile originale utilizate în referat.
- `examples/` — date CSV de referință generate din model.
- `requirements.txt` — bibliotecile necesare.
- `.streamlit/config.toml` — temă grafică și configurare locală.

## 5. Rularea testelor

După instalarea bibliotecilor, în folderul proiectului:

```bash
python -m unittest -v test_model test_ui
```

Pe Windows poți înlocui `python` cu `.\.venv\Scripts\python.exe`. Testele verifică inclusiv reproducerea numerică a tabelului 3.1 și navigarea/controalele principale ale aplicației.

## 6. Referințe tehnice

- L. A. Zadeh, „Fuzzy sets”, 1965. DOI: 10.1016/S0019-9958(65)90241-X.
- E. H. Mamdani și S. Assilian, „An experiment in linguistic synthesis with a fuzzy logic controller”, 1975. DOI: 10.1016/S0020-7373(75)80002-2.
- Texas Instruments, *Handbook of Operational Amplifier Applications*, https://www.ti.com/lit/an/sboa092b/sboa092b.pdf
- Texas Instruments, OPAx197 datasheet, https://www.ti.com/lit/ds/symlink/opa197.pdf
- Boussetta et al., „Current-Mode CMOS Fuzzy Membership Function Generator with Multi-Shape and Overlapping Capabilities”, 2026. DOI: 10.48084/etasr.20671.
- Referatul disciplinei, capitolele 2–3 și anexa A.1.
