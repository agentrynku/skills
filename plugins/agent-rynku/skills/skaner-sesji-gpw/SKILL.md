---
name: skaner-sesji-gpw
description: Skanuje sesję GPW przez Agent Rynku MCP. Użyj, gdy użytkownik szuka mocnych wzrostów lub spadków intraday, świeżych ESPI, spółek do sprawdzenia po komunikacie lub kontekstu nietypowego ruchu kursu.
---

# Skaner sesji GPW

Używaj połączonego Agent Rynku MCP. Do odczytu potrzebne są zakresy `read:forecast` (rynek i kursy) oraz `read:alerts` (komunikaty i historia depesz). Przy braku dostępu pokaż wynik dostępnej części i nazwij brakujące dane. Wskaż [podłączenie MCP](https://agentrynku.pl/mcp), jeśli użytkownik potrzebuje dostępu.

Zacznij od bieżącej sesji GPW i maksymalnie pięciu spółek, chyba że użytkownik określił inny zakres. Godziny podawaj w strefie Europe/Warsaw. Przy pytaniu o dzisiejszy ruch używaj tylko odczytów z dzisiejszej sesji. Jeśli dostępne są wyłącznie wyniki poprzedniej sesji, powiedz najpierw, że brakuje dzisiejszych danych, i podaj datę ewentualnego odczytu zastępczego.

## Od ruchu kursu

1. Dla pytania o największe dzisiejsze wzrosty i spadki użyj `sector_pulse_pl` z `universe: "all_covered"`, `topMoversPerSector: 5` i `minSymbolsPerSector: 2`. Zbierz kandydatów z `sectors[].topMovers`, usuń duplikaty i posortuj wzrosty oraz spadki osobno według `changePct`. To wspólne czołówki sektorowe dobrane według bezwzględnej zmiany. Przy pytaniu „wszystkie, które ruszyły się o co najmniej X%” użyj `abs(changePct) >= X` dla zwróconych wierszy i wyjaśnij częściowy zakres także wtedy, gdy żadna pozycja w próbce nie przechodzi progu. Podaj `sessionAsOf`, podstawę z `dataBasis` i dostępne `coveredSymbols` oraz `scannedSymbols` dla tej migawki. `currentSessionCoverage` podawaj z jego własnym `sessionAsOf`, bo przy powrocie do danych dziennych może dotyczyć innej sesji. `intradayAsOf` to czas najnowszego wejścia migawki, wspólny dla podsumowania. Gdy klient udostępnia tylko `whats_moving_now`, skorzystaj z dostępnych w nim czołówek sektorowych, sprawdź świeżość i podaj węższy zakres.
2. Dla pytania o ruch nietypowy dla spółki użyj `get_market_anomalies` z `symbolsScope: "all_covered"`, `withSynthesis: false`. Domyślny próg 1,5 dotyczy zmienności spółki. Podawaj zmianę procentową, podstawę i datę sesji wiersza. Jeśli odpowiedź poda przycięcie lub liczniki pokrycia, ujawnij je.
3. Gdy użytkownik pyta „co za tym stoi?”, dopasuj spółki do `get_espi_stream` z okna odpowiadającego badanej sesji. Gdy potrzebujesz godziny ceny konkretnej spółki, pobierz kwotowania krótkiej listy w jednej paczce. Jeśli nowe kwotowanie dało inną zmianę, odróżnij ją od wcześniejszej wartości z migawki. `get_news_history` użyj dla wybranego symbolu, jeśli trzeba sprawdzić inne depesze lub szczegóły. Jeżeli w sprawdzonych źródłach brak zdarzenia, powiedz to wprost. Zbieżność godzin opisuj jako możliwy kontekst.

## Od komunikatu

1. Użyj `get_espi_stream` z `scope: "all"`, `period: "dzis"` i `limit: 50`. Dla ogólnego przeglądu daj pierwszeństwo wynikom, zmianom prognoz, istotnym umowom, finansowaniu i decyzjom regulacyjnym. Domyślnie pomiń formalności. Sprawdzaj kolejne strony po `nextOffset`, jeśli są potrzebne do pokrycia okna użytkownika. Zakończ po ostatniej stronie, przy braku postępu offsetu, powtórzeniu strony albo zgłoszonym przycięciu offsetu. Ujawnij przycięcie lub odczyt części okna. Unikaj powtórek tego samego zdarzenia i przypisuj kwotowania tylko do potwierdzonych emitentów. Przy pytaniu o jedną firmę i konkretny komunikat zacznij od identyfikacji publikacji dla tej firmy, np. przez `get_news_history` lub sprawdzony link źródłowy, potem pobierz kwotowanie tej firmy.
2. Dla krótkiej listy pobierz `get_intraday_quote` w jednym wywołaniu (do 10 symboli w paczce). Dopasuj po potwierdzonym instrumencie GPW. Gdy alias lub rynek budzi wątpliwość, sprawdź symbol w `search_gpw_companies`. Używaj `quote.changePctVsPrevClose`, `quote.asOf`, wolumenu i przyczyny ewentualnego braku kwotowania. Zmiana od poprzedniego zamknięcia ma własną kolumnę.
3. Porównaj `publishedAt` z `quote.asOf`. Gdy ostatnie kwotowanie jest wcześniejsze lub z innej sesji, oznacz „brak kwotowania po publikacji w badanej sesji”. Gdy jest późniejsze, nadal potrzebujesz udokumentowanej ceny sprzed publikacji, by policzyć zmianę po zdarzeniu. Jeśli użytkownik o nią prosi, sprawdź `get_intraday_candles` dla wybranego symbolu. Świece są godzinowe, a pokrycie ograniczone. Przybliżenie podaj tylko przy dwóch porównywalnych, datowanych obserwacjach, po obu stronach publikacji. Pomiń świece, których przedział przecina chwilę publikacji, i świece w toku. Podaj oba czasy i rozdzielczość albo „brak podstawy do pomiaru”.

`get_alerts` czyta alerty dostarczone na konto. Używaj go przy prośbie o własne alerty. Gdy „alert SP” może oznaczać inny strumień niż ESPI lub alerty konta, ustal źródło przed podaniem poziomu pokrycia.

## Odpowiedź

Zacznij od daty sesji, podstawy notowań i zakresu odczytu. Pokaż symbol, zmianę, dostępną godzinę kwotowania, istotny wolumen oraz dopasowany komunikat z godziną i linkiem do źródła. Zmianę z `get_intraday_quote` opisz jako zmianę od poprzedniego zamknięcia. Przy czołówkach sektorowych podaj czas migawki nad listą, a intraday opisz jako zmianę względem ostatniego zapisanego zamknięcia. Oznacz opóźnienie kwotowań (~15 min) i zwróć uwagę na niski wolumen lub stary odczyt, gdy widać to w danych. Wolumen podawaj w akcjach, obrót w PLN tylko na podstawie danych o obrocie. Brak lub błąd danych nie jest zmianą 0%. Listę przedstaw jako materiał do sprawdzenia. Używaj wyłącznie odczytów MCP, bez zapisu na koncie i bez składania zleceń.
