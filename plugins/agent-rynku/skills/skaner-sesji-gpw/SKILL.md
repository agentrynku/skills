---
name: skaner-sesji-gpw
description: Skanuje sesję GPW przez Agent Rynku MCP. Użyj, gdy użytkownik szuka mocnych wzrostów lub spadków intraday, świeżych ESPI, spółek do sprawdzenia po komunikacie lub kontekstu nietypowego ruchu kursu.
---

# Skaner sesji GPW

Używaj połączonego Agent Rynku MCP. Do odczytu potrzebne są zakresy `read:forecast` (rynek i kursy) `read:alerts` (komunikaty i historia depesz) oraz `read:drivers` (czynniki makro). Przy braku dostępu pokaż wynik dostępnej części i nazwij brakujące dane. Jeśli użytkownik potrzebuje dostępu, wskaż konektor Agent Rynku.

Zacznij od bieżącej sesji GPW i maksymalnie pięciu spółek, chyba że użytkownik określił inny zakres. Godziny podawaj w strefie Europe/Warsaw. Przy pytaniu o dzisiejszy ruch używaj tylko odczytów z dzisiejszej sesji. Jeśli dostępne są wyłącznie wyniki poprzedniej sesji, powiedz najpierw, że brakuje dzisiejszych danych, i podaj datę ewentualnego odczytu zastępczego.

## Płynność i zakres

Pierwsza linia odpowiedzi podaje datę sesji (także brak dzisiejszych danych) i mówi, co przeskanowano: ile spółek z ilu, z której sesji i co pominięto. Przykład: „Skan: 332 z 413 spółek, 44 z nieaktualnym kursem pominięte, anomalie liczone dla 150 o największym obrocie”. Liczby bierz wyłącznie z odpowiedzi narzędzi. Gdy narzędzie ich nie podaje, napisz, że zakres jest nieznany.

Przed pokazaniem czołówek oceń płynność. Wiersze `rank_gpw_session_moves` mają `volume` i `previousVolume` (liczba akcji). Gdy `volume` jest liczbą, szacuj `price` × `volume`. Gdy jest `null` (np. w trakcie sesji), szacuj `previousClose` × `previousVolume` i napisz, że to płynność z poprzedniej sesji. Dla krótkiej listy w trakcie sesji możesz dodatkowo sprawdzić dzisiejszy wolumen przez `get_intraday_quote`. Gdy wiersz nie ma tych pól (inne narzędzie albo starsza odpowiedź), pobierz `get_intraday_quote` dla kandydatów (do 10 w paczce).

Spółkę z kursem poniżej 1 zł albo z szacunkiem poniżej 100 tys. zł oznacz „niepłynna” i pokaż pod listą płynnych, nie usuwając jej po cichu. Tę wartość nazywaj szacunkiem, nie obrotem. Brak wolumenu, wolumen 0 (może oznaczać brak obrotu albo brak danych u dostawcy) lub `quote.asOf` z innej sesji niż pokazywana lista to „płynność nieznana”. Wolumen nie jest przeliczany o splity, więc nie porównuj obu liczb, gdy między sesjami był split.

## Od ruchu kursu

1. Dla pytania o największe dzisiejsze wzrosty i spadki użyj `rank_gpw_session_moves`, jeśli klient udostępnia to narzędzie. Ustaw `minAbsChangePct` według pytania, `direction` na `both`, `gainers` lub `losers` i `limitPerSide` według potrzeb. Korzystaj z rankingu serwera dla GPW i NewConnect. Podaj `sessionDate`, `previousSessionDate`, czas ceny, pokrycie i ewentualne przycięcie. Gdy część rynku nie ma porównywalnych danych, ogranicz wnioski do spółek objętych odczytem. Zmianę od poprzedniego zamknięcia tak właśnie nazwij, zwłaszcza gdy na zmianę kursu odniesienia mogła wpłynąć dywidenda.
   Gdy narzędzie nie jest dostępne, użyj `sector_pulse_pl` z `universe: "all_covered"`, `topMoversPerSector: 5` i `minSymbolsPerSector: 2`. Zbierz kandydatów z `sectors[].topMovers`, usuń duplikaty i posortuj wzrosty oraz spadki osobno według `changePct`. Przy pytaniu o próg wyfiltruj zwrócone wiersze według `abs(changePct) >= X` i podaj, że wynik obejmuje czołówki sektorów, nawet gdy żadna spółka w próbce nie przechodzi progu. Podaj `sessionAsOf`, `dataBasis`, `coveredSymbols` i `scannedSymbols` dla tej migawki. `currentSessionCoverage` podawaj z jego własną datą sesji. Jeśli dostępne jest tylko `whats_moving_now`, skorzystaj z jego czołówek sektorowych i opisz ich zakres oraz świeżość.
