# Raport testów

**Data uruchomienia:** 8 grudnia 2026  
**Środowisko:** Windows, Python 3.13.12, pytest 9.2.0  
**Komenda:** `pytest` (konfiguracja w `pytest.ini`, `pythonpath = .`)  
**Surowy log:** `test_results.txt`

## Podsumowanie

| Metryka | Wartość |
|---|---|
| Zebrane testy | 52 |
| Passed | **52** |
| Failed | 0 |
| Errors | 0 |
| Warnings | 1 (Matplotlib `boxplot(vert=True)` deprecation) |
| Czas | ~3.08 s |

```text
======================== 52 passed, 1 warning in 3.08s ========================
```

## Co jest testowane

### 1. Wczytywanie — `tests/test_load_csv.py` (8)

| Test | Oczekiwanie | Wynik |
|---|---|---|
| `test_load_comma_csv` | `01_comma.csv` → shape (4, 5) | PASSED |
| `test_load_semicolon_csv` | `02_semicolon.csv` → shape (4, 5) | PASSED |
| `test_comma_and_semicolon_same_values` | te same wartości po wczytaniu | PASSED |
| `test_load_keeps_raw_and_working_copies_separate` | zmiana `current` nie psuje `original` | PASSED |
| `test_bad_row_returns_none` | `08_bad_row.csv` → `(None, None)` | PASSED |
| `test_empty_file_returns_none` | `10_empty.csv` → `(None, None)` | PASSED |
| `test_header_only_returns_none` | `11_header_only.csv` → `(None, None)` | PASSED |
| `test_windows1250_without_utf8_handling` | brak crasha (None albo poprawny load) | PASSED |

### 2. Profil — `tests/test_profile.py` (6)

| Test | Oczekiwanie | Wynik |
|---|---|---|
| `test_get_columns_types_pairs` | lista `[nazwa, typ]` | PASSED |
| `test_missing_profile_counts` | 4 braki na `03_missing.csv` | PASSED |
| `test_missing_percent` | 20% dla `median_income` | PASSED |
| `test_duplicate_count` | 1 pełny duplikat na `04` | PASSED |
| `test_nunique_on_constant_file` | unique 1 / 1 / 3 na `07` | PASSED |
| `test_describe_has_expected_stats` | count, mean, std, min, kwartyle, max | PASSED |

### 3. Reguły jakości — `tests/test_quality_rules.py` (6)

| Test | Oczekiwanie | Wynik |
|---|---|---|
| `test_find_out_of_range_age` | 2 wiersze (0 i 99), tabela bez zmian | PASSED |
| `test_find_out_of_range_rooms` | 1 wiersz (−10) | PASSED |
| `test_find_out_of_range_keeps_boundary` | wiek 52 nie jest „zły” | PASSED |
| `test_find_outliers_income` | outlier 100 na `06`, bez zmiany df | PASSED |
| `test_find_outliers_iqr_zero_returns_empty` | IQR=0 → 0 outlierów | PASSED |
| `test_mixed_file_age_and_income_outliers` | wiek 120 poza zakresem, income 80 IQR | PASSED |

### 4. Czyszczenie — `tests/test_cleaning.py` (8)

| Test | Oczekiwanie | Wynik |
|---|---|---|
| `test_drop_exact_duplicates_only_full_copies` | 5→4, wiersz 5.1 zostaje | PASSED |
| `test_drop_missing_rows` | 5→2, zero braków | PASSED |
| `test_fill_missing_median_and_mode` | 5 wierszy, 0 braków, moda INLAND | PASSED |
| `test_remove_out_of_range` | 5→3 dla wieku 1–52 | PASSED |
| `test_remove_outliers_iqr` | 9→8, bez 100 | PASSED |
| `test_reset_to_original` | po czyszczeniu powrót do 5 wierszy | PASSED |
| `test_fill_does_not_change_unrelated_when_no_missing` | czysty plik bez zmian | PASSED |
| `test_cleaning_pipeline_on_mixed` | `12_mixed` → 5 wierszy, 4 wpisy logu | PASSED |

### 5. Eksport — `tests/test_export.py` (4)

