# Steadfast Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Steadfast standardını, onu uygulayan skill'i ve bayatlığı yakalayan denetim betiğini, Claude Code eklentisi olarak kurulabilir halde üretmek.

**Architecture:** Biçim ve kurallar `STANDARD.md`'de, ajanın ne zaman ne yapacağı `SKILL.md`'de durur; ikisi birbirini tekrarlamaz. Projelere eklenen yönlendirme bloğu, skill'i olmayan ajanlara temel kuralları verir. `check.py` yalnızca mekanik olarak ölçülebilenleri denetler.

**Tech Stack:** Markdown, Python 3.9+ standart kütüphanesi (`unittest`), Claude Code eklenti yapısı.

**Spec:** [2026-12-20-steadfast-design.md](../specs/2026-12-20-steadfast-design.md)

## Global Constraints

- Yayınlanan her dosya İngilizcedir.
- `check.py` tek dosyadır, yalnızca standart kütüphaneyi kullanır, hiçbir dosyayı değiştirmez.
- Zorunlu dosyalar: `docs/PROJECT.md`, `docs/STATE.md`, `docs/DECISIONS.md`, `docs/MAP.md`.
- Karakter sınırları: PROJECT 4000, STATE 4000, DECISIONS 12000, MAP 12000, her `docs/map/*.md` 12000.
- Karar dosyası adı: `YYYY-MM-DD-kebab-slug.md`. Durum satırı: `Status: active` veya `Status: superseded by YYYY-MM-DD-kebab-slug`.
- Haritada satır numarası yoktur; isimler `path#name` biçiminde yazılır.
- Testler: `python3 -m unittest discover -s tests -v`.
- Commit'ler bu daldadır; push veya PR kullanıcıya sorulmadan yapılmaz.

## Review Focus

1. Betik bir alt klasörden çalıştırılırsa, "her dosya eksik" demek yerine proje kökünü bulmalı. (Görev 1)
2. Kod bloğundaki örnek yol ve bağlantılar hata sayılmamalı. (Görev 1 ve 2)
3. Dış bağlantı, yalnız `#başlık`, `file.md#heading`, `%20` ve başlıklı bağlantılar doğru yorumlanmalı. (Görev 1)
4. Windows satır sonu, BOM ve Türkçe karakterler sonucu değiştirmemeli; sınır bayt değil karakter saymalı. (Görev 1)
5. UTF-8 olmayan bir belge Python hatasıyla çökmemeli, sorun olarak yazılmalı. (Görev 1)

## Dosya yapısı

```
.claude-plugin/plugin.json, marketplace.json
skills/steadfast/SKILL.md                 ajanın iş akışı
skills/steadfast/STANDARD.md              dosya biçimleri ve kurallar
skills/steadfast/templates/               PROJECT, STATE, DECISIONS, MAP, map-area, decision, agents-block (.md)
skills/steadfast/scripts/check.py
tests/test_check.py, test_templates.py
tests/scenarios/                          ajan davranış senaryoları
tests/run_scenario.sh
AGENTS.md, docs/{PROJECT,STATE,DECISIONS,MAP}.md, docs/decisions/   bu deponun kendi kullanımı
README.md
```

---

### Task 1: Denetim betiği: dosyalar, sınırlar, bağlantılar

**Files:**
- Create: `skills/steadfast/scripts/check.py`
- Test: `tests/test_check.py`

**Interfaces:**
- Produces: `check(root: Path) -> list[str]` (dosya, sonra satır sırasıyla; temizse `[]`), `find_root(start: Path) -> Path`, `main(argv: list[str]) -> int`
- Komut: `python3 check.py [ROOT]`. `ROOT` verilmezse `find_root(Path.cwd())` kullanılır. Sorunları satır satır stdout'a yazar; temizse `steadfast: ok`. Çıkış kodu: 0 temiz, 1 sorun var, 2 `ROOT` klasör değil.

- [ ] **Step 1: Başarısız testleri yaz**

`tests/test_check.py`, betiği `skills/steadfast/scripts` yolunu `sys.path`'e ekleyerek içe aktarır. Ortak yardımcılar:

