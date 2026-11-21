# Zadanie 7. Tłumaczenie za pomocą Polki

Użyłem bazowego modelu **`eryk-mazus/polka-1.1b`** i promptowania few-shot.
Model dostaje przykłady par tłumaczeń i kontynuuje ten sam format:

```text
Angielski: I like dogs.
Polski: Lubię psy.
Angielski: She has a cat.
Polski: Ona ma kota.
Angielski: This is my house.
Polski: To jest mój dom.
Angielski: Good morning.
Polski: Dzień dobry.
Angielski: The sky is blue.
Polski:
```

Przykłady pokazują zadanie bez ponownego treningu. Przy drugim teście
zmieniam tylko ostatnie zdanie angielskie.

**Rzeczywiste wyniki z 2.11.2026:**

| Zdanie testowe w ostatniej parze | Pierwsza linia odpowiedzi modelu | Ocena |
| --- | --- | --- |
| `The sky is blue.` | `Niebo jest niebieskie.` | Poprawnie |
| `I like cats.` | `Lubię psy.` | Błędnie: powinno być „Lubię koty” |

Ustawienia: `do_sample=False`, `max_new_tokens=24`, bez końcowej spacji
po `Polski:`. Z generacji biorę pierwszą linię, bo model następnie dopisuje
kolejne pary. Rewizja modelu: `8d391a5da2fd510de8a7b05cbffcf30ad3d7c241`;
Python 3.12.13, Transformers 5.18.0, PyTorch 2.14.1, CPU, float32.

W drugim przykładzie model kopiuje zwierzę z demonstracji, więc few-shot
nie gwarantuje zachowania znaczenia.

## Jak pomaga słownik?

Do prompta dodaję odpowiedniki, np. `cats → koty`, `like → lubić`.
Generuję kilka tłumaczeń, odrzucam zmieniające znaczenie i wybieram płynne.
Słownik pilnuje znaczenia, a model układa zdanie, uwzględniając odmianę
i kontekst. Dzięki temu można odrzucić błędne „Lubię psy”.
[Źródło: karta bazowego modelu Polka](https://huggingface.co/eryk-mazus/polka-1.1b).
