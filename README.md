1. Proje Amacı:
    Günlük hayatta birden fazla sensör vardır . Her sensörün sınırları ve topladığı veriler farklıdır .
    Her sensör için yeniden analiz uygulaması yapmak zahmetli ve zaman kaybıdır.
    Bu proje ise bu sorunu ortadan kaldırmak için yapılmıştır.
    Sadece tek bir config dosyası ile aldığınız veri türlerini ve bunların sınırlarını yazarak kontrol etme imkanı sunar.
    Aynı zamanda ölçüm yapılan zaman aralığında sensörlerin verdiği ort. değer - max değer - min değer gibi verileri tek bir rapor altında görmeyi sağlayarak analizi kolaylaştırır.
    Bozuk verileri ise tarih ve saat damgası ile başka bir dosyada yer alır böylece bozuk veya geçersiz verinin neden geldiğinin anlaşılması kolaylaştırılır.
2. Proje Yapısı:
    proje altında :
    telemetry_doctor/
        ├── config/sensors.json
        ├── data/            # ham ve bozuk örnek loglar
        ├── reports/         # üretilen txt raporlar
        ├── src/telemetry_doctor/
        │   ├── models.py        # dataclass'lar
        │   ├── config_loader.py # JSON -> SensorSpec
        │   ├── rules.py         # kural fonksiyonları + RULES kaydı
        │   ├── validator.py     # kuralları uygulayan motor
        │   ├── cleaner.py       # temizleme / düzeltme stratejileri
        │   ├── stats.py         # sensör istatistikleri
        │   ├── report.py        # txt rapor yazıcı
        │   ├── generator.py     # bozuk veri üretici
        │   └── main.py          # CLI
        └── tests/