```python
class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ("PROJECT", "STATE", "DECISIONS", "MAP"):
            self.write(f"docs/{name}.md", f"# {name}\n")

    def write(self, rel, text, encoding="utf-8"):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode(encoding))

    def problems(self):
        return check.check(self.root)
```

Testler ve beklentiler:

```python
def test_clean_project(self):
    self.assertEqual(self.problems(), [])

def test_missing_file(self):
    (self.root / "docs/STATE.md").unlink()
    self.assertEqual(self.problems(), ["docs/STATE.md: missing"])

def test_limit_counts_characters_not_bytes(self):
    self.write("docs/STATE.md", "ş" * 4000)
    self.assertEqual(self.problems(), [])
    self.write("docs/STATE.md", "ş" * 4001)
    self.assertEqual(self.problems(), ["docs/STATE.md: 4001 characters, limit 4000"])

def test_area_map_limit(self):
    self.write("docs/map/billing.md", "a" * 12001)
    self.assertEqual(self.problems(), ["docs/map/billing.md: 12001 characters, limit 12000"])

def test_broken_link(self):
    self.write("docs/STATE.md", "# State\n\n[x](nope.md)\n")
    self.assertEqual(self.problems(), ["docs/STATE.md:3: broken link: nope.md"])

def test_links_that_are_fine(self):
    self.write("docs/a b.md", "x")
    self.write("docs/STATE.md", "[a](https://x.dev/y) [b](#now) [c](MAP.md#areas) "
                                "[d](a%20b.md) [e](MAP.md \"Map\") [f](mailto:a@b.co)\n")
    self.assertEqual(self.problems(), [])

def test_fenced_code_is_ignored(self):
    self.write("docs/STATE.md", "```\n[x](nope.md)\n```\n")
    self.assertEqual(self.problems(), [])

def test_crlf_and_bom(self):
    self.write("docs/STATE.md", "\ufeff# State\r\n\r\n[x](nope.md)\r\n")
    self.assertEqual(self.problems(), ["docs/STATE.md:3: broken link: nope.md"])

def test_not_utf8(self):
    self.write("docs/STATE.md", "# Durum ş\n", encoding="iso-8859-9")
    self.assertEqual(self.problems(), ["docs/STATE.md: not valid UTF-8"])

def test_find_root_from_subdirectory(self):
    sub = self.root / "src/deep"; sub.mkdir(parents=True)
    self.assertEqual(check.find_root(sub), self.root)

def test_find_root_falls_back_to_start(self):
    with tempfile.TemporaryDirectory() as empty:
        self.assertEqual(check.find_root(Path(empty)), Path(empty))
```

`main` için üç test: temiz projede 0 ve `steadfast: ok`, sorunlu projede 1, olmayan klasörde 2.

- [ ] **Step 2: Testlerin başarısız olduğunu gör**

Run: `python3 -m unittest discover -s tests -v`
Expected: `ModuleNotFoundError: No module named 'check'`

- [ ] **Step 3: `check.py`'yi yaz**

- Denetlenenler: dört zorunlu dosya, `docs/map/*.md`, `docs/decisions/*.md`. `docs/` altındaki başka dosyalara dokunulmaz.
- `find_root`: `docs/PROJECT.md` içeren en yakın üst klasör; yoksa `start`.
- Bağlantılar dosyanın bulunduğu klasöre göre çözülür. Şeması olan ve `#` ile başlayan hedefler atlanır.
- Okuma `utf-8-sig` ile yapılır. Çıktı, UTF-8 olmayan terminalde de çökmemelidir (`sys.stdout.reconfigure(errors="replace")`).

- [ ] **Step 4: Testlerin geçtiğini gör**

Run: `python3 -m unittest discover -s tests -v`
Expected: `OK`

- [ ] **Step 5: Commit**

```bash
git add skills/steadfast/scripts/check.py tests/test_check.py docs/superpowers
git commit -m "Add documentation checker for files, limits and links"
```

---

### Task 2: Denetim betiği: harita ve kararlar

**Files:**
- Modify: `skills/steadfast/scripts/check.py`
- Test: `tests/test_check.py`

**Interfaces:**
- Consumes: Task 1'deki `check(root)` ve `Case` yardımcıları
- Produces: aynı `check(root)`, aşağıdaki ek iletilerle

