# Zadanie 3. Kopie recenzji treningowych

Plik do otwarcia: `zad3.py`. Wynik: [results/zad3.txt](results/zad3.txt).

HerBERT tylko zamienia tekst na liczby: pierwszy token ostatniej warstwy,
tak jak na wykładzie. GOOD albo BAD wybiera regresja logistyczna.
Każda procedura robi kilka różnych kopii tej samej recenzji, więc losowanie
jest w środku. W kodzie jest od razu K, które wygrało na walidacji.
Porównanie K jest w wyniku, nie w pętli.

Baza bez kopii: 63/80 = 0,7875.

## a) Literówki, `mechanical`

W około co dwudziestej literze albo znika ogonek, albo zmienia się wielkość.
Długość zdania zostaje, etykieta też.

`Ładny hotel i miła obsługa.` → `Ładny hoTel i miła obsługa.`

K=2. Test 65/80 = 0,8125. Stąd jest punkt premii: kopia podniosła test.

## b) Dopisek Papugi, `generate_variants`

Zostawiamy oryginał i dopisujemy krótki ciąg. Z przodu jest „Pozytywna
recenzja” albo „Negatywna recenzja”, zgodnie z etykietą. Jeśli dopisek
skleiłby się z ostatnim słowem, `separate_continuation` wstawia spację.

Z czterech dopisków `sentiment_order` zostawia dwa, przy których klasyfikator
nauczony na prawdziwych recenzjach jest pewniejszy właściwej etykiety.

`Bardzo dobry lekarz, delikatny, miły i kompetentny.`
→ ten sam tekst i dopisek `Lekarz godny zaufania.`

Test 61/80 = 0,7625. Jest gorzej niż bez kopii. Procedura jest zrobiona,
premii stąd nie ma. Papuga nie musi pisać poprawnie.

## c) Jedno słowo na bliskie, `word2vec_variants`

W `word2vec_variants` po kolei:

1. Morfeusz podaje lemat i tag. Zostają rzeczowniki i przymiotniki
   z jedną interpretacją.
2. Word2Vec podaje sąsiadów. `compatible_tags` zostawia formę,
   która pokrywa tag oryginału.
3. Przeczenie i słowa typu „ładny” albo „dobry” odpadają,
   żeby ocena się nie odwróciła.
4. Losujemy jedną zamianę. Synonim z tej samej grupy Słowosieci
   jest trzy razy bardziej prawdopodobny.

`Butelkę mamy 3 miesiące i nic się ze smoczkiem nie stało.`
→ `Filiżankę mamy 3 miesiące...`

Wielka litera zostaje, bo słowo stało na początku zdania. Biernik też.

Przy progu 0,80 i K=1 dało się ruszyć 59 z 240 recenzji. Reszty nie
wymyślamy. Test zostaje 63/80, czyli tyle co baza.

Do puli z tego zadania wchodzi najwyżej 6 punktów. Części są za 2, 3 i 3,
a punkt premii jest z literówek.
