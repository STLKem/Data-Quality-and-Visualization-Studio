# Pliki do wczytania

To są „brudne” pliki CSV. Nie poprawiaj ich w edytorze. Program wczytuje plik, pracuje na kopii i zapisuje wynik do innego pliku, np. `cleaned.csv`.

Duży zbiór California Housing udostępni prowadząca. Te pliki pokrywają macierz testów z instrukcji: separator, braki, duplikaty, zakres, outliery, tekst i stała, wadliwy wiersz, kodowanie, pusty plik.

Kolumny jak w zbiorze mieszkaniowym: `ocean_proximity`, `housing_median_age`, `total_rooms`, czasem `total_bedrooms`, `median_income`, `median_house_value`. Reguła zakresu przyjęta tutaj: wiek domu od 1 do 52 włącznie, liczba pokoi ściśle większa od 0. Outliery liczone metodą IQR ze współczynnikiem 1.5, kwantyle jak w pandas (`interpolation="linear"`).

Najpierw policz profil samodzielnie. Liczby poniżej służą do sprawdzenia.

## 01_comma.csv

4 wiersze, 5 kolumn, przecinek, bez braków i duplikatów. Można zbudować wszystkie cztery wykresy: wiek, pokoje, dochód i cena to liczby, `ocean_proximity` to kategorie.

## 02_semicolon.csv

Te same 4 wiersze i te same wartości, separator średnik. Po poprawnym wczytaniu shape `(4, 5)`. Jeśli otworzysz jak przecinek, dostaniesz jedną kolumnę.

## 03_missing.csv

5 wierszy, 5 kolumn. Puste komórki: 4. Wiersze z co najmniej jedną pustą komórką: 3.

| Kolumna | Braki |
|---|---|
| ocean_proximity | 1 |
| housing_median_age | 1 |
| total_rooms | 0 |
| median_income | 1 |
| median_house_value | 1 |

Uzupełnianie na podstawie istniejących wartości:

| Kolumna | Mediana | Średnia |
|---|---|---|
| housing_median_age | 27.5 | 27.5 |
| median_income | 3.85 | 3.8 |
| median_house_value | 230000 | 232500 |

Najczęstsza wartość `ocean_proximity` to `INLAND`. Usunięcie wierszy z brakami zostawia 2 wiersze. W raporcie powinna być wybrana strategia i liczba zmienionych komórek lub wierszy.

## 04_duplicates.csv

5 wierszy. Pełny duplikat: jeden (drugi i czwarty wiersz są identyczne). Po usunięciu pełnych duplikatów zostają 4 wiersze.

Ostatni wiersz wygląda podobnie, ale `median_income` ma 5.1, a nie 5.0. Nie wolno go usuwać jako pełnego duplikatu.

## 05_out_of_range.csv

5 wierszy, bez braków. Plik tylko pokazuje naruszenia. Dopóki użytkownik nie wybierze akcji, tabela się nie zmienia.

| Reguła | Ile wierszy | Jakie wartości |
|---|---|---|
| wiek od 1 do 52 | 2 | 0 i 99 |
| pokoje > 0 | 1 | −10 |

Wiek 52 jest na granicy — to wartość dopuszczalna.

## 06_outliers.csv

9 wierszy. Dla `median_income`: Q1 = 3, Q3 = 5, IQR = 2, granice 0 i 8. Poza granicą jedna wartość: 100.

Dla `median_house_value` też jest outlier: 900000. Pozostałe kolumny przy IQR są czyste. Warto uruchomić metodę dla jednej wybranej kolumny i zapisać w raporcie, którą kolumnę sprawdzano.

## 07_constant_and_text.csv

3 wiersze, 3 kolumny.

| Kolumna | Unikalne | Typ pod wykres |
|---|---|---|
| ocean_proximity | 1 | tekst, histogram zabroniony |
| notes | 3 | tekst, histogram zabroniony |
| median_income | 1 | liczba, histogram dozwolony |

Jest tylko jedna kolumna liczbowa, więc scatter nie ma sensu: program powinien odmówić komunikatem, a nie rysować pustej figury. IQR dla `median_income` wynosi 0, outlierów brak.

## 08_bad_row.csv

W drugim wierszu danych są cztery pola przy trzech kolumnach w nagłówku (`EXTRA`). Odczyt z odmową na złym wierszu daje błąd parsowania. Okno ma zostać otwarte, a komunikat ma wskazywać problem z wierszem.

## 09_windows1250.csv

Kodowanie Windows-1250, nie UTF-8. W UTF-8 odczyt się wywala. W Windows-1250 wychodzą 3 wiersze, dzielnice: Gdańsk, Łódź, Poznań.

## 10_empty.csv

Plik zerowej długości. Odczyt ma zgłosić brak danych i nie zamykać programu.

## 11_header_only.csv

Tylko nagłówek: 0 wierszy i 5 kolumn. To też pusty zbiór — nie profilować jak zwykłą tabelę i nie rysować wykresów.

## 12_mixed.csv

Pełny przebieg: 12 wierszy i 6 kolumn. Problemy są rozłożone po różnych wierszach.

- Puste komórki: 4, w czterech różnych wierszach (dzielnica, sypialnie, dochód, cena).
- Pełnych duplikatów: 1 (pierwszy i piąty wiersz). Po usunięciu zostaje 11 wierszy.
- Unikalnych dzielnic bez pustej wartości: 4 (`INLAND`, `NEAR BAY`, `NEAR OCEAN`, `<1H OCEAN`).
- Wiek 120 poza zakresem 1–52. Ta sama wartość to jedyny outlier IQR dla wieku: Q1 = 20, Q3 = 36.25, górna granica 60.625.
- Dochód 80 — jedyny outlier IQR dla dochodu: Q1 = 3.35, Q3 = 4.35, górna granica 5.85.

Jeśli usuniesz wiersze z brakami i pełne duplikaty w dowolnej kolejności, zostanie 7 wierszy. Liczby w dzienniku będą inne: „najpierw duplikaty” zdejmuje 1 wiersz z 12, „najpierw braki” zdejmuje 4 wiersze z 12. W raporcie wpisz faktyczną kolejność.

Outlier i wyjście poza zakres nie wchodzą w ten automatyczny rachunek. Ich los wybierasz osobno i jednym zdaniem uzasadniasz, dlaczego wartość usunięto, obcięto, oznaczono albo zostawiono.

## 13_varied_big.csv

Większy plik (~400 wierszy) z małymi i ogromnymi wartościami, brakami i duplikatami — do ręcznego porównania wykresów „przed / po” czyszczeniu.
