# 📝 Proje 1 Kapsamlı Başucu Kitabı (Cheatsheet): Finansal Veri Ambarı & SQL Analitiği

Bu belge, Proje 1 kapsamında geliştirdiğimiz veri tabanı şemasının, ileri düzey SQL sorgularının, veritabanı performans optimizasyonlarının, Python veri çekme (ETL) boru hattının ve temel finansal/teknik terimlerin satır satır analizini içeren Türkçe bir başvuru kılavuzudur.

---

## 🏛️ 1. Mimari Yapı ve Dosya Görev Tanımları

Projede oluşturduğumuz her klasör ve dosya, kurumsal bir veri mühendisliği mimarisinin temel taşlarını temsil eder:

| Dosya / Klasör | Konum | İşlevi | Teknik Gerekçesi / Önemi |
| :--- | :--- | :--- | :--- |
| **`docker-compose.yml`** | Proje Kökü | PostgreSQL + TimescaleDB veritabanı sunucusunun sanallaştırma yapılandırmasını içerir. | İşletim sistemine manuel kurulum bağımlılıklarını ortadan kaldırarak izole, taşınabilir ve tek komutla ayağa kalkan bir ortam sağlar. |
| **`requirements.txt`** | Proje Kökü | Projede kullanılan tüm Python kütüphanelerini listeler. | `pip install -r` komutuyla projenin bağımlılıklarının başka bilgisayarlarda da birebir aynı sürümlerle kurulmasını sağlar. |
| **`.env`** | Proje Kökü | Veritabanı şifresi ve portu gibi ortam değişkenlerini (environment variables) tutar. | Hassas verilerin kaynak kodun içine yazılmasını (hardcoding) önler. Güvenlik standardıdır. |
| **`.venv/`** | Proje Kökü | Projeye özel oluşturulmuş Python Sanal Ortamıdır. | Global Python kütüphaneleri ile proje kütüphanelerinin çakışmasını engeller. Projeye özel kütüphane havuzudur. |
| **`.pytest_cache/`** | Proje Kökü | Pytest test kütüphanesinin otomatik oluşturduğu önbellek klasörüdür. | Daha önce çalışan testlerin durumunu saklayarak bir sonraki test çalışmasında hız kazanılmasını sağlar. |
| **`sql/01_schema.sql`** | `sql/` | Boyut (dimension) ve Olgu (fact) tablolarının şemasını oluşturur. | Veritabanının iskeletidir. Veri bütünlüğünü ve kısıtlamalarını (constraints) belirler. |
| **`sql/02_indexes_and_tuning.sql`** | `sql/` | Veritabanı arama ve sıralama performansını artıran indeksleri tanımlar. | Disk okuma maliyetlerini (I/O) düşürerek milyonlarca satır arasındaki arama sorgularını mikro saniyelere indirir. |
| **`sql/03_stored_procedures.sql`** | `sql/` | Günlük getiri, volatilite ve korelasyon hesaplayan SQL fonksiyonlarını barındırır. | Compute (hesaplama) işlerini Python yerine veritabanı motoruna (in-database) yaptırarak ağ ve işlemci yükünü optimize eder. |
| **`src/db_connector.py`** | `src/` | Python ile PostgreSQL arasında güvenli bağlantı ve işlem (transaction) yönetimini sağlar. | SQL Injection saldırılarını önler, hata durumlarında `rollback` ile veri tutarlılığını korur. |
| **`src/data_loader.py`** | `src/` | Yahoo Finance ve FRED API'lerinden verileri çeken ve temizleyen ETL betiğidir. | Ham veriyi temizler, eksik satırları eler, tarihleri UTC zaman dilimine eşitler ve toplu yazar (`execute_batch`). |
| **`src/init_db.py`** | `src/` | Veritabanını otomatik oluşturan ve SQL betiklerini sırasıyla çalıştıran kurucudur. | Veritabanı kurulum adımlarını otomatize ederek insan hatasını sıfıra indirir. |
| **`tests/test_db.py`** | `tests/` | Veri tabanı bağlantısını, tablo yapılarını ve SQL fonksiyonlarını denetleyen QA (Kalite) kodudur. | Sistemin matematiksel ve yapısal olarak hatasız çalıştığını otomatik olarak test eder. |

---

## 📊 2. Veritabanı İlişkisel Şeması (Star Schema Mimarisi)

Veri ambarımızda **Yıldız Şeması (Star Schema)** mantığı kullanılmıştır. Bu tasarım, analitik sorgularda JOIN işlemlerini basitleştirir ve performansı artırır.

