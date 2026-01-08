## CPU Zamanlama Algoritmaları Projesi
Bu proje, Python kullanarak 6 farklı CPU zamanlama algoritmasını simüle eder ve performanslarını karşılaştırır.

### Uygulanan Algoritmalar
- FCFS (First Come First Served)
- SJF (Shortest Job First - Non-Preemptive)
- PJF (Priority Job First - Non-Preemptive)
- RR (Round Robin)
- Preemptive SJF (Shortest Remaining Time First)
- Preemptive PJF

### Kurulum ve Kullanım
1. Kodu Bilgisayarınıza İndirin
Projeyi GitHub üzerinden klonlamak için terminale aşağıdaki komutları yazın:

  ```bash
    git clone <repository-url>
    cd <proje-klasoru>
```
## Gereksinimleri Yükleyin
Projenin çalışması için gerekli kütüphaneleri yükleyin:

  ```bash
pip install pandas matplotlib
```
### 3. Programı Çalıştırın
Simülasyonu başlatmak için giriş dosyanızı (.csv) parametre olarak vererek çalıştırın:

  ```bash
python Odev1.py odev1_case1.csv
```
### Çıktılar
Program çalıştıktan sonra aşağıdaki sonuçları üretir:

Zaman Çizelgesi Raporları: Her algoritma için başlangıç, bitiş ve bekleme sürelerini içeren .txt dosyaları.

Performans Grafikleri: Algoritmaların Ortalama Bekleme ve Turnaround sürelerini karşılaştıran .png formatında görseller.

İstatistikler: Toplam context switch (bağlam değiştirme) sayısı ve CPU kullanım oranları.
