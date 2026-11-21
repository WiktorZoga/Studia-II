# Zadanie 5. Generacja dokładnie jednego wyrazu

**Token nie musi być całym słowem**, dlatego `max_new_tokens=1` nie wystarczy.
Spacje i interpunkcja wyznaczają granicę wyrazu; dopuszczam łącznik wewnętrzny.
Dla kontynuacji „ malinowe lody” zwracam „malinowe”, ale dopiero po wykryciu
jego końca. Sam fragment „malin” nie wystarczy.

1. Podaję prefiks bez końcowej spacji i zaczynam generację. Nowy wyraz musi
   być od niego oddzielony; jeśli model jedynie wydłuża ostatnie słowo
   prefiksu, odrzucam taką kontynuację.
2. Odczytuję kolejne fragmenty. Pomijam początkowe białe znaki, a następnie
   zbieram litery pierwszego nowego wyrazu.
3. Gdy pojawi się separator po tym wyrazie, zwracam wyraz i kończę generację.
   Jeśli separator znajduje się wewnątrz tokenu, odcinam nadmiar w tekście.
4. Jeśli model zakończy tekst po pełnym wyrazie, również go zwracam.

Najefektywniejszy jest streaming: odbieram wynik stopniowo i zatrzymuję model
po wykryciu granicy słowa. Przy interfejsie
zwracającym wyłącznie gotowy tekst generuję krótki blok, np. 8 tokenów.
Jeśli nie ma jeszcze granicy słowa, kontynuuję z zachowaniem wygenerowanych
tokenów, zamiast losować początek ponownie. Przy limicie bezpieczeństwa
zgłaszam brak pełnego wyrazu, nie zwracam urwanego fragmentu.

