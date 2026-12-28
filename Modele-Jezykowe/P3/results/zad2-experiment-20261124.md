# P3.2 — eksperyment 24.11.2026

Podział 240/80/80 zachowano. Selekcja użyła wyłącznie 320 przykładów train+validation: 5-krotna stratyfikowana walidacja krzyżowa, shuffle, seed 42. Standaryzacja jest dopasowywana osobno w każdym foldzie. Wybór reprezentacji i parametrów na tym samym CV daje optymistyczne oszacowanie. Test był oglądany przed eksperymentem, więc nie jest w pełni niezależny.

Średnia accuracy CV: CLS 78,75%, średnia ostatniej warstwy 82,19%, maksimum 75,63%, średnia hidden_states[-4] 87,81%, średnia czterech ostatnich 86,25%. Obecny baseline to CLS. Wszystkie średnie i maksimum uwzględniają tokeny specjalne i maskują padding. LM: oryginalne prompty 66,56%, alternatywne 70,31%, cechy względem neutralnego kontekstu wraz z neutralną 72,81%, wszystkie 74,38%. Różnica dwóch pierwotnych log-p nie niesie nowej informacji: jest ich liniową kombinacją. Odejmowanie neutralnego wyniku samo w sobie jest transformacją liniową; nową informację wnosi sam wynik neutralny lub inne prompty.

Połączone cechy warstwy -4 oraz oryginalne dwa wyniki LM: najlepsze CV 89,375% dla C=0,01 i wagi LM 2 po standaryzacji; bogatszy zestaw LM uzyskał taki sam wynik, wybrano prostszy. Wagi 0,5 i 1 uzyskały 89,0625% dla tego C. Pełne wyniki foldów i siatki w zad2-dev-cv-20261124.json. Wybór jest eksploracyjny i może być zawyżony przez porównanie wielu konfiguracji.

Zamrożony model, uczony na train+validation: test 67/80 = 83,75%, F1 klasy pozytywnej 0,8312, macierz [[35, 5], [8, 32]] (wiersze prawda BAD/GOOD, kolumny predykcja BAD/GOOD). Oryginalny wynik łączony i HerBERT wynosiły 78,75%, LM 67,50%; wcześniejsza walidacja łączona 82,50% dotyczy innej procedury niż obecne CV. Wzór 20*(0,8375-0,85) daje -0,25 pkt; próg dodatniej premii nie został osiągnięty. PDF nie określa obcięcia wartości ujemnej.

PapuGaPT2 ma 124 439 808 parametrów. Oba modele pracują w trybie eval bez treningu. Ręcznie sprawdzono offsety dla „Bardzo dobry film.” i „Nie polecam.”: tokeny promptu są wykluczone, tokeny recenzji uwzględnione; logits[:, :-1] odpowiadają input_ids[:, 1:]. Oryginalne dwie cechy są średnimi log-p tokenów recenzji po dwóch promptach.

Uruchomienie z P3 (wymaga lokalnych modeli i zależności):

```sh
HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=4 ../.venv/bin/python zad2_experiment.py
HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=4 ../.venv/bin/python zad2_final_experiment.py
```

Pierwszy skrypt tworzy cache cech rozwojowych i zapisuje dev-results.json, drugi ocenia zamrożony model i zapisuje final-result.json. Oba uruchomienia mogą nadpisać te dwa pliki robocze; zapisane wyniki powyżej pozostają osobno. Pierwotny zad2.py i common.py pozostawiono bez zmian.
