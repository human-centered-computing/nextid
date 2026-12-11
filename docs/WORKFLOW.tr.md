# NextID · Kimlikten modül erişimine

[English](WORKFLOW.md) · [Türkçe](WORKFLOW.tr.md) · [Modül sayfası](../README.tr.md)

NextID ortak giriş sağlar. Onaylı yetkileri NextRole tanımlar; erişimi her modül kendi sınırında denetler. Giriş yapmak veya menüde görünmek rol vermez.

![İş akışı adımları ve durma koşulu](../assets/workflow.tr.svg)

## Algoritma

1. **İncelenmiş kimlik sürümünü hazırla.** Sabit Core kaydından derle veya incelenmiş imajı seç. Kuruma ait kimlik alanı ve sırları açık kaynak dışında tut.
2. **Doğru kurumda kimliği doğrula.** İlgili kimlik alanını kullan; oturumu kimlik servisi yönetir. Bilinmeyen alan, sağlıksız servis veya doğrulanamayan güven verisinde dur.
3. **Onaylı rol eşlemesini uygula.** Yalnız yetkili kurum, istemci ve NextRole eşlemelerini uygula. Başarılı giriş yetkinin kanıtı değildir.
4. **Hedef modülde erişimi denetle.** Modül oturumu veya kapsamlı belirteci ve işlemin kurum yetkisini doğrular. Gerektiğinde yetkisiz ve erişilemiyor durumlarını ayır.
5. **Oturumu sona erdir veya iptal et.** Yetkili oturum yaşam döngüsünü izle. Süresi bitmiş belirteci ve iptal edilmiş erişimi modül politikasıyla sına.

## Durma koşulları

Kimlik, hedef servis veya kimlik hizmeti doğrulanamazsa kapalı kal. Destek kanıtına hesap verisi, gerçek kimlik alanı kayıtları, kimlik bilgileri veya özel ayar kopyalama.

## Önerilen kabul kontrolleri

- Boş kurgusal kimlik alanında gerçek kullanıcı verisi bulunmasın.
- Giriş yapan ama modül rolü olmayan kurgusal kullanıcı reddedilsin.
- İsteğe bağlı modül durdurulduğunda kimlik servisi çalışmayı sürdürsün.

Bu dokümantasyon değişikliği yeni bir çalışma zamanı testi veya dağıtım kanıtı değildir.

## Kaynak ve kapsam

- İncelenen `main` commit’i: `91ee6ba51c6e3a7037f9c3f963b1abf30ce7cbef`.
- [Derleme ve pilot kapsamı](BUILD.md)
- [NextRole](https://github.com/human-centered-computing/nextrole)
