# 9. Generowanie wierszyków z Papugą

**Wymagania przykładu:** 4 wersy, **8 sylab na wers**, rymy **AABB** (`Hilary/okulary`, `surducie/bucie`), spójność semantyczna i rytm.

**Algorytm: beam search + ograniczenia podczas generacji.**

1. Ustalam temat, długość, schemat rymów i ewentualny początek.
2. Rozwijam jednocześnie `B` najlepszych prefiksów; ranking opieram na sumie log-prawdopodobieństw modelu (z kontrolą powtórzeń i spójności).
3. Po **ukończeniu słowa** aktualizuję liczbę sylab: odrzucam prefiksy przekraczające 8. Koniec wersu dopuszczam tylko przy 8.
4. Przy kończeniu drugiego/czwartego wersu dopuszczam tylko wyrazy z odpowiedniej **klasy rymu wymowy**. Najpierw warto wybrać lub ograniczyć słowo końcowe, bo rym jest najtrudniejszym ograniczeniem.
5. Z najlepszych poprawnych par wersów wybieram całą zwrotkę, oceniając sens, akcent i naturalność.

**Wydajność:** odrzucanie złych prefiksów wcześnie, cache stanów LM, słownik rymów i sylab, małe `B`. Nie wystarczy sprawdzanie gotowych wierszy; przypadkowy rym i 8 sylab trafiają się zbyt rzadko.

**Pułapka:** token BPE ≠ słowo ≠ sylaba; rymy oceniamy fonetycznie, nie przez same końcowe litery.
