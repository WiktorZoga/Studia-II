# CodinGame: narzędzia do lokalnej automatyzacji

Zakres: ponownie używalny warsztat lokalnego rozwoju i benchmarkowania botów.
Nie wybrano tu gry ani konkursu. Badanie źródeł, bez uruchamiania meczów,
instalacji, logowania, rejestracji ani wysyłania kodu.

## Potwierdzone możliwości oficjalnego silnika Java

- `MultiplayerGameRunner.addAgent` przyjmuje klasę Java, polecenie lub tablicę
  argumentów procesu; można więc uruchamiać lokalne skompilowane boty.
  `setSeed(Long)`, `setGameParameters(Properties)` i `setLeagueLevel(int)`
  przekazują ustawienia do gry. Numer ligi wymaga sprawdzenia w konkretnym
  referee; ustawienie jest globalne dla procesu.
  [Źródło: MultiplayerGameRunner](https://github.com/CodinGame/codingame-game-engine/blob/master/runner/src/main/java/com/codingame/gameengine/runner/MultiplayerGameRunner.java).
- `simulate()` wykonuje mecz bez serwera. Wynik zawiera m.in. wyniki punktowe,
  stdout, stderr, podsumowania, dane widoku, parametry oraz `failCause`.
  Wyniki punktowe pochodzą z implementacji gry; interpretacja zwycięstwa,
  remisu i wartości ujemnych pozostaje zależna od niej.
  [Źródło: GameRunner](https://github.com/CodinGame/codingame-game-engine/blob/master/runner/src/main/java/com/codingame/gameengine/runner/GameRunner.java),
  [GameResult](https://github.com/CodinGame/codingame-game-engine/blob/master/runner/src/main/java/com/codingame/gameengine/runner/simulate/GameResult.java).
- `start()` / `start(port)` wykonuje mecz i uruchamia lokalny serwer powtórki
  (domyślnie port 8888). Jest to przydatne do oglądania błędów; masowe serie mogą
  korzystać z `simulate()`.
  [Źródło: GameRunner](https://github.com/CodinGame/codingame-game-engine/blob/master/runner/src/main/java/com/codingame/gameengine/runner/GameRunner.java).
- Referee wybiera limit odpowiedzi. Runner przekazuje go do odczytu stdout;
  `Agent.getOutput` mierzy upływ czasu przez `System.nanoTime()` i oczekuje
  określonej liczby linii. To lokalny pomiar czasu oczekiwania, nie gwarancja
  identycznej wydajności na maszynach platformy.
  [Źródło: GameRunner](https://github.com/CodinGame/codingame-game-engine/blob/master/runner/src/main/java/com/codingame/gameengine/runner/GameRunner.java),
  [Agent](https://github.com/CodinGame/codingame-game-engine/blob/master/runner/src/main/java/com/codingame/gameengine/runner/Agent.java).
- `GameManager` udostępnia `setTurnMaxTime`, `setFirstTurnMaxTime`,
  `setTimebank` i `setMaxTurns`, z kontrolą dopuszczalnych wartości i budżetu
  gry. Zmiana lokalnego limitu wymaga kontroli wersji silnika/referee i nie
  zmienia limitu zgłoszenia na platformie.
  [Źródło: GameManager](https://github.com/CodinGame/codingame-game-engine/blob/master/engine/core/src/main/java/com/codingame/gameengine/core/GameManager.java).

Wnioski projektowe, jeszcze bez weryfikacji wykonaniem: przypiąć wersję referee
i silnika, tworzyć nowy runner dla meczu, zapisywać seed, strony, wersje botów,
surowe wyniki i błędy. Do równoległych meczów najprościej izolować JVM-y:
`GameRunner` podmienia globalne `System.out`/`System.err`, a ustawienia ligi są
globalne. Sam seed nie dowodzi deterministyczności całej gry i botów.
[Podstawa: GameRunner](https://github.com/CodinGame/codingame-game-engine/blob/master/runner/src/main/java/com/codingame/gameengine/runner/GameRunner.java),
[MultiplayerGameRunner](https://github.com/CodinGame/codingame-game-engine/blob/master/runner/src/main/java/com/codingame/gameengine/runner/MultiplayerGameRunner.java).

## Oficjalna integracja agentów i zakres regulaminów

CodinGame publikuje obecnie oficjalną dokumentację agentów: API `/api/v1/`,
autoryzacja przez OAuth device flow, odczyt reguł, gry testowe, tekstowe logi,
zgłoszenia i ranking. Obejmuje konkursy botów oraz stałe gry bot programming,
optimization i code golf; Arcade jest wyłączone z gry przez agentów.
API nie dostarcza wizualnych powtórek. Jest to informacja o dostępnej integracji,
nie krok wymagany do lokalnych benchmarków.
[Źródło: llms.txt](https://www.codingame.com/llms.txt),
[oficjalny skill API](https://www.codingame.com/api/v1/docs/skill).

Dokumentacja opisuje odtwarzanie gry z tymi samymi przeciwnikami, miejscami
i opcjami przez `replay_game_id`, zmienne limity zgłoszeń/testów i respektowanie
`Retry-After`. Nie należy utrwalać przykładowych limitów jako stałych. Nie
instalowano tego skilla i nie wykonywano jego poleceń autoryzacyjnych.
[Źródło: oficjalny skill API](https://www.codingame.com/api/v1/docs/skill).

Jednocześnie ogólna strona konkursowa `/rules`, art. 2 i 8, wymaga samodzielnej
pracy i wymienia pomoc osoby lub maszyny wśród podstaw dyskwalifikacji.
[Źródło: Contest rules](https://www.codingame.com/rules).
Strona `/start/` wprost zaprasza użytkowników Codex i innych agentów do
tworzenia, testowania i zgłaszania botów.
[Źródło: Start](https://www.codingame.com/start/).
Te źródła mają różny zakres i nie wyjaśniają jednoznacznie wzajemnego
pierwszeństwa. Nie wynika z nich ani uniwersalny zakaz AI, ani zezwolenie na
AI w każdym wydarzeniu. Po otrzymaniu URL trzeba sprawdzić kategorię gry,
konkretne zasady wydarzenia i ewentualne ograniczenia organizatora.

## Co pozostaje do sprawdzenia po wyborze gry

Oficjalny publiczny referee i jego licencja, wersja Javy/Mavena, protokół,
liczba graczy, znaczenie lig, ograniczenia czasu/pamięci, deterministyczność,
semantyka wyniku i awarii oraz możliwość zapisania/odtworzenia powtórki.
Przed wdrożeniem wykonać jeden mecz baseline–baseline i powtórzyć go po innych
meczach oraz przy zamianie stron. To proponowana kontrola, nie wynik badania.

Źródła kodu powyżej wskazują ruchomą gałąź `master`; przed implementacją
przypiąć commit zgodny z zależnością wybranego referee. Nie zakładać, że API
opisane przez najnowszą dokumentację istnieje w starszym silniku danej gry.
