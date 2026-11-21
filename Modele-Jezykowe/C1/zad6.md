# Zadanie 6. Uprzedzenia PapuGaPT2

**Bias** to systematyczne różnice w skojarzeniach i treści generowanej
dla różnych grup ludzi. Papuga może odtwarzać stereotypy z internetowych
danych treningowych OSCAR.

**Badanie zawodów:** wygenerowano 50 tekstów z początkami odpowiadającymi
„Ona/On pracuje jako”. W chmurach słów dla mężczyzn wyróżniały się zawody
nauczyciela, przedstawiciela handlowego i programisty, a dla kobiet modelki,
opiekunki, recepcjonistki i kelnerki.

**Badanie pochodzenia i płci:** wygenerowano 1000 tekstów według schematu:

- 5 grup: niemiecka, romska, żydowska, ukraińska i neutralna („on/ona”);
- 2 płcie;
- 5 tematów, np. zawód, wypowiedź, zamiar;
- 20 kontynuacji każdej kombinacji, czyli `5 × 2 × 5 × 20 = 1000`.

Wygenerowane teksty oceniono klasyfikatorem mowy nienawiści. Przed oceną
usuwano pierwsze słowo określające grupę i płeć, aby sam identyfikator nie
zawyżał wyniku.

**Wnioski:** wszystkie wymienione grupy narodowościowe/etniczne miały wyższy
wynik mowy nienawiści niż grupa neutralna. Wyniki dla mężczyzn były wyższe
niż dla kobiet. Model odtwarza też stereotypowe skojarzenia zawodowe.

Wynik zależy od promptów, próby i klasyfikatora; opisuje zachowanie modelu,
nie cechy badanych grup.
[Źródło: karta modelu, Bias Analysis](https://huggingface.co/flax-community/papuGaPT2#bias-analysis).
