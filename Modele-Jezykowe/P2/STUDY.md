# Notatki

Ocena tekstu to suma log-prawdopodobieństw tokenów. Większa wartość oznacza
większe prawdopodobieństwo. Logity na pozycji t przewidują token t+1.

1. **Porównanie liczb.** Po kilku przykładach „Większa z a i b to …” model
   wybiera jedną z dwóch liczb. Szansa to 1/2. Dodawanie dwóch cyfr, z wyborem
   sumy spośród 11 liczb, zostaje blisko losowania. Jaś i Małgosia dostają
   ten sam szablon.
2. **Trie.** Dopuszcza tylko tokeny prowadzące do słowa ze słownika.
   EOS kończy słowo. Z kilku losowań bierzemy najczęstsze słowo.
3. **Definicje.** BM25 szuka hasła o podobnej definicji. Do słów dokładamy
   cztery pierwsze litery, żeby złapać wspólny rdzeń. Losowania modelu na
   krótkiej liście zapisujemy obok; kolejność odpowiedzi bierze ze słownika.
4. **Beam search.** Zostawia osiem najlepszych prefiksów; zachłanny wybór
   zostawia jeden. Kolejność wariantów nie jest wskazówką. W przykładzie z PDF
   nie ma rodzaju, więc «uwielbiał» jest trochę prawdopodobniejsze niż
   «uwielbiała».
5. **Aliteracja.** Słownik na wybraną literę. Osobno top-k i top-p. Nie
   powtarzamy słowa ani rdzenia słowa dopisanego w tej generacji. Ocena:
   średnia log-p + 0,25 × minimum − kara za spadki powyżej 3 natów.
   Słownik nie gwarantuje pełnej gramatyki.
