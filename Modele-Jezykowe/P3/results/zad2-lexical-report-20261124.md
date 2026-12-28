# P3.2 — dodatkowe cechy leksykalne

Wcześniejszy wynik testowy 83,75% był znany przed tym eksperymentem, podobnie jak jeszcze wcześniejsze wyniki testowe. Zbiór testowy nie jest niezależnym potwierdzeniem uogólnienia. Konfiguracje wybierano wyłącznie na 320 przykładach train+validation w pięciu stratyfikowanych foldach (seed 42). To samo CV służyło do selekcji, zatem wynik jest optymistyczny.

Do średniej maskowanej hidden_states[-4] HerBERT i dwóch pierwotnych prawdopodobieństw PapuGi dodano TF-IDF słów lub znaków. Słownik, IDF i standaryzację dopasowywano tylko na części treningowej każdego foldu. Modele językowe pozostawały zamrożone; klasyfikatorem była regresja logistyczna. Sprawdzono TF-IDF słów, znaków oraz obu grup (wagi 2, 5, 10; C 0,001, 0,01, 0,1). Wszystkie wyniki są w [wynikach CV](zad2-lexical-dev-20261124.json).

Wybór CV: słowa (unigramy i bigramy, min_df=2), waga 10, C=0,01. Accuracy 90,00% (288/320) wobec 89,375% (286/320) poprzedniego modelu. Jest to niewielka różnica po wyborze z wielu wariantów. Najlepsze znaki dały 89,6875%, a najlepsze połączenie słów i znaków 89,6875%.

Po zamrożeniu konfiguracji jednorazowa ocena w tej rundzie dała 67/80 = 83,75%, F1 GOOD 0,8267 i macierz [[36, 4], [9, 31]] (wiersze prawda BAD/GOOD, kolumny predykcja). Poprzednia konfiguracja osiągnęła także 67/80, z F1 0,8312. Nie ma poprawy test accuracy. Wzór premii daje -0,25; PDF nie podaje reguły obcięcia wartości ujemnej. Nie wybierano dalszych konfiguracji po tej ocenie.

Z katalogu P3, przy lokalnych modelach i zależnościach:

```sh
HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=4 ../.venv/bin/python zad2_experiment.py
HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=4 ../.venv/bin/python zad2_lexical_experiment.py select
HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=4 ../.venv/bin/python zad2_lexical_experiment.py test
../.venv/bin/python -m unittest test_zad2_lexical_focused -v
```

Pierwsze polecenie odtwarza cache rozwojowy (i wyniki poprzedniego eksperymentu); jeśli cache już istnieje, korzysta z niego. Polecenia select i test odmawiają nadpisania istniejących wyników: do ponownego uruchomienia należy zachować je pod innymi nazwami. Reprodukcja `test` ponownie ocenia ten sam zbiór; nie tworzy nowej niezależnej próby.