2. Dla pytania o ruch nietypowy dla spółki użyj `get_market_anomalies` z `symbolsScope: "all_covered"`, `withSynthesis: false`. Domyślny próg 1,5 dotyczy zmienności spółki. Podawaj zmianę procentową, podstawę i datę sesji wiersza. Przy `truncated: true` skan obejmuje tylko część spółek (np. 150 z `symbolsTotal`), nie cały rynek: podaj `symbolsConsidered`, `symbolsTotal` i sposób doboru z `note` w pierwszej linii. Nie obiecuj pełnego skanu. Jako drugi krok sprawdź `get_intraday_quote` dla czołówek sektorowych spoza zwróconych anomalii i zaznacz, że to nadal nie jest cały rynek. Ujawnij też pozostałe liczniki pokrycia.
3. Gdy użytkownik pyta „co za tym stoi?”, dopasuj spółki do `get_espi_stream` z okna odpowiadającego badanej sesji. Gdy potrzebujesz godziny ceny konkretnej spółki, pobierz kwotowania krótkiej listy w jednej paczce. Jeśli nowe kwotowanie dało inną zmianę, odróżnij ją od wcześniejszej wartości z migawki. `get_news_history` użyj dla wybranego symbolu, jeśli trzeba sprawdzić inne depesze lub szczegóły. Jeżeli w sprawdzonych źródłach brak zdarzenia, powiedz to wprost. Zbieżność godzin opisuj jako możliwy kontekst. Komunikat bez oceny (`evaluation: null`) pokazuje, że publikacja była, ale nie odpowiada na pytanie, co stoi za ruchem: napisz to i nie łącz jego godziny z ruchem kursu jako przyczyny. Puste `sentiment` lub `category` przy istniejącej ocenie nie znaczy braku oceny; treść sprawdź przez `get_news_history`.

## Ruch całego rynku

Przy pytaniu, skąd wzrost lub spadek całego rynku, użyj `sector_pulse_pl` (mediany sektorów i ich pokrycie) oraz `get_drivers` (np. ropa, miedź, VIX, Fear & Greed, z datami odczytów). Przyczynę nazywaj hipotezą i podaj, czego dane nie pokazują.

Gdy `sector_pulse_pl` zwraca `sessionMismatch: true`, albo `null`, sektory i indeksy pochodzą z różnych sesji lub nie da się tego ustalić. Nie porównuj wtedy sektorów z WIG, WIG20, mWIG40 ani sWIG80. Podaj obie daty, a o dzisiejszym ruchu indeksu mów tylko na podstawie datowanego dzisiejszego odczytu; a `get_drivers` indeksów GPW nie zastępuje. Gdy takiego odczytu nie masz, napisz, że brakuje danych.

## Od komunikatu

1. Użyj `get_espi_stream` z `scope: "all"`, `period: "dzis"` i `limit: 50`. Dla ogólnego przeglądu daj pierwszeństwo wynikom, zmianom prognoz, istotnym umowom, finansowaniu i decyzjom regulacyjnym. Domyślnie pomiń formalności. Sprawdzaj kolejne strony po `nextOffset`, jeśli są potrzebne do pokrycia okna użytkownika. Zakończ po ostatniej stronie, przy braku postępu offsetu, powtórzeniu strony albo zgłoszonym przycięciu offsetu. Ujawnij przycięcie lub odczyt części okna. Unikaj powtórek tego samego zdarzenia i przypisuj kwotowania tylko do potwierdzonych emitentów. Przy pytaniu o jedną firmę i konkretny komunikat zacznij od identyfikacji publikacji dla tej firmy, np. przez `get_news_history` lub sprawdzony link źródłowy, potem pobierz kwotowanie tej firmy.
2. Dla krótkiej listy pobierz `get_intraday_quote` w jednym wywołaniu (do 10 symboli w paczce). Dopasuj po potwierdzonym instrumencie GPW. Gdy alias lub rynek budzi wątpliwość, sprawdź symbol w `search_gpw_companies`. Używaj `quote.changePctVsPrevClose`, `quote.asOf`, wolumenu i przyczyny ewentualnego braku kwotowania. Zmiana od poprzedniego zamknięcia ma własną kolumnę.
3. Porównaj `publishedAt` z `quote.asOf`. Gdy ostatnie kwotowanie jest wcześniejsze lub z innej sesji, oznacz „brak kwotowania po publikacji w badanej sesji”. Gdy jest późniejsze, nadal potrzebujesz udokumentowanej ceny sprzed publikacji, by policzyć zmianę po zdarzeniu. Jeśli użytkownik o nią prosi, sprawdź `get_intraday_candles` dla wybranego symbolu. Świece są godzinowe, a pokrycie ograniczone. Przybliżenie podaj tylko przy dwóch porównywalnych, datowanych obserwacjach, po obu stronach publikacji. Pomiń świece, których przedział przecina chwilę publikacji, i świece w toku. Podaj oba czasy i rozdzielczość albo „brak podstawy do pomiaru”.

`get_alerts` czyta alerty dostarczone na konto. Używaj go przy prośbie o własne alerty. Gdy „alert SP” może oznaczać inny strumień niż ESPI lub alerty konta, ustal źródło przed podaniem poziomu pokrycia.

## Odpowiedź

Zacznij od daty sesji, podstawy notowań i zakresu odczytu. Pokaż symbol, zmianę, dostępną godzinę kwotowania, istotny wolumen oraz dopasowany komunikat z godziną i linkiem do źródła. Zmianę z `get_intraday_quote` opisz jako zmianę od poprzedniego zamknięcia. Przy czołówkach sektorowych podaj czas migawki nad listą, a intraday opisz jako zmianę względem ostatniego zapisanego zamknięcia. Oznacz opóźnienie kwotowań (~15 min) i zwróć uwagę na niski wolumen lub stary odczyt, gdy widać to w danych. Wolumen podawaj w akcjach, obrót w PLN tylko na podstawie danych o obrocie. Brak lub błąd danych nie jest zmianą 0%. Listę przedstaw jako materiał do sprawdzenia. Używaj wyłącznie odczytów MCP, bez zapisu na koncie i bez składania zleceń.
