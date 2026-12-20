# Steadfast: tasarım

Durum: yaklaşım ve tasarım 2026-12-20'de sohbette onaylandı. **[Ek]** işaretli maddeler belge yazılırken eklendi, sohbette konuşulmadı.

## Amaç

Yeni bir oturuma giren ajan beş şeyi hemen bilmeli: projenin ne olduğu, hedef, alınan kararlar, mevcut durum ve kodda nereye bakacağı. Bu bilgi, baştan net planı olmayan ve tek geliştiriciyle 2M+ satıra büyüyebilen projelerde bile şişmemeli ve bayatlamamalı.

**Hedefler**
- Proje türünden ve ajandan bağımsız, düz Markdown bir standart.
- Standardı uygulayan bir skill; önce Claude Code'da denenir.
- Kararlar sessizce bozulmaz, ama ajan onlara açıkça itiraz edebilir.

**Kapsam dışı:** ekip süreçleri, API referansı veya kullanıcı kılavuzu üretimi, otomatik kod özeti, görev takip sistemi.

**Başarısızlık sayılacak durumlar:** belgelerin koddan daha çok bakım istemesi, her konuşmanın karar diye kaydedilmesi, ajanın kararları gerekçe gösterip öneri yapmayı bırakması.

## Yaklaşımlar

Sohbette asıl seçim, bir şeyin ne zaman karar sayılacağıydı:

| Seçenek | Artısı | Eksisi |
|---|---|---|
| **A. Ajan yazar, haber verir (seçildi)** | Akış bölünmez | Arada bir düzeltme gerekebilir |
| B. Ajan önce sorar | Kayıt daha temiz | Sık onay ister |

Yapı için elenen seçenekler:
- **Tek büyük dosya:** küçük projede en basiti, ama büyüyünce her oturumda tamamı okunur.
- **Yalnızca kodun yanında duran belgeler:** iyi ölçeklenir, ama projenin bütününü anlatan tek bir yer kalmaz.

## Dosyalar

```
AGENTS.md veya CLAUDE.md   yönlendirme bloğu
docs/PROJECT.md            ne olduğu, hedefler, hedef olmayanlar
docs/STATE.md              şu an, sıradaki adım, açık fikirler
docs/DECISIONS.md          geçerli kararlar, birer satır
docs/decisions/            karar başına bir dosya: karar, gerekçe, elenen seçenekler
docs/MAP.md                alanlar ve giriş noktaları
docs/map/                  büyüyen alanların ayrıntısı
```

İlk dört `docs/*.md` dosyası zorunludur ve her oturumda okunur. Klasörler gerektiğinde oluşur, yalnızca iş o alana değince okunur.

**Yönlendirme bloğu.** Claude Code, `CLAUDE.md` varken `AGENTS.md`'yi okumaz (resmî belgeden doğrulandı, 2026-12-20). Bu yüzden:
- İkisi de yoksa `AGENTS.md` oluşturulur.
- Yalnızca biri varsa blok ona eklenir.
- İkisi de varsa blok `AGENTS.md`'ye girer. `CLAUDE.md` onu içe aktarmıyorsa başına `@AGENTS.md` eklenir.

Blok, temel kuralları da taşır. Skill'i olmayan bir ajan da standarda uyabilir.

**Boyut sınırları [Ek].** Satır değil karakter sayılır, çünkü tek satır istediği kadar uzayabilir. Toplam, her oturumda en fazla 32.000 karakterdir.

| Dosya | En çok karakter |
|---|---|
| `PROJECT.md` | 4.000 |
| `STATE.md` | 4.000 |
| `DECISIONS.md` | 12.000 |
| `MAP.md` ve her `map/*.md` | 12.000 |

**Sınır dolunca [Ek].** Harita ayrıntısı `map/<alan>.md`'ye iner. Tek bir alanı ilgilendiren karar satırları da `DECISIONS.md`'den o alanın dosyasına taşınır. Bir karar satırı her zaman tek yerde durur.

