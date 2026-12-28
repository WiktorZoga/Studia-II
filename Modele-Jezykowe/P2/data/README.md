# Dane

- [variants_demo.txt](variants_demo.txt) — przykład zadania 4 z PDF.
- [prefix_pdf.txt](prefix_pdf.txt) — prefiks piekarza z PDF.
- [prefixes_demo.txt](prefixes_demo.txt) — dodatkowe przykłady, nie lista SKOS.
- [prefiksy.txt](prefiksy.txt) — rozpakowana kursowa lista 103 563 wierszy.
  Archiwum lokalne jest identyczne bajt w bajt z [archiwum z folderu P2](https://drive.google.com/file/d/1S-A03UzkaskpLiZ2eK-UhE6JaXoWWF7i/view).
- `official/` — pobrane dane; źródła i SHA-256 w `sources.json`.

Folder kursowy [P2](https://drive.google.com/drive/folders/1TsUvZIzpGBbI6jxxa-Sr6X0AJsG-MCFY)
zawiera też dane zagadek i `plwiktionary_for_riddles.txt` (format `hasło ;; definicja`).
Plik zagadek jest identyczny z kopią lokalną. Słownik kursowy i oczyszczona
kopia zawierają ten sam zbiór 8085 haseł. P2.3 czyta definicje z pliku kursowego.

Źródło: [notatnik Olimpiady AI](https://github.com/OlimpiadaAI/I-OlimpiadaAI/blob/main/first_stage/riddles/zagadki.ipynb).
Definicje pochodzą z polskiego Wikisłownika, formy słów z polimorfologik;
przy dalszym użyciu zachowaj ich atrybucję i warunki licencji.

Formaty: `odpowiedź ;; zagadka`, `hasło ### definicja`, `forma baza`.
Dane zawierają 1993 zagadki i 8085 haseł. Pięć odpowiedzi jest poza słownikiem
i pozostaje błędami w ocenie. Testowane 200 zagadek ma pełne pokrycie.
