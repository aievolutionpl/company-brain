![Company Brain • Baza wiedzy firmy dla AI](docs/company-brain.svg)

# Company Brain Builder

**Podajesz adres strony firmy. Otrzymujesz folder, z którego agent AI może korzystać przy pisaniu postów, tworzeniu ofert i projektowaniu strony.** W środku znajdzie informacje o firmie, zasady komunikacji, materiały marki i listę faktów zatwierdzonych do publikacji.

Wyobraź sobie, że jutro do zespołu dołącza nowa osoba. Co jej pokażesz, żeby mogła przygotować pierwszy post? Company Brain pomaga zebrać te materiały w jednym miejscu. Każdemu kolejnemu agentowi możesz udostępnić ten sam zestaw plików.

[Jak to działa](#jak-to-działa) · [Mapa folderu](#mapa-folderu) · [Instalacja](#instalacja) · [Demo](#demo-bez-pobierania-strony) · [Instrukcja agenta](SKILL.md)

## Jak to działa

![Program pobiera stronę, agent sprawdza źródła, właściciel zatwierdza informacje, program tworzy pakiet](docs/proces.svg)

1. **Podajesz adres.** Program odczytuje podstrony i pobiera dostępne materiały. Powstaje pierwsza wersja bazy.
2. **Agent sprawdza szczegóły.** Porównuje ofertę z konkurencją, szuka pytań klientów w opiniach i wskazuje luki. Do tego potrzebuje dostępu do wyszukiwarki.
3. **Ty decydujesz.** Potwierdzasz fakty i określasz, które informacje oraz zdjęcia można wykorzystać publicznie.
4. **Program buduje pakiet.** Otwierasz `START.md` i wybierasz zadanie. Agent musi mieć dostęp do odpowiednich plików.

### Przykład z salonu kominków

Chcesz zaprosić klientów na sobotnią prezentację. Co zrobi agent, jeśli znajdzie dwie różne godziny otwarcia?

![Strona podaje 9.00, profil 10.00. Agent pomija godzinę do czasu potwierdzenia i zgody na publikację.](docs/decyzja.svg)

Po wyjaśnieniu rozbieżności agent zapisuje źródło decyzji, zamyka konflikt i ponownie buduje pakiet. Teraz w zaproszeniu może napisać „W sobotę otwieramy o 10.00”.

## Mapa folderu

W przykładzie firma ma katalog `klienci/studio/`. Polecenie `capture` tworzy materiały źródłowe i bazę. Przy `build` wybierasz katalog wynikowy. Tutaj nazywa się `output/`.

![Mapa katalogu studio z materiałami źródłowymi, bazą company_brain.json oraz plikami w output](docs/folder.svg)

| Miejsce | Co tam znajdziesz |
|---|---|
| `capture/SUMMARY.md` | Podsumowanie tego, co program znalazł na stronie |
| `capture/pages/` i `capture/capture.json` | Tekst każdej pobranej podstrony i szczegóły pobierania |
| `assets/raw/` | Zdjęcia i możliwe warianty logo, jeśli program je pobrał |
| `company_brain.json` | **Główna baza firmy.** Tutaj agent aktualizuje dane i zapisuje decyzje |
| `output/` | Pakiet dla zespołu. Kolejna budowa może nadpisać ręczne poprawki w tym folderze |

### Od czego zacząć pracę

**Dla Ciebie** przygotowany jest `output/START.md`. Pokazuje, ile faktów można wykorzystać publicznie, co wymaga potwierdzenia i które pliki otworzyć. Jeśli chcesz zobaczyć markę, otwórz `output/brandbook.html` w przeglądarce.

**Agentowi** daj dostęp do folderu `output/` w prywatnym środowisku. Na początek wypróbuj takie polecenie.

> Przeczytaj AGENT_CONTEXT.md i approved_claims.json. Na podstawie CONTENT_PLAYBOOK.md zaproponuj trzy tematy postów. Wybierz jeden i napisz szkic. Podaj osobno źródła użytych faktów i zaznacz, czego brakuje. Niczego nie publikuj.

Jeśli chcesz zlecić pracę komuś spoza zespołu, udostępnij tylko niezbędne materiały. Pakiet może zawierać wewnętrzne notatki, pytania i pliki bez zgody na publikację.

<details>
<summary><strong>Pełna lista plików w output/ i ich zastosowanie</strong></summary>

| Zadanie | Pliki w katalogu wynikowym |
|---|---|
| Pierwsze kroki i stan danych | `START.md` |
| Wprowadzenie agenta w temat | `AGENT_CONTEXT.md` i `SYSTEM_PROMPT.md` |
| Sprawdzenie oferty, źródeł i braków | `COMPANY_BRAIN.md` i `company_brain.json` |
| Przygotowanie reklamy lub odpowiedzi chatbota | `approved_claims.json` z informacjami dopuszczonymi do publikacji w dniu budowy |
| Planowanie treści i analiza rynku | `CONTENT_PLAYBOOK.md` i `COMPETITORS.md` |
| Projektowanie strony | `brand_tokens.css` i `brand_tokens.json` z kolorami i fontami |
| Przygotowanie grafiki lub filmu | `creative_brief.md` oraz plansza `brand_guidelines.png` lub `brand_guidelines.svg` |
| Przegląd marki w przeglądarce | `brandbook.html` |
| Kontrola jakości i spis plików | `audit.json` i `manifest.json` |
| Kopia bazy z chwili budowy | `company_brain.json` |
| Kopie materiałów, jeśli baza zawiera pliki | `assets/` |

Standardowy pakiet zawiera 16 plików głównych. Opcja `--svg-only` pomija PNG. Przy ponownej budowie listę bieżących plików sprawdzisz w `manifest.json`.

</details>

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

W katalogu projektu uruchom przykład fikcyjnego studia. Po instalacji ten krok działa offline.

```bash
company-brain validate examples/demo.json
company-brain score examples/demo.json
company-brain build examples/demo.json --out output/demo
```

Zacznij od `output/demo/START.md`. Demo jest po angielsku. Dla baz z `meta.locale` ustawionym na `pl` przewodnik powstaje po polsku. Otwórz `output/demo/brandbook.html` w przeglądarce. Zobacz też `output/demo/AGENT_CONTEXT.md` i `output/demo/approved_claims.json`. Demo celowo zawiera braki. Wynik 37/100 i pusta lista informacji do publikacji pokazują, jak wygląda baza przed akceptacją.

<p align="center"><img src="docs/example-board.png" alt="Przykładowa plansza identyfikacji wizualnej fikcyjnego studia" width="65%"></p>

<p align="center"><img src="docs/example-board.png" alt="Plansza marki fikcyjnego studia" width="55%"></p>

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
python -m company_brain_builder.cli build examples/demo.json --out output/demo
```

Projekt rozwija **AI Evolution Polska**.
