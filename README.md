# Data Quality and Visualization Studio

Aplikacja desktopowa (Python + Tkinter), która prowadzi użytkownika od wczytania CSV przez profil i czyszczenie danych aż do wykresów i eksportu wyników.

## Cel

- wczytać CSV (przecinek / średnik),
- pokazać profil jakości danych,
- wykryć wartości poza zakresem i outliery (IQR) bez automatycznego usuwania,
- wyczyścić dane wybranymi operacjami z dziennikiem zmian,
- narysować histogram / scatter / box / bar / korelację,
- zapisać cleaned CSV, audit log oraz wykres (PNG).

## Wymagania

- Python 3.10+
- zależności z `requirements.txt`

## Instalacja

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Uruchomienie

```bash
python app.py
```

Testy:

```bash
pytest
```

## Struktura projektu

| Plik / folder | Rola |
|---|---|
| `session.py` | wczytywanie, profil, reguły, czyszczenie, zapis |
| `plots.py` | budowa wykresów (`Figure`, `make_plot`) |
| `app.py` | główne okno GUI |
| `cleaning_panel.py` | panel czyszczenia |
| `profile_panel.py` | profil w Treeview |
| `plot_panel.py` | wykres w osobnym oknie + zapis PNG |
| `gui_helpers.py` | wspólne helpery GUI |
| `data/` | małe pliki testowe CSV |
| `tests/` | testy automatyczne pytest |

## Funkcje

### Wczytywanie
- dialog wyboru pliku,
- `sep=None` (przecinek lub średnik),
- błąd odczytu nie zamyka aplikacji.

### Profil
- liczba wierszy/kolumn, typy, braki, %, duplikaty, unikalność,
- statystyki opisowe dla kolumn liczbowych (Treeview).

### Reguły jakości
- **Find out of range** / **Find IQR outliers** — tylko podgląd,
- **Remove…** — zmiana danych po decyzji użytkownika.

### Czyszczenie
- usuwanie pełnych duplikatów,
- usuwanie wierszy z brakami albo imputacja (mediana / moda),
- reset do danych surowych,
- audit log z liczbą zmian.

### Wykresy
- histogram, scatter, box, bar, correlation,
- walidacja typów kolumn,
- osobne Column 1 / Column 2 dla scatter i bar,
- osadzenie w GUI (`FigureCanvasTkAgg`),
- wykres otwiera się w osobnym oknie (bez rozciągania głównego GUI),
- zapis PNG.

## Dane testowe

W `data/` m.in.:
- `01_comma.csv`, `02_semicolon.csv`
- `03_missing.csv`, `04_duplicates.csv`
- `05_out_of_range.csv`, `06_outliers.csv`
- `07_constant_and_text.csv`, `08_bad_row.csv`
- `12_mixed.csv`, `13_varied_big.csv`

Oczekiwane liczby: `data/SPRAWDZENIE.md`.

## Testy — wyniki

Pełny opis: [`TESTS.md`](TESTS.md). Surowy log: `pytest -v > test_results.txt` (plik wynikowy jest w `.gitignore`).

```text
pytest 9.2.0
collected 52 items
52 passed, 1 warning in ~3.1s
```

| Moduł | Plik | Wynik |
|---|---|---|
| Load CSV | `tests/test_load_csv.py` | 8 passed |
| Profile | `tests/test_profile.py` | 6 passed |
| Quality rules | `tests/test_quality_rules.py` | 6 passed |
| Cleaning | `tests/test_cleaning.py` | 8 passed |
| Export / round-trip | `tests/test_export.py` | 4 passed |
| Plots | `tests/test_plots.py` | 15 passed |
| Helpers | `tests/test_helpers.py` | 5 passed |
| **Razem** | | **52 passed** |

Warning: `boxplot(vert=True)` PendingDeprecationWarning (Matplotlib) — nie wpływa na wynik.

### Ręczne testy GUI (do odhaczenia przy oddaniu)

- [ ] Open `01_comma.csv` i `02_semicolon.csv` — poprawna liczba kolumn
- [ ] Open `08_bad_row.csv` / pusty plik — messagebox, okno żyje
- [ ] Find out of range na `05_out_of_range.csv` — pokazuje 2 wiersze wieku, bez zmiany tabeli
- [ ] Show plot (osobne okno) + Save PNG — plik się otwiera
- [ ] Save cleaned CSV — ponowne wczytanie działa

## Znane ograniczenia

- kodowanie Windows-1250: bez wyboru encoding może się nie wczytać (funkcja zwraca `None` zamiast crasha),
- imputacja braków: mediana dla liczb, moda dla tekstu (jedna strategia),
- korelacja mierzy związek liniowy, nie przyczynowość.

## Źródła

- [pandas.read_csv](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html)
- [Pandas User Guide](https://pandas.pydata.org/docs/user_guide/index.html)
- [Matplotlib Embed in Tk](https://matplotlib.org/stable/gallery/user_interfaces/embedding_in_tk_sgskip.html)
- [Seaborn tutorial](https://seaborn.pydata.org/tutorial.html)
- [pytest](https://docs.pytest.org/)

## AI / narzędzia

Przy nauce i strukturze projektu korzystano z asystenta AI (Cursor). Logika została sprawdzona testami i ręcznym uruchomieniem GUI; kod należy rozumieć przed obroną.

## Autor

Student — Programowanie V, Projekt II: Studio jakości i wizualizacji danych.