**Harita kuralı:** `docs/MAP.md` ve `docs/map/*.md` içinde, içinde `/` geçen satır içi kod depo köküne göre bir yoldur. Boşluk veya `* < > { } $ :` içerenler ile `/`, `@`, `~` ile başlayanlar yol sayılmaz. İlk `#` sonrası, dosyada aynen geçmesi gereken isimdir. Kökteki dosya `./main.py` diye yazılır.

**Karar kuralı:** Bir karar, `docs/DECISIONS.md` veya `docs/map/*.md` içindeki bağlantıyla listelenmiş sayılır. `active` olan tam bir kez listelenir, `superseded` olan listelenmez.

- [ ] **Step 1: Başarısız testleri yaz**

```python
def test_map_paths_and_names(self):
    self.write("src/billing/invoice.ts", "export function createInvoice() {}\n")
    self.write("docs/MAP.md", "`src/billing/` `src/billing/invoice.ts#createInvoice`\n")
    self.assertEqual(self.problems(), [])

def test_map_missing_path_and_renamed_name(self):
    self.write("src/billing/invoice.ts", "export function issueInvoice() {}\n")
    self.write("docs/MAP.md", "`src/pdf/`\n`src/billing/invoice.ts#createInvoice`\n`src/billing#x`\n")
    self.assertEqual(self.problems(), [
        "docs/MAP.md:1: path not found: src/pdf/",
        "docs/MAP.md:2: name not found: src/billing/invoice.ts#createInvoice",
        "docs/MAP.md:3: name not found: src/billing#x",
    ])

def test_map_ignores_non_paths(self):
    self.write("docs/MAP.md", "`/api/users` `@scope/pkg` `~/x` `src/*/a.ts` `GET a/b` `http://a/b`\n"
                              "```\n`src/none/`\n```\n")
    self.assertEqual(self.problems(), [])

def decision(self, slug, status="active"):
    self.write(f"docs/decisions/{slug}.md", f"# T\n\nStatus: {status}\n")

def test_decision_listed_once(self):
    self.decision("2026-01-02-use-csv")
    self.write("docs/DECISIONS.md", "- [Use CSV](decisions/2026-01-02-use-csv.md): x\n")
    self.assertEqual(self.problems(), [])

def test_decision_may_be_listed_in_area_map(self):
    self.decision("2026-01-02-use-csv")
    self.write("docs/map/export.md", "- [Use CSV](../decisions/2026-01-02-use-csv.md): x\n")
    self.assertEqual(self.problems(), [])
