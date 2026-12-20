2026-12-21: opencode test aracı güvenli biçimde yalıtılamadığı için bırakıldı ve geri alındı; durum için docs/STATE.md.

# Steadfast'i opencode için olgunlaştırma: kısa tasarım

Durum: 2026-12-20'de sohbette onaylandı. Kullanıcı modeli seçti: OpenCode Go üzerinden DeepSeek v4.1 flash (`opencode-go/deepseek-v4.1-flash`).

## Amaç

Steadfast'i opencode'da Claude Code'daki kadar güvenilir kullanmak. Kullanıcının asıl modeli DeepSeek v4.1 flash; skill şimdiye kadar yalnızca Sonnet ile denendi.

**Kapsam dışı:** ayrı bir opencode eklentisi ya da npm paketi.

**Başarısızlık sayılacak durumlar:** opencode için Claude Code'dan ayrı ikinci bir skill metni; Claude Code'daki davranışın bozulması.

## Bulgular (opencode 2.5.1, belgeler ve deneme)

- opencode `AGENTS.md`'yi okur; bir klasörde `AGENTS.md` yoksa `CLAUDE.md`'yi okur. Steadfast'in kurulum kuralı iki araçta da okunan dosyaya yazar.
- Proje dışındaki dosyaları okumak varsayılan olarak serbesttir.
- `~/.config/opencode/skills/` altına klonlanan depodaki skill bulunur (denendi).
- Claude Code eklentisinin skill'i kurduğu klasörü opencode taramaz.
- Skill, denetim betiğini `${CLAUDE_SKILL_DIR}` ile çağırıyor. Bu Claude Code'a özgü; opencode'da çalışmaz.

## Yaklaşımlar

| Seçenek | Artısı | Eksisi |
|---|---|---|
| **Tek ortak skill, opencode için depoyu skills klasörüne klonlama (seçildi)** | Tek metin, güncelleme `git pull` | Kullanıcı bir komut çalıştırır |
| Ayarın `skills` dizisine yol ekletmek | Depo istenen yerde durur | Kullanıcı JSON düzenler |
| opencode eklentisi veya npm paketi | Tek komutla kurulum | Bakımı artar, opencode'un skill desteği zaten yetiyor |

## Tasarım

- **Skill araçtan bağımsız olur:** betik "bu skill'in klasöründeki `scripts/check.py`" diye anılır. Değişken kullanılmaz.
- **DeepSeek'e göre ayar:** Senaryolar opencode'da DeepSeek ile koşulur. İfade yalnızca gözlenen bir başarısızlık için değişir. Değişen metin Claude Code'da yeniden denenir.
- **Test aracı:** Senaryo koşucusu opencode'u da çalıştırır. Kullanıcının opencode ayarlarına ve skill'lerine dokunmaz, onlardan etkilenmez.
- **Belgeler:**
  - README'ye "opencode'a kurulum" bölümü eklenir.
  - STANDARD.md'ye opencode'un hangi dosyayı okuduğu tek cümleyle yazılır.
  - Deponun kendi `docs/` dosyaları güncellenir; opencode desteği karar olarak kaydedilir.
- **Kanıt:** Test edilen sürüm ve model README'de ve `STATE.md`'de adıyla yazılır.