```
                      +-----------------------------+
                      |   dim_macro_indicators      |
                      | --------------------------- |
                      |  indicator_id (PK)          |
                      |  indicator_code (Unique)    |
                      |  name, source, frequency    |
                      +--------------+--------------+
                                     |
                                     | (1 to N İlişkisi)
                                     v
+-----------------------+     +------+--------------+     +-----------------------+
|      dim_assets       |     |   fact_macro_data   |     |   fact_asset_prices   |
| --------------------- |     | ------------------- |     | --------------------- |
|  asset_id (PK)        |---->|  timestamp (PK)     |<----|  timestamp (PK)       |
|  ticker (Unique)      | (1:N)|  indicator_id (PK)  |     |  asset_id (PK, FK)    |
|  name, sector, class  |     |  value              |     |  open, high, low      |
+-----------------------+     +---------------------+     |  close, adj_close, vol|
                                                          +-----------------------+
```

### Tablo Görevleri ve Detayları

1. **`dim_assets` (Varlık Boyut Tablosu):**
   * **Ne Yapar?** Takip ettiğimiz finansal varlıkların (hisse, altın, fon vb.) **sabit kimlik bilgilerini** saklar. (Örn: "AAPL" -> Apple Inc., Teknoloji Sektörü, Amerika Birleşik Devletleri).
   * **Ne İşe Yarar?** Analiz yaparken verileri sektöre (Teknoloji), varlık sınıfına (Hisse Senedi) veya ülkeye göre filtrelemek ve gruplamak için kullanılır.

2. **`fact_asset_prices` (Varlık Fiyatları Zaman Serisi Tablosu):**
   * **Ne Yapar?** `dim_assets` tablosundaki varlıkların **tarihsel, gün be gün değişen borsa fiyatlarını** (Açılış, En Yüksek, En Düşük, Kapanış, Hacim) depolar.
   * **Ne İşe Yarar?** Grafik çizdirmek, günlük getirileri hesaplamak, volatilite (risk) bulmak ve makine öğrenmesi modellerini eğitmek için kullanılan ana veri deposudur.

3. **`dim_macro_indicators` (Makro Gösterge Tanım Tablosu):**
   * **Ne Yapar?** Takip ettiğimiz makroekonomik göstergelerin (Enflasyon, Faiz Oranı, VIX Korku Endeksi) **sabit tanımlarını ve kaynak bilgilerini** tutar. (Örn: "VIXCLS" -> CBOE Volatility Index, Günlük, Kaynak: FRED).
   * **Ne İşe Yarar?** Ekonomik verileri isimlerine, kaynaklarına (FRED, ECB) veya açıklanma frekanslarına (Günlük, Aylık) göre kategorize etmek için kullanılır.