| Test | Oczekiwanie | Wynik |
|---|---|---|
| `test_save_cleaned_can_be_reloaded` | CSV zapisany i ponownie wczytany | PASSED |
| `test_save_audit_log_writes_lines` | plik txt z numerowaną linią | PASSED |
| `test_save_empty_audit_log` | `(empty)` | PASSED |
| `test_roundtrip_mixed_clean` | pipeline + reload, 5 wierszy | PASSED |

### 6. Wykresy — `tests/test_plots.py` (15)

| Test | Oczekiwanie | Wynik |
|---|---|---|
| `test_histogram_returns_figure` | `Figure` | PASSED |
| `test_scatter_returns_figure` | `Figure` | PASSED |
| `test_boxplot_returns_figure` | `Figure` | PASSED |
| `test_bar_returns_figure` | `Figure` | PASSED |
| `test_correlation_returns_figure` | `Figure` | PASSED |
| `test_histogram_rejects_text_column` | ValueError | PASSED |
| `test_scatter_rejects_missing_second_numeric` | ValueError | PASSED |
| `test_bar_rejects_numeric_as_category` | ValueError | PASSED |
| `test_make_plot_dispatcher_*` | histogram / scatter / bar | PASSED |
| `test_make_plot_unknown_kind` | ValueError | PASSED |
| `test_make_plot_histogram_needs_column` | ValueError | PASSED |
| `test_correlation_needs_two_numeric_columns` | ValueError | PASSED |
| `test_save_figure_writes_png` | plik PNG > 0 bajtów | PASSED |

### 7. Helpery GUI — `tests/test_helpers.py` (5)

| Test | Oczekiwanie | Wynik |
|---|---|---|
| `test_force_suffix_adds_csv` | dopina `.csv` | PASSED |
| `test_force_suffix_replaces_wrong_extension` | `.txt` → `.csv` | PASSED |
| `test_force_suffix_keeps_correct_extension` | zostawia poprawne `.csv` | PASSED |
| `test_fmt_number_float` | `3.14` | PASSED |
| `test_fmt_number_int_like_float` | `5.0` → `"5"` | PASSED |

## Macierz z instrukcji projektu

| Przypadek z PDF | Pokrycie testami | Wynik |
|---|---|---|
| CSV z przecinkiem i średnikiem | `test_load_comma_csv`, `test_load_semicolon_csv`, `test_comma_and_semicolon_same_values` | OK |
| Braki liczbowe i tekstowe | `test_drop_missing_rows`, `test_fill_missing_median_and_mode` | OK |
| Duplikaty | `test_drop_exact_duplicates_only_full_copies` | OK |
| Wartość poza zakresem | `test_find_out_of_range_*`, `test_remove_out_of_range` | OK |
| Stała / nienumeryczna kolumna vs wykres | `test_histogram_rejects_text_column`, `test_bar_rejects_numeric_as_category` | OK |
| Eksport CSV ponownie wczytywalny | `test_save_cleaned_can_be_reloaded`, `test_roundtrip_mixed_clean` | OK |
| PNG | `test_save_figure_writes_png` | OK |

## Testy GUI (ręczne)

Automatyczne testy nie klikają Tkinter. Do obrony / oddania:

1. Uruchom `python app.py`.
2. Wczytaj `data/12_mixed.csv` — preview i profil się wypełniają.
3. **Find out of range** (wiek 1–52) — okno z wierszami, liczba wierszy w tabeli bez zmian.
4. **Remove…** / drop duplicates / missing — audit log rośnie, profil się odświeża.
5. **Show plot** (histogram, scatter, bar) — wykres w oknie; zły typ kolumny → messagebox.
6. **Show plot** (osobne okno) + **Save PNG** oraz **Save cleaned CSV** — pliki otwierają się / wczytują ponownie.
7. Zły plik (`08_bad_row.csv`) — błąd, aplikacja nie pada.

## Jak powtórzyć

```bash
pip install -r requirements.txt
pytest
```

Pełny listing PASSED/FAILED: patrz `test_results.txt` albo ponownie `pytest -v`.