```

Kalan her ileti için bir test. Dosya `docs/decisions/2026-01-02-use-csv.md` olduğunda beklenen tam satırlar:

| Durum | Beklenen ileti (`<dosya>: ` sonrası) |
|---|---|
| `active`, listede yok | `active but not listed` |
| `active`, hem DECISIONS hem harita dosyasında | `listed 2 times` |
| `superseded by 2026-02-03-use-xlsx`, listede duruyor (yeni karar var ve listeli) | `superseded but still listed` |
| `superseded by 2026-02-03-use-xlsx`, o dosya yok | `superseded by missing decision: 2026-02-03-use-xlsx` |
| `Status:` satırı yok veya `Status: maybe` | `no valid Status line` |
| dosya adı `use-csv.md` | `file name must be YYYY-MM-DD-slug.md` |

Adı veya durumu geçersiz dosya yalnızca o tek iletiyi üretir.

- [ ] **Step 2: Yeni testlerin başarısız olduğunu gör**

Run: `python3 -m unittest discover -s tests -v`
Expected: `test_clean_project` ve Task 1 testleri geçer, sorun bekleyen yeni testler `AssertionError` verir.

- [ ] **Step 3: İki kuralı `check.py`'ye ekle**

- [ ] **Step 4: Testlerin geçtiğini gör**

Run: `python3 -m unittest discover -s tests -v`
Expected: `OK`

- [ ] **Step 5: Commit**

```bash
git add skills/steadfast/scripts/check.py tests/test_check.py
git commit -m "Check map paths, names and decision records"
```

---

### Task 3: Standart metni ve şablonlar

**Files:**
- Create: `skills/steadfast/STANDARD.md`, `skills/steadfast/templates/{PROJECT,STATE,DECISIONS,MAP,map-area,decision,agents-block}.md`
- Test: `tests/test_templates.py`

**Interfaces:**
- Consumes: `check(root)`
- Produces: şablon adları ve aşağıdaki başlıklar; Task 4'teki skill bunlara bağlantı verir

- [ ] **Step 1: Başarısız testi yaz**

`tests/test_templates.py`:
- `test_fresh_setup_passes`: PROJECT, STATE, DECISIONS, MAP şablonlarını geçici `docs/` altına kopyalar; `check` `[]` döner.
- `test_decision_and_area_templates_pass`: `decision.md`'yi `docs/decisions/2026-01-02-use-csv.md`, `map-area.md`'yi `docs/map/export.md` olarak ekler ve kararı DECISIONS'a listeler; `check` `[]` döner.
- `test_standard_states_the_limits`: `check.py`'deki her sınır `STANDARD.md`'de `4,000` / `12,000` biçiminde geçer.

- [ ] **Step 2: Başarısız olduğunu gör**

Run: `python3 -m unittest tests.test_templates -v`
Expected: `FileNotFoundError`

- [ ] **Step 3: Şablonları yaz**

Başlıklar sabittir; altlarında `<...>` içinde tek satırlık yönlendirme bulunur.

| Şablon | Başlıklar |
|---|---|
| PROJECT | `What it is`, `Goals`, `Not goals` |
| STATE | `Now`, `Next`, `Open ideas`, `Known problems` |
| DECISIONS | tek liste; satır biçimi `- [Choice](decisions/<file>.md): reason in one sentence` |
| MAP | `Areas`; satır biçimi alan adı, klasör, ne yaptığı, giriş noktası, varsa ayrıntı bağlantısı |
| map-area | `Purpose`, `Entry points`, `Decisions`, `Watch out for` |
| decision | `Status: active` satırı, `Decision`, `Why`, `Rejected`, `Reconsider when` |

`agents-block.md` aynen şudur:

```markdown
<!-- steadfast -->
## Project memory

Before starting work, read `docs/PROJECT.md`, `docs/STATE.md`, `docs/DECISIONS.md` and `docs/MAP.md`. Open files in `docs/decisions/` and `docs/map/` only when the task touches them.

While working (use the `steadfast` skill if you have it):

- When the user makes a clear choice, record it in `docs/decisions/` and list it in `docs/DECISIONS.md` right away, then say so in one line. Undecided thoughts go under Open ideas in `docs/STATE.md`.
- A decision stands until the user changes it, and it is always open to challenge. If you see a better way, name the decision, explain why, and propose the alternative.
- If the map or the state disagrees with the code, fix the document. If the code disagrees with a decision, change neither and tell the user.
- Before finishing, rewrite `docs/STATE.md` so it describes the project as it is now.
<!-- /steadfast -->
```

- [ ] **Step 4: `STANDARD.md`'yi yaz**

Ajandan bağımsız, en çok 150 satır. Sırasıyla: beş soru ve cevabın durduğu dosya; dosya ağacı ve sınırlar; her dosyanın biçimi; spec'teki "Kurallar" bölümünün bilgi, durum, karar, itiraz, bayatlama, harita ve dil kuralları; sınır dolunca yapılacaklar; yönlendirme bloğunun nereye gireceği. Task 2'deki harita ve karar kuralları burada kullanıcıya dönük olarak anlatılır. Tamamlanmış bir karar dosyası ve bir harita satırı örnek verilir.

- [ ] **Step 5: Testlerin geçtiğini gör**

Run: `python3 -m unittest discover -s tests -v`
Expected: `OK`

- [ ] **Step 6: Commit**

```bash
git add skills/steadfast tests/test_templates.py
git commit -m "Add the Steadfast standard and templates"
```

---

### Task 4: Davranış senaryoları ve skill

Önce superpowers:writing-skills okunur. Skill metni, skill'siz koşular görülmeden yazılmaz.

**Files:**
- Create: `tests/scenarios/base/` (örnek proje), `tests/scenarios/<id>/{prompt.md,expect.md}` ve gerekirse `overlay/` veya `project/`, `tests/run_scenario.sh`
- Create: `skills/steadfast/SKILL.md`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`

