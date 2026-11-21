# Zadanie 4. Rozwiązywanie zagadek

## a. Generacja

Tak. Użyłbym **few-shot**, czyli kilku przykładów tego samego formatu:

```text
Opis: zwierzę, które miauczy
Hasło: kot

Opis: kobieta podróżująca samolotem, pociągiem lub statkiem
Hasło:
```

Dodatkowo generację ograniczam do znanego zbioru odpowiedzi. Buduję **trie tokenów**
dopuszczalnych słów i pozwalam modelowi wybierać tylko tokeny prowadzące
do któregoś hasła. Koniec odpowiedzi dopuszczam dopiero na końcu hasła.
Uwzględniam tokenizację ze spacją przed odpowiedzią. Kilka wygenerowanych
kandydatów można następnie porównać według prawdopodobieństwa.

Trie to drzewo wspólnych początków odpowiedzi. Dla słownika „kot”, „kotek”
nie pozwoli przejść w stronę „kosa”. Gałęzie odpowiadają tokenom modelu.

## b. Ocenianie prawdopodobieństwa

Dla każdego hasła `w` oceniam `log P(w + separator | prompt z zagadką)`.
Porównuję wynik całej odpowiedzi, także gdy ma kilka tokenów.

**Główny problem:** prawdopodobieństwo mierzy typowość tekstu, a nie zgodność
znaczenia. Częste i krótkie hasło może wygrać z poprawnym, lecz rzadkim.
Pomóc może kalibracja przez odjęcie `log P(w | neutralny prompt)`.
Sprawdzam wtedy, czy **zagadka zwiększyła szansę hasła**. Ocenę około
10 tysięcy kandydatów można przyspieszyć, współdzieląc obliczenia prefiksów.
