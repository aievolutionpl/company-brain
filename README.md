# Company Brain Builder

**Jedna baza wiedzy o firmie dla agentów AI.** Podajesz adres strony, a narzędzie zbiera ofertę, dane kontaktowe i materiały marki. Agent uzupełnia informacje o rynku i klientach. Właściciel wskazuje, które fakty i materiały można wykorzystać publicznie.

Dzięki temu osoba przygotowująca reklamę, chatbot i agent projektujący stronę mogą korzystać z tych samych ustaleń. Gdy zmienia się oferta, aktualizujesz bazę, tworzysz nowy pakiet i udostępniasz go agentom.

**[Wypróbuj demo](#demo-bez-pobierania-strony) · [Zobacz instrukcję agenta](SKILL.md) · [Sprawdź przykład danych](examples/demo.json)**

## Przykład z praktyki

Salon kominków chce zaprosić klientów na sobotnią prezentację. Na stronie widnieje godzina otwarcia 9.00, a w profilu firmy 10.00. Agent zapisuje rozbieżność, przygotowuje szkic bez godziny i prosi właściciela o potwierdzenie. Po wyjaśnieniu i zatwierdzeniu informacji do publikacji można wygenerować nowy pakiet dla zespołu.

## Jak to działa

| Etap | Kto działa | Co otrzymujesz |
|---|---|---|
| 1. Zebranie danych | Program w terminalu | Teksty podstron, kontakty, odnośniki do profili, zdjęcia, możliwe wersje logo, kolory i fonty |
| 2. Analiza | Agent AI z dostępem do wyszukiwarki | Źródła, porównanie konkurencji, potrzeby klientów, propozycje tematów i pytania do firmy |
| 3. Weryfikacja | Agent i właściciel | Potwierdzone fakty, osobne zgody na publikację oraz zasady użycia materiałów |
| 4. Budowa pakietu | Program w terminalu | Instrukcje dla agentów, księgę marki, pliki do projektowania i audyt braków |

Sam program działa bez kluczy API. Wyszukiwanie, analiza opinii i interpretacja marki wymagają agenta z odpowiednimi narzędziami. Program nie uruchamia JavaScriptu, więc może pominąć treści ładowane dynamicznie.

## Instalacja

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

W katalogu projektu uruchom przykład fikcyjnego studia. Po instalacji ten krok działa offline.

```bash
company-brain validate examples/demo.json
company-brain score examples/demo.json
company-brain build examples/demo.json --out output/demo
```

Otwórz `output/demo/brandbook.html` w przeglądarce. Zobacz też `output/demo/AGENT_CONTEXT.md` i `output/demo/approved_claims.json`. Demo celowo zawiera braki. Wynik 37/100 i pusta lista informacji do publikacji pokazują, jak wygląda baza przed akceptacją.

<p align="center"><img src="docs/example-board.png" alt="Przykładowa plansza identyfikacji wizualnej fikcyjnego studia" width="65%"></p>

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

## Który plik otworzyć

| Zadanie | Pliki w katalogu wynikowym |
|---|---|
| Wprowadzenie agenta w temat | `AGENT_CONTEXT.md` i `SYSTEM_PROMPT.md` |
| Sprawdzenie oferty, źródeł i braków | `COMPANY_BRAIN.md` i `company_brain.json` |
| Przygotowanie reklamy lub odpowiedzi chatbota | `approved_claims.json` z informacjami dopuszczonymi do publikacji w dniu budowy |
| Planowanie treści i analiza rynku | `CONTENT_PLAYBOOK.md` i `COMPETITORS.md` |
| Projektowanie strony | `brand_tokens.css` i `brand_tokens.json` z kolorami i fontami |
| Przygotowanie grafiki lub filmu | `creative_brief.md` oraz plansza `brand_guidelines.png` lub `brand_guidelines.svg` |
| Przegląd marki w przeglądarce | `brandbook.html` |
| Kontrola jakości i spis plików | `audit.json` i `manifest.json` |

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
python -m company_brain_builder.cli build examples/demo.json --out output/demo
```

Projekt rozwija **AI Evolution Polska**.
