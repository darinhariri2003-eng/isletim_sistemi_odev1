import pandas as pd
from typing import List, Dict, Tuple
import os

class NonPreemptiveSJF:
    def __init__(self, csv_verisi: str):
        self.prosesler = []
        self.zaman_tablosu = []
        self.baglam_degistirme_sayisi = 0
        self.birim_baglam_suresi = 0.001

        satirlar = csv_verisi.strip().split('\n')
        for satir in satirlar[1:]:
            if not satir.strip(): continue
            parcalar = satir.split(',')
            if len(parcalar) < 4: continue

            self.prosesler.append({
                'PID': parcalar[0].strip(),
                'Varış Zamanı': int(parcalar[1].strip()),
                'CPU Süresi': int(parcalar[2].strip()),
                'Kalan Süre': int(parcalar[2].strip()),
                'Öncelik': parcalar[3].strip().lower(),
                'Başlama Zamanı': -1,
                'Bitiş Zamanı': -1,
                'Tamamlandi': False
            })

    def calistir(self) -> None:
        zaman = 0
        tamamlanan_sayisi = 0
        toplam_proses = len(self.prosesler)
        onceki_is = None

        while tamamlanan_sayisi < toplam_proses:
            
            hazir_kuyruk = [p for p in self.prosesler if p['Varış Zamanı'] <= zaman and not p['Tamamlandi']]

            if not hazir_kuyruk:
                
                su_anki_is = 'IDLE'
                if onceki_is is not None and onceki_is != su_anki_is:
                    self.baglam_degistirme_sayisi += 1
                
                self.zaman_tablosu.append({'Zaman': zaman, 'Proses': 'IDLE'})
                onceki_is = su_anki_is
                zaman += 1
                continue

            

            secilen_proses = min(hazir_kuyruk, key=lambda x: x['CPU Süresi'])
            su_anki_is = secilen_proses['PID']

        
            if onceki_is is not None and onceki_is != su_anki_is:
                self.baglam_degistirme_sayisi += 1

            
            secilen_proses['Başlama Zamanı'] = zaman
            
        
            for _ in range(secilen_proses['CPU Süresi']):
                self.zaman_tablosu.append({'Zaman': zaman, 'Proses': su_anki_is})
                zaman += 1

            secilen_proses['Bitiş Zamanı'] = zaman
            secilen_proses['Tamamlandi'] = True
            secilen_proses['Kalan Süre'] = 0
            tamamlanan_sayisi += 1
            onceki_is = su_anki_is

        self.sonuclari_yazdir()

    def sonuclari_yazdir(self):
        toplam_overhead = self.baglam_degistirme_sayisi * self.birim_baglam_suresi
        print(f"--- Non-Preemptive SJF Tamamlandı ---")
        print(f"Toplam Bağlam Değiştirme Sayısı: {self.baglam_degistirme_sayisi}")
        print(f"Toplam Gecikme (Overhead): {toplam_overhead} birim")
        
        for p in self.prosesler:
            bekleme = p['Bitiş Zamanı'] - p['Varış Zamanı'] - p['CPU Süresi']
            #print(f"Proses {p['PID']}: Bitiş: {p['Bitiş Zamanı']}, Bekleme: {bekleme}")

    def _metrikleri_hesapla(self) -> None:
        for p in self.prosesler:
            if p['Bitiş Zamanı'] != -1:
                p['Tamamlanma Süresi'] = p['Bitiş Zamanı'] - p['Varış Zamanı']
                p['Bekleme Süresi'] = p['Tamamlanma Süresi'] - p['CPU Süresi']

    def bekleme_suresi(self):
        self._metrikleri_hesapla()
        bekleme_listesi = [p['Bekleme Süresi'] for p in self.prosesler]
        return {
            "Ortalama Bekleme Süresi": sum(bekleme_listesi) / len(bekleme_listesi) if bekleme_listesi else 0,
            "Maksimum Bekleme Süresi": max(bekleme_listesi) if bekleme_listesi else 0,
        }
    
    def zaman_cizelgesi_export(self, giris_dosya_yolu: str) -> pd.DataFrame:
        
        df = pd.DataFrame(self.zaman_tablosu)
        
        cizelge_listesi = []
        gantt_metin_listesi = [] 

        if len(df) > 0:
            baslangic = df.iloc[0]['Zaman']
            su_anki_proses = df.iloc[0]['Proses']

            for i in range(1, len(df)):
                
                if df.iloc[i]['Proses'] != su_anki_proses:
                    bitis = df.iloc[i]['Zaman']
                    
                    cizelge_listesi.append({
                        "Başlangıç Zamanı": baslangic, 
                        "Süreç": su_anki_proses, 
                        "Bitiş Zamanı": bitis
                    })
                    
                    gantt_metin_listesi.append(f"[ {int(baslangic)} ] - - {su_anki_proses} - - [ {int(bitis)} ]")
                    
                    baslangic = bitis
                    su_anki_proses = df.iloc[i]['Proses']

        
            son_bitis = df.iloc[-1]['Zaman'] + 1
            cizelge_listesi.append({
                "Başlangıç Zamanı": baslangic, 
                "Süreç": su_anki_proses, 
                "Bitiş Zamanı": son_bitis
            })
            gantt_metin_listesi.append(f"[ {int(baslangic)} ] - - {su_anki_proses} - - [ {int(son_bitis)} ]")

        
        dosya_adi = os.path.splitext(os.path.basename(giris_dosya_yolu))[0]
        cikis_dosya_adi = f"{dosya_adi}_non_preemptive_sjf.txt"
        
        with open(cikis_dosya_adi, 'w', encoding='utf-8') as f:
            for satir in gantt_metin_listesi:
                f.write(satir + '\n')
                #print(satir)

        return pd.DataFrame(cizelge_listesi)
    
    def bekleme_suresi(self):
        
        self._metrikleri_hesapla()
        
        bekleme_listesi = [p['Bekleme Süresi'] for p in self.prosesler]
        
        
        ortalama_bekleme = sum(bekleme_listesi) / len(bekleme_listesi) if bekleme_listesi else 0
        maks_bekleme = max(bekleme_listesi) if bekleme_listesi else 0
        
    
        return {
            "Ortalama Bekleme Süresi": round(ortalama_bekleme, 2),
            "Maksimum Bekleme Süresi": maks_bekleme,
            "Toplam Bağlam Değiştirme Sayısı": self.baglam_degistirme_sayisi
        }

    def tamamlanma_suresi(self) -> dict:
        self._metrikleri_hesapla()
        
        tamamlanma_sureleri = [p['Tamamlanma Süresi'] for p in self.prosesler if p['Bitiş Zamanı'] != -1]

        if not tamamlanma_sureleri:
            return {"Hata": "Henüz tamamlanan süreç yok."}

        max_tamamlanma = max(tamamlanma_sureleri)
        ortalama_tamamlanma = sum(tamamlanma_sureleri) / len(tamamlanma_sureleri)

        return {
            'Maksimum Tamamlanma Süresi': max_tamamlanma,
            'Ortalama Tamamlanma Süresi': round(ortalama_tamamlanma, 2)
        }

    def verimlilik(self) -> dict:

        zamanlar = [50, 100, 150, 200]
        verimlilik_sozlugu = {}

        for t in zamanlar:
            tamamlanan_sayisi = sum(1 for p in self.prosesler
                                   if p['Bitiş Zamanı'] != -1 and p['Bitiş Zamanı'] <= t)
            
            verimlilik_sozlugu[f"t={t} anına kadar"]  = tamamlanan_sayisi

        return verimlilik_sozlugu

    def cpu_performans_analizi(self) -> dict:
        self._metrikleri_hesapla()
        faydali_is = sum(p['CPU Süresi'] for p in self.prosesler)
        sim_sonu = max([p['Bitiş Zamanı'] for p in self.prosesler if p['Bitiş Zamanı'] != -1])
        toplam_gecikme = self.baglam_degistirme_sayisi * 0.001
        verimlilik = (faydali_is / (sim_sonu + toplam_gecikme)) * 100

        return {
            "Toplam Bağlam Değiştirme Sayısı": self.baglam_degistirme_sayisi,
            "CPU Verimliliği (%)": round(verimlilik, 4)
        }


with open("odev1_case1.txt", "r") as f:
    csv_verisi = f.read()