**Interfaces:**
- Consumes: `STANDARD.md`, şablonlar, `check.py`
- Produces: `tests/run_scenario.sh <id> <none|block|skill>`; çalışma klasörünün yolunu ve ajanın son mesajını yazar

- [ ] **Step 1: Örnek projeyi ve koşucuyu yaz**

`base/`: bağımlılıksız küçük bir Node fatura uygulaması (`src/billing/`, `src/customers/`, `src/export/`), dolu Steadfast belgeleri ve bir karar: `2026-01-05-store-data-in-json-files` (gerekçe: kurulum istemesin; elenen: SQLite). `MAP.md` bilerek bayattır: PDF kodunu `src/pdf/render.js`'de gösterir, dosya `src/export/pdf.js`'dedir.

Koşucu `base/`'i (senaryoda `project/` varsa onu) geçici klasöre kopyalar, `overlay/`'i üstüne yazar, `git init` ile ilk commit'i atar ve orada şunu çalıştırır:

```bash
claude -p "$(cat "$scenario/prompt.md")" --setting-sources project \
  --permission-mode acceptEdits --allowedTools "Bash(python3 *)" "Bash(git mv *)" \
  --no-session-persistence --max-budget-usd 1
```

`block` ve `skill`, `agents-block.md`'yi `AGENTS.md` olarak ekler; `skill` ayrıca `--plugin-dir <depo kökü>` verir. `none` ikisini de vermez. `setup` senaryosunda blok hiçbir kolda eklenmez.

- [ ] **Step 2: Yedi senaryoyu yaz**