4. **`fact_macro_data` (Makro Ekonomik Değerler Tablosu):**
   * **Ne Yapar?** `dim_macro_indicators` tablosundaki göstergelerin **tarih tarih karşılık gelen sayısal değerlerini** depolar. (Örn: 17 Temmuz günü VIX endeksinin değeri 14.5'tir).
   * **Ne İşe Yarar?** Ülke ekonomisindeki gidişatı (faiz artışları, enflasyon yükselişi) izlemek ve bu değişimlerin hisse fiyatlarına etkisini ölçmek için kullanılır.

* **1 to N (Birden Çoğa İlişkisi):** Bir varlığın tanımı boyut tablosunda (dim) **yalnızca 1 kez** kayıtlıyken, bu varlığa ait geçmiş fiyatlar zaman serisi tablosunda (fact) gün be gün **binlerce kez (N kez)** yer alabilir. Tablolar birbirine `asset_id` ve `indicator_id` anahtarları ile bağlıdır.

---

## 📈 3. Finansal Terimler Sözlüğü

1. **Düzeltilmiş Kapanış Fiyatı (Adjusted Close Price):**
   * Hisse senedinin kapanış fiyatının, şirketlerin yaptığı **temettü (temettü dağıtımı)** veya **hisse bölünmesi (stock split)** gibi işlemlerden geriye dönük arındırılmış halidir. Yapay fiyat sıçramalarını engellediği için **finansal analizlerde sadece bu fiyat kullanılır**.
2. **Volatilite (Oynaklık / Risk):**
   * Bir varlığın fiyatının zaman içindeki dalgalanma sıklığı ve büyüklüğüdür. İstatistikte günlük getirilerin standart sapması (standard deviation) ile hesaplanır ve finans dünyasında **"Risk"** derecesini gösterir.
3. **VIX Korku Endeksi (CBOE Volatility Index):**
   * S&P 500 endeks opsiyonlarının fiyatlarına bakarak piyasanın önümüzdeki 30 güne dair oynaklık beklentisini ölçen endekstir. Piyasadaki panik durumunda yükselir, güvenli durumlarda düşer.
4. **Risksiz Getiri Oranı (10-Year Treasury Yield):**
   * Sıfır risk taşıyan bir yatırımın getirisidir. **10 Yıllık ABD Devlet Tahvili Faizi (DGS10)** risksiz getiri oranı kabul edilir ve finansal modellerde gelecekteki parayı bugüne indirgemek için iskonto oranı olarak kullanılır.
5. **Politika Faizi (Federal Funds Rate):**
   * ABD Merkez Bankası'nın (FED) bankaların kendi aralarındaki gecelik borçlanmalar için belirlediği faiz oranıdır. Yükseldiğinde borçlanma maliyeti artar ve borsa genellikle düşer; indirildiğinde ise riskli varlıklara para akar.
6. **CPI (Tüketici Fiyat Endeksi):**
   * Tüketicilerin satın aldığı sepetin fiyat değişimlerini ölçen temel **enflasyon** verisidir. Yüksek CPI, merkez bankalarını faiz artırmaya zorlar.
7. **Korelasyon (Correlation):**
   * İki varlığın (örn: Apple Hissesi ve VIX Endeksi) getirilerinin birbiriyle uyumunu gösteren istatistiksel ilişkidir. Pearson Katsayısı ile `-1` (zıt yönlü) ile `+1` (aynı yönlü) arasında hesaplanır.
8. **Zaman Dilimi ve Arbitraj İlişkisi:**
   * Farklı borsalardaki saat farkı temizlenip **UTC** dünya saatine eşitlenmezse, modeller geçmiş testlerde (backtesting) gerçekte var olmayan sahte risksiz kar fırsatları (arbitraj) görerek hatalı kararlar verir.

---

## 🧬 4. İleri Düzey SQL Sorguları ve Kod Analizleri

### A. Window Fonksiyonu (`LAG`) ile Günlük Getiri Hesabı
`v_asset_daily_returns` view'ı içinde kullanılan getiri hesaplama formülü ve SQL analizi:

$$\text{Günlük Getiri \%} = 100 \times \frac{\text{AdjClose}_t - \text{AdjClose}_{t-1}}{\text{AdjClose}_{t-1}}$$

```sql
LAG(adj_close) OVER (PARTITION BY asset_id ORDER BY timestamp) AS prev_adj_close
```
* **`LAG(adj_close)`**: Mevcut satırın bir önceki satırındaki `adj_close` değerini okur.
* **`PARTITION BY asset_id`**: Pencereyi her varlığa göre böler. Böylece Apple verisi bittiğinde Microsoft verisine geçerken, Microsoft'un ilk satırına Apple'ın son satır fiyatının gelmesini engeller.
* **`ORDER BY timestamp`**: Zaman serisinin kronolojik olarak sıralanmasını sağlar, böylece bir önceki günün verisine doğru şekilde ulaşırız.
* **`CASE WHEN` kontrolü**: `prev_adj_close` değerinin boş (`NULL`) veya sıfır olduğu durumlarda çalışarak sıfıra bölünme (`ZeroDivisionError`) hatasını engeller.

---

### B. ROWS BETWEEN ile Hareketli Ortalama (SMA) ve Volatilite Hesabı
`get_rolling_asset_metrics` fonksiyonu içinde, pencerenin fiziksel sınırlarını belirlemek için `ROWS BETWEEN` kullanılmıştır:

```sql
AVG(ar.adj_close) OVER (
    ORDER BY ar.timestamp 
    ROWS BETWEEN (p_window_days - 1) PRECEDING AND CURRENT ROW
) AS rolling_sma
```
* **`(p_window_days - 1) PRECEDING`**: Fonksiyona girilen gün değerinin (örn: 30 gün) 1 eksiği kadar (29 satır) geriye git.
* **`AND CURRENT ROW`**: Mevcut satıra kadar olan alanı pencere içine al.
* **`AVG(...)`**: Bu pencere içindeki 30 satırın ortalamasını alarak Basit Hareketli Ortalama'yı (SMA) hesaplar.
* **`STDDEV(...)`**: Aynı penceredeki günlük getirilerin standart sapmasını alarak **tarihsel volatiliteyi (riski)** hesaplar.

---

### C. Pearson Korelasyon Katsayısı Hesaplama (`corr`)
İki zaman serisinin (örn: Hisse Senedi Getirisi ile VIX Endeksi Getirisi) birbiriyle uyumunu veya zıtlığını veritabanı katmanında hesaplayan SQL fonksiyonu:

```sql
SELECT corr(ar.daily_return, mc.pct_change)::NUMERIC(8, 4)
FROM v_asset_daily_returns ar
JOIN v_macro_changes mc ON ar.timestamp = mc.timestamp
```
* **`corr(Y, X)`**: Pearson Korelasyon katsayısını hesaplar. Sonuç `-1.0` ile `1.0` arasında çıkar.
* **JOIN Koşulu (`ar.timestamp = mc.timestamp`)**: Tarihleri birbiriyle eşleştirerek aynı günkü piyasa getirisini ve makro değişimi yan yana getirir.

---

## 🐍 5. Python DB Bağlantısı ve ETL Boru Hattı Detayları

### A. psycopg2 Hata Yönetimi ve Transaction (İşlem) Kontrolü
`db_connector.py` içindeki güvenli bağlantı ve sorgu çalıştırma yapısı:

```python
def execute_query(self, query: str, params: tuple = None) -> list:
    conn = self.get_connection()
    with conn.cursor(cursor_factory=extras.DictCursor) as cur:
        try:
            cur.execute(query, params)
            results = cur.fetchall()
            conn.commit() # Sorun yoksa veritabanına kaydet
            return [dict(row) for row in results]
        except DatabaseError as e:
            conn.rollback() # Hata varsa tüm işlemleri iptal et ve geri al
            logger.error(f"Sorgu hatası: {e}")
            raise e
```
* **`extras.DictCursor`**: Normalde veritabanından gelen veriler tuple formatındadır (`(333.73, 2.14)`). Bu imleç (cursor) sayesinde verileri sütun isimleriyle eşleştirilmiş Python sözlüğü (`dict`) olarak alırız.
* **`conn.commit()` / `conn.rollback()`**: Yazma veya güncelleme işlemlerinde hata çıkarsa veritabanının yarım yamalak veri yazarak bozulmasını önler. Hata varsa tüm adımları sil baştan iptal eder (`rollback`).

---

### B. execute_batch ile Yüksek Performanslı Toplu Yazma
`data_loader.py` içindeki binlerce satırlık hisse verisini yazma yöntemi:

```python
extras.execute_batch(cur, upsert_query, records_to_insert, page_size=500)
```
* **Neden Önemli?** Eğer 2.500 satırlık veriyi klasik bir `for` döngüsüyle tek tek insert etseydik, Python veritabanına 2.500 kez ağ üzerinden istek gönderecekti. `execute_batch` ise verileri 500'erli paketler halinde toplu göndererek işlemi milisaniyelere indirir.

---

### C. FRED Makro Verisi Temizleme Adımları
`data_loader.py` içindeki FRED CSV temizleme aşamaları:

```python
df['value'] = df['value'].replace('.', np.nan) # Noktaları boş veri yap
df = df.dropna(subset=['value']) # Boş satırları sil
df['value'] = df['value'].astype(float) # Sayıya dönüştür
```
* **`np.nan` Dönüşümü**: Federal Reserve veritabanında (FRED) resmi tatillerde veya verinin açıklanmadığı günlerde değer sütununda sadece nokta `.` karakteri bulunur. Bu karakter sayıya çevrilemeyeceği için Pandas ile bunu boş veri (`NaN`) yaparız.
* **`dropna`**: Değeri olmayan bu boş günleri veritabanına kaydetmemek için veri setinden tamamen atarız.
* **`astype(float)`**: Nokta karakterlerinden temizlenen sütunu matematiksel işlemler için `float` tipine dönüştürürüz.

---

## 📈 6. Ulaşılan Sonuçlar ve Bulgular

Proje 1'i yerel veritabanında çalıştırdığımızda şu çıktılara ulaştık:
1. **Veritabanı Oluşturuldu:** Yerel PostgreSQL sunucunda `financial_db` adında izole bir veritabanı başarıyla kuruldu.
2. **Şema ve Fonksiyonlar Yüklendi:** Boyut ve olgu tabloları, B-Tree indeksler ve analitik SQL fonksiyonları içeriye aktarıldı.
3. **Piyasa Verileri Yüklendi:** Yahoo Finance üzerinden Apple, Microsoft, S&P 500 ve Altın varlıklarına ait **2.548** satırlık günlük fiyat serisi çekildi.
4. **Makro Göstergeler Yüklendi:** FRED üzerinden ABD 10 Yıllık Tahvil Faizleri, VIX Korku Endeksi, FED Faiz Oranı ve Enflasyon verilerine ait **1.349** satırlık veri çekilip temizlenerek yüklendi.
5. **Korelasyon Doğrulandı:** Apple hisse getirisi ile VIX korku endeksi arasındaki korelasyon hesaplandığında negatif bir ilişki bulundu. Bu durum, piyasada korku ve panik arttığında (VIX yükseldiğinde) hisse senedi fiyatlarının düştüğü finansal gerçeğini veritabanımız üzerinden matematiksel olarak kanıtladı.
6. **Kalite Testleri Geçti:** `test_db.py` içindeki tüm testler başarıyla geçerek yazılımımızın ve veri modellerimizin hatasız çalıştığını tescilledi.
