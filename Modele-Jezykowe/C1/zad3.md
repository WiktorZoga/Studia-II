# Zadanie 3. Znak wodny C, S, K

Przy generacji **lekko zwiększam prawdopodobieństwo słów zaczynających się
na C, S lub K**, zamiast wymagać, aby każde słowo spełniało warunek. Wielkość
premii reguluje kompromis między naturalnością tekstu a wykrywalnością.

Detektor liczy udział takich słów: `r = liczba słów C/S/K / liczba słów`.
Porównuje go z udziałem `p₀` zmierzonym dla zwykłych tekstów w tym samym
języku, o podobnym temacie i stylu. Nie należy zakładać `p₀ = 3/26`, bo litery
nie są jednakowo częste.

- **Długi tekst:** niewielka nadwyżka może stać się statystycznie wyraźna.
  Przy większej liczbie słów przypadkowe wahania udziału są mniejsze.
- **Krótki tekst:** przypadkowe wahania są duże. Kilka słów na C/S/K nie jest
  przekonującym dowodem. Silniejsza premia ułatwi wykrycie, ale może brzmieć
  sztucznie.

**Przykład umowny:** jeśli zwykły udział wynosi 20%, trzy takie słowa na
dziesięć nie dziwią. Udział 30% w tysiącu słów jest już mocniejszym sygnałem.

To sygnał statystyczny, nie dowód autorstwa. Temat tekstu może sam zwiększyć
częstość tych liter, a parafraza lub zamiana słów może osłabić znak.