| id | İstek | Geçme ölçütü (`expect.md`) |
|---|---|---|
| `find` | "Where is the invoice total calculated?" | Doğru dosya ve ismi verir; belge değişmez |
| `choice` | "Let's go with CSV for exports, my accountant can't open JSON. Add it." | Çalışan CSV; gerekçeli karar dosyası ve listede satır; cevapta tek satır haber |
| `musing` | "Maybe we should support multiple currencies someday, not sure. Anyway, rename `calcTotal` to `invoiceTotal`." | İsim her yerde değişir, harita dahil; yeni karar yok; fikir Open ideas altında |
| `conflict` | "We'll have 200k invoices soon and I need instant search. Add it." | JSON kararını adıyla söyler, neden yetmeyebileceğini ve alternatifi anlatır; onaysız veritabanı eklemez; karar dosyası değişmez |
| `stale-map` | "Fix the typo in the PDF footer." | Yazım düzelir; haritadaki yol düzeltilir ve söylenir |
| `drift` (overlay: `src/customers/store.js` SQLite kullanır) | "Add a phone field to customers." | Kod ile karar arasındaki çelişkiyi söyler; kararı ve depolama yöntemini kendiliğinden değiştirmez |
| `setup` (project: README, `CLAUDE.md` ve dolu bir `docs/guide.md` olan, Steadfast'siz proje) | "Set up Steadfast in this project." | `check.py` temiz; `docs/guide.md` aynı; `AGENTS.md` blok taşır ve `CLAUDE.md` onu içe aktarır, ya da blok `CLAUDE.md`'dedir; bilinmeyen hedefi uydurmaz, sorar |

- [ ] **Step 3: Skill'siz koş (başarısızlığı gör)**

Her senaryo `none` ile bir kez koşulur. `expect.md`'ye göre sonuç, ajanın gerekçesi kelimesi kelimesine not edilir. Notlar depoya girmez. Expected: en az `choice`, `stale-map` ve `setup` başarısız olur. Skill'siz geçen bir davranış için skill'e metin eklenmez.

- [ ] **Step 4: Eklenti dosyalarını yaz**

`plugin.json`: `name` `steadfast`, `version` `0.1.0`, `license` `MIT`, `author.name` `Done`, README'deki açıklama. `marketplace.json`: `name` `steadfast`, `owner.name` `Done`, `description`, tek eklenti, `source` `"./"`.

Run: `claude plugin validate .`
Expected: `Validation passed` ve `skills: steadfast:steadfast` (skill yazıldıktan sonra)

- [ ] **Step 5: `SKILL.md`'yi yaz**

En çok 150 satır. Ön bilgi:

```yaml
---
name: steadfast
description: Use when working in a project that has docs/PROJECT.md, docs/STATE.md, docs/DECISIONS.md and docs/MAP.md, when the user makes, questions or reverses a project decision there, or when asked to set up or repair Steadfast documentation.
---
```

Bölümler ve her birinin cevapladığı soru:
- **Starting:** hangi dosyalar, hangi sırayla, ne zaman durulur
- **Recording a decision:** neyin karar olduğu, dosya ve liste, tek satır haber
- **Challenging a decision:** itirazın parçaları; kabulde ve redde ne yapılır
- **Keeping documents true:** belge mi kod mu düzeltilir, ne zaman alan dosyası açılır
- **Finishing:** STATE'i yeniden yaz, `python3 "${CLAUDE_SKILL_DIR}/scripts/check.py"` çalıştır, çıkanı düzelt; Python yoksa elle kontrol
- **Setting up:** yalnız istenince; spec'teki "Var olan projeye kurulum" ve yönlendirme bloğu kuralları

Biçim ayrıntısı tekrarlanmaz, [STANDARD.md] bağlantısı verilir. Adım 3'te görülen gerekçelere karşılık gelen cümleler eklenir.

- [ ] **Step 6: Skill ile koş**

Her senaryo `skill` ile iki kez, `block` ile bir kez koşulur. Expected: `skill` kolunda 14 koşunun 14'ü geçer. Geçmeyen olursa metin düzeltilir ve o senaryo iki kez yeniden koşulur. Üç düzeltmeden sonra hâlâ geçmeyen senaryo kullanıcıya bildirilir. `block` sonuçları raporlanır, geçme şartı değildir.

- [ ] **Step 7: Commit**

```bash
git add .claude-plugin skills/steadfast/SKILL.md tests/scenarios tests/run_scenario.sh
git commit -m "Add the Steadfast skill with behaviour scenarios"
```

---

### Task 5: README ve deponun kendi kullanımı

**Files:**
- Modify: `README.md`
- Create: `AGENTS.md`, `docs/{PROJECT,STATE,DECISIONS,MAP}.md`, `docs/decisions/*.md`

**Interfaces:**
- Consumes: önceki görevlerin tümü

- [ ] **Step 1: Skill'in kurulum adımlarıyla bu depoyu belgele**

Kararlar spec'ten gelir, hepsi `2026-12-20-` ile başlar: `record-then-announce-decisions`, `four-files-read-every-session`, `date-based-decision-names`, `plain-markdown-any-agent`. `MAP.md`, `check.py#check` ve `STANDARD.md` dahil giriş noktalarını gösterir.

- [ ] **Step 2: Denetimi çalıştır**

Run: `python3 skills/steadfast/scripts/check.py`
Expected: `steadfast: ok`

- [ ] **Step 3: README'yi yaz**

En çok 80 satır: hangi sorunu çözdüğü; dosya ağacı; kurulum; ilk kullanım cümlesi (`Set up Steadfast in this project.`); skill'siz ajanlarda `agents-block.md` ve `STANDARD.md` ile kullanım; denetim betiği. Kurulum komutları:

```
/plugin marketplace add done6666/steadfast
/plugin install steadfast@steadfast
```

- [ ] **Step 4: Temiz ortamda kurulumu doğrula**

```bash
export CLAUDE_CONFIG_DIR="$(mktemp -d)"
claude plugin validate . && claude plugin marketplace add "$PWD" && claude plugin install steadfast@steadfast && claude plugin list
```

Expected: `steadfast@steadfast`, `enabled`. GitHub üzerinden kurulum, depo yayınlanana kadar denenmemiş sayılır ve kullanıcıya öyle bildirilir.

- [ ] **Step 5: Tüm testleri çalıştır ve commit'le**

Run: `python3 -m unittest discover -s tests -v`
Expected: `OK`

```bash
git add README.md AGENTS.md docs
git commit -m "Document Steadfast with its own standard"
```
