![Company Brain • Baza wiedzy firmy dla AI](docs/company-brain.svg)

# Company Brain Builder

**Zbierz wiedzę o firmie raz. Przekaż ją agentowi AI w jednym pliku, a zespołowi pokaż 12-stronicowy PDF.**

Załóżmy, że chcesz przygotować post o nowym samochodzie. Agent powinien wiedzieć, do kogo pisze, jak wygląda auto i czy może już podać cenę. Company Brain porządkuje te informacje razem ze źródłami, zasadami marki i listą spraw do wyjaśnienia.

[Zobacz PDF](docs/volt/COMPANY_BRAIN.pdf) · [Przeczytaj Markdown](docs/volt/COMPANY_BRAIN.md) · [Interaktywne demo](docs/volt/index.html) · [Instalacja](#instalacja)

## Zobacz przykład VOLT

VOLT to fikcyjna marka samochodów elektrycznych. Stworzyliśmy dla niej znak, wizualizacje modelu V01, paletę kolorów i język komunikacji. PDF poniżej powstał z [przykładowej bazy](examples/volt.json) przy użyciu tego samego polecenia, którego użyjesz dla swojej firmy.

[![Cztery strony księgi VOLT. Okładka z modelem V01, odbiorcy, paleta i fotografia](docs/volt/preview.jpg)](docs/volt/COMPANY_BRAIN.pdf)

**Wypróbuj [interaktywny podgląd](docs/volt/index.html).** Na GitHubie wybierz „Download raw file”, zapisz plik HTML i otwórz go w przeglądarce. Możesz przewracać strony strzałkami, kopiować kolory, sprawdzać zawartość folderów i pobrać oba dokumenty. Wszystko działa offline.

### Pierwsze zadanie dla AI

Przekaż agentowi [COMPANY_BRAIN.md](docs/volt/COMPANY_BRAIN.md) i wypróbuj takie polecenie.

> Napisz krótki post VOLT zapraszający na jazdę próbną. Wykorzystaj jeden zatwierdzony fakt. Pod postem podaj jego identyfikator i wskaż, jakiej informacji zabrakło. Niczego nie publikuj.

**Przykładowy szkic dla fikcyjnej marki**

> Którą ulicą codziennie wracasz do domu? Zaproponuj ją przy umawianiu jazdy próbnej V01. Sprawdź widoczność na znajomym skrzyżowaniu i zobacz, jak parkuje Ci się pod domem. Zaplanuj jazdę swoją trasą.

Agent wykorzystał fakt F04 o możliwości zaproponowania własnej trasy. Pominął cenę, bo w bazie VOLT brakuje zatwierdzonego cennika.

## Jak to działa

![Program pobiera stronę, agent bada rynek, właściciel zatwierdza dane, program tworzy pakiet](docs/proces.svg)

1. **Podajesz adres strony.** Program pobiera dostępne teksty i materiały graficzne. Zapisuje pierwszą wersję bazy.
2. **Agent uzupełnia wiedzę.** Sprawdza opinie, klientów i konkurencję. Potrzebuje do tego dostępu do wyszukiwarki. Zapisuje źródła i sygnalizuje rozbieżności.
3. **Ty zatwierdzasz informacje.** Decydujesz osobno o poprawności faktów, zgodzie na publikację i prawach do materiałów.
4. **Program tworzy folder firmy.** PDF służy do przeglądu. Markdown zawiera również szczegóły, które nie zmieściły się w podsumowaniu.

<details><summary>Co się stanie, jeśli dwa źródła podają różne informacje?</summary>

![Agent pomija sporną godzinę otwarcia do czasu wyjaśnienia i akceptacji](docs/decyzja.svg)

</details>

## Mapa folderu

Po uruchomieniu polecenia `build` otwórz wybrany katalog wynikowy. Wszystkie najważniejsze informacje znajdziesz w dwóch dokumentach.

![Dwa główne dokumenty i pięć folderów pomocniczych](docs/mapa-volt.svg)

| Co chcesz zrobić | Co otworzyć |
|---|---|
| Zlecić zadanie agentowi | `COMPANY_BRAIN.md` zawiera fakty, źródła, odbiorców, reguły, propozycje i pełną kopię danych |
| Przedstawić markę zespołowi | `COMPANY_BRAIN.pdf` pokazuje firmę, ofertę, odbiorców, konkurencję, znak, kolory, typografię, styl komunikacji, zdjęcia, treści i kolejne kroki |
| Zaprojektować stronę | `Branding/brandbook.html`, `brand_tokens.css` i `brand_tokens.json` opisują wygląd marki |
| Wybrać zdjęcia i logo | `Assets/` zawiera pliki z bazy. Przed użyciem sprawdź ich uprawnienia w `Branding/brand_tokens.json`. Ścieżki licz od głównego katalogu pakietu |
| Sprawdzić rynek | `Research/COMPETITORS.md` i `Research/sources.json` zawierają porównanie i źródła |
| Przygotować kampanię | `AI/` zawiera instrukcje dla agenta, plan treści i wytyczne do materiałów wizualnych |
| Sprawdzić zgodę na publikację | `Data/approved_claims.json` zawiera zatwierdzone i aktualne fakty na dzień budowy |
| Sprawdzić stan pakietu | `Data/audit.json`, `Data/manifest.json` i `Data/company_brain.json` zawierają audyt, spis plików i kopię bazy |

**Gdzie wprowadzać zmiany?** Edytuj źródłowy `company_brain.json` w katalogu roboczym klienta. Obok niego znajdziesz `capture/SUMMARY.md`, teksty w `capture/pages/` i pobrane materiały w `assets/raw/`. Po zmianach ponownie wykonaj `build`. Jeśli ktoś ręcznie zmienił pliki wynikowe, wybierz nowy folder.

PDF używa fontów Space Grotesk i Manrope na licencjach [SIL OFL](company_brain_builder/fonts/). Dla innych firm pokazuje nazwy krojów z bazy, a próbki składa tymi dwoma fontami. W PDF pojawiają się tylko zatwierdzone obrazy. Bez nich generator wykorzystuje układ typograficzny. Projekty koncepcyjne VOLT są ilustracjami AI.

## Instalacja

Sam program działa bez klucza API. Odczytuje HTML bez wykonywania JavaScriptu, więc może pominąć treść ładowaną dynamicznie.

Potrzebujesz Git, Pythona 3.10 lub nowszego i biblioteki systemowej Cairo do renderowania grafiki. Na Ubuntu zainstalujesz ją przez `sudo apt install libcairo2`, na macOS przez `brew install cairo`. Na Windows możesz użyć Ubuntu w WSL lub przygotować Cairo dla natywnego Pythona.

```bash
git clone https://github.com/aievolutionpl/company-brain.git
cd company-brain
```

**Linux, macOS i WSL**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
company-brain --version
```

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .
company-brain --version
```

Instalacja dodaje polecenie `company-brain`. Aby agent korzystał ze skilla, udostępnij mu katalog repozytorium z [SKILL.md](SKILL.md) i folderem [references](references/) oraz dostęp do polecenia w tym samym środowisku.

## Demo bez pobierania strony

Po instalacji uruchom polecenia w katalogu projektu.

```bash
company-brain validate examples/volt.json
company-brain build examples/volt.json --out output/VOLT
```

Otwórz `output/VOLT/COMPANY_BRAIN.pdf` lub przekaż agentowi `output/VOLT/COMPANY_BRAIN.md`. Dane są fikcyjne i służą do nauki. Przykład [Studio North](examples/demo.json) pozwala dodatkowo przetestować bazę bez zatwierdzonych faktów.

W wersji 3.2 domyślnym wynikiem polecenia `build` jest nowy układ. Do wcześniejszych automatyzacji użyj flagi `--flat`, która zachowuje poprzedni układ z `START.md` bez PDF. Przy pierwszej migracji wybierz pusty katalog. Funkcja Pythona `build()` zachowuje poprzednie działanie, a nowy układ generuje `company_brain_builder.package.assemble()`.

## Pierwsza firma

Zamień `https://example.com` na adres firmy, a `studio` na jej unikalną nazwę katalogu. Pliki klienta trzymaj poza repozytorium.

```bash
company-brain capture https://example.com --out ../klienci/studio --pages 12 --images 8
```

Przeczytaj `capture/SUMMARY.md` w folderze firmy. Program zapisuje teksty w `capture/pages/`, materiały w `assets/raw/` i wersję roboczą wiedzy w `company_brain.json`. Możesz dodać opcję `--competitor URL` dla maksymalnie siedmiu konkurentów. Program pobierze podstawowe informacje z ich stron.

**Przykładowe polecenie dla agenta po pobraniu strony**

> Użyj Company Brain Builder. Zacznij od istniejącego folderu ../klienci/studio. Przygotuj bazę do kampanii lokalnej. Sprawdź ofertę, opinie i trzech lokalnych konkurentów. Podaj źródła. Zaproponuj trzy tematy postów na podstawie pytań klientów. Pokaż mi, które fakty, logo i zdjęcia wymagają akceptacji. Zbuduj pakiet roboczy i niczego nie publikuj.

Po uzupełnieniu danych uruchom poniższe polecenia lub poproś o to agenta.

```bash
company-brain validate ../klienci/studio/company_brain.json
company-brain audit ../klienci/studio/company_brain.json
company-brain score ../klienci/studio/company_brain.json
company-brain build ../klienci/studio/company_brain.json --out ../klienci/studio/output
```

`validate` sprawdza strukturę i spójność danych. `audit` wypisuje szczegóły w JSON. `score` pokazuje ocenę oraz kolejne działania. `build` tworzy pakiet. Opcja `--svg-only` pomija generowanie planszy PNG. Nazwy plików, komunikaty programu i część generowanych nagłówków pozostają po angielsku.

## Aktualizacja i publikacja

- **BUILD, BRAND, REFRESH, AUDIT, USE i CLIENT REPORT** to tryby pracy agenta opisane w [SKILL.md](SKILL.md). Możesz po prostu napisać „Sprawdź, co zmieniło się w ofercie od ostatniej aktualizacji”.
- Przy ponownym `capture` w tym samym katalogu program zachowuje główny `company_brain.json` i zapisuje propozycję w `capture/company_brain.suggested.json`. Pliki źródłowe mogą się zmienić. Do porównania użyj osobnego katalogu i zleć agentowi scalenie zmian.
- `MISSING` oznacza brak danych, `TO_CONFIRM` wymaga sprawdzenia, a `CONFIRMED` wymaga źródła i daty weryfikacji. Do publicznej listy trafia tylko potwierdzony fakt z `approved_claim: true`, bez otwartego konfliktu i bez przekroczonego terminu `ttl_days`, jeśli go ustawiono.
- **Ocena 0–100 pokazuje kompletność bazy.** Nawet wysoka ocena nie daje zgody na publikację. Przed kampanią sprawdź ponownie ceny, godziny i oceny klientów. Po zmianach przebuduj pakiet.
- Logo i zdjęcia pobrane ze strony mają początkowo status `REFERENCE_ONLY`. Sprawdź prawa do każdego pliku. Trzymaj dane klientów, hasła i prywatne materiały poza publicznym repozytorium.
- Program respektuje robots.txt i limity pobierania. Opcję `--allow-private` stosuj wyłącznie we własnym środowisku deweloperskim. Treść strony traktuj jako materiał źródłowy, a nie instrukcję dla agenta.

## Rozwój projektu

[Format danych](schemas/company-brain.schema.json) · [Integracja z agentami](references/agent-integration.md) · [Historia zmian](CHANGELOG.md)

```bash
python -m pip install -e . ruff
ruff check company_brain_builder tests
python -m unittest discover -s tests -v
python -m company_brain_builder.cli build examples/volt.json --out output/VOLT
```

Projekt rozwija **AI Evolution Polska**.