## Kurallar

**Her bilgi tek yerde durur.** Koda bakınca kolayca görülen şey yazılmaz.

**Durum.** `STATE.md`'ye ekleme yapılmaz, üzerine yazılır. Biten iş silinir; geçmiş git'tedir.

**Karar.**
- Kullanıcı net bir seçim yaptığında veya bir öneriyi kabul ettiğinde ajan hemen kaydeder ve tek satırla haber verir.
- "Belki", "acaba" gibi düşünceler karar değildir, `STATE.md`'de açık fikir olur.
- **[Ek]** Yalnızca gelecekte başka türlü yapılabilecek ve geri dönmesi iş çıkaracak seçimler kaydedilir. Ajanın kendi verdiği uygulama ayrıntıları karar sayılmaz; önemliyse kullanıcıya sorulur.
- **[Ek]** Dosya adı `YYYY-MM-DD-kisa-ad.md` olur. Sıra numarası, paralel dallarda çakışacağı için kullanılmaz.

**İtiraz.**
- Yeni bir fikir bir kararla çelişiyorsa ajan kararı adıyla söyler, neden daha iyi bir yol gördüğünü ve bedelini anlatır, alternatif önerir.
- Kullanıcı kabul edene kadar eski karar geçerlidir.
- Kabul edilirse yeni karar dosyası açılır. Eskisinin durumu `superseded by <yeni>` olur, satırı listeden çıkar, dosyası gerekçesiyle kalır.

**Bayatlama.**
- Harita veya durum kodla çelişirse ajan belgeyi hemen düzeltir.
- Kod bir *kararla* çelişirse hiçbirini sessizce değiştirmez, kullanıcıya söyler.

**Harita.** Satır numarası yazılmaz. Klasör, dosya ve aranabilir isim yazılır: `src/billing/invoice.ts#createInvoice`.

**Var olan projeye kurulum.** Ajan README, paket dosyaları ve klasör yapısından taslak çıkarır; yalnızca bulamadığını, özellikle hedefi, sorar. Harita önce üst düzeyde kalır, alanlar iş değdikçe derinleşir. Var olan belgelerin üzerine yazılmaz. Skill, kullanıcı istemeden bir projeye kurulmaz.

**Dil.** Belgeler projenin kullandığı dilde yazılır. Dosya adları ve `Status:` satırı sabittir.

## Denetim betiği

Tek dosyalık Python 3 betiği; ek paket istemez. Her sorunu bir satır olarak yazar. Yakaladıkları:
- eksik zorunlu dosya
- boyut sınırını aşan dosya
- kırık bağlantı
- haritadaki kırık yol
- **[Ek]** dosyada artık geçmeyen isim (`yol#isim`)
- **[Ek]** karar dosyaları ile karar listesi arasındaki uyumsuzluk

Betik hiçbir dosyayı değiştirmez. Bir bilginin anlamca doğru olup olmadığını ölçemez; o iş ajandadır. Python yoksa ajan aynı kontrolleri elle yapar.

## Dağıtım

Bu depo hem Claude Code eklentisi hem de pazar yeridir (`source: "./"`; 2.1.353 sürümünde ayrı bir yapılandırmayla kurularak denendi). Yayınlanan dosyalar İngilizcedir. Standart ve skill bu deponun kendisinde de kullanılır.

## Başarı ölçütü

Skill'i ilk kez gören ajanlar, örnek projelerde şu davranışları gösterir: yeni oturumda doğru yeri bulmak, net seçimi kaydetmek, yarım fikri kaydetmemek, çelişkiyi söyleyip alternatif önermek, bayat haritayı düzeltmek. Denetim betiğinin testleri geçer.

## Uygulayana kalan

Skill metninin tam ifadesi, şablonlardaki yardımcı cümleler, betiğin iç yapısı.
