# 10. Następny token poza językiem: melodie MIDI

**Aplikacja:** model autoregresyjny kontynuuje melodię na podstawie jej początku.

**Korpus:** otwarte/licencjonowane pliki MIDI → jedna ścieżka melodyczna → kwantyzacja do siatki np. 1/16 taktu → krótkie fragmenty. Podział train/test **po utworach**, przed cięciem na fragmenty.

**Tokenizacja zdarzeń:**

- `NOTE_60`: wysokość nuty 60 (MIDI);
- `DUR_4`: czas trwania 4 jednostek;
- `REST_2`: pauza 2 jednostki;
- `BOS`, `EOS`: początek/koniec fragmentu.

Przykład: `BOS NOTE_60 DUR_4 NOTE_64 DUR_4 REST_2 NOTE_67 DUR_2 EOS`.

Trening: standardowy **next-token prediction**. Podczas generacji maskujemy niepoprawne przejścia (po `NOTE` musi być `DUR`); tokeny zamieniamy z powrotem na MIDI.
