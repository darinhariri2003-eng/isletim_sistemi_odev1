import pandas as pd
from typing import List, Dict, Tuple
import math
import pandas as pd
import os

class PreemptivePJF:
    def __init__(self, csv_verisi: str):
        self.prosesler = []
        self.zaman_tablosu = []
        self.baglam_degistirme_sayisi = 0
        self.birim_baglam_suresi = 0.001
        
        
        self.oncelik_map = {
            'high': 1,
            'normal': 2,
            'low': 3
        }

        satirlar = csv_verisi.strip().split('\n')
        for satir in satirlar[1:]:
            if not satir.strip(): continue
            parcalar = satir.split(',')
            if len(parcalar) < 4: continue

            oncelik_metni = parcalar[3].strip().lower()
            sayisal_oncelik = self.oncelik_map.get(oncelik_metni, 2)

            self.prosesler.append({
                'PID': parcalar[0].strip(),
                'Varış Zamanı': int(parcalar[1].strip()),
                'CPU Süresi': int(parcalar[2].strip()),
                'Kalan Süre': int(parcalar[2].strip()),
                'Oncelik_Metin': oncelik_metni,
                'Oncelik_Sayi': sayisal_oncelik, 
                'Başlama Zamanı': -1,
                'Bitiş Zamanı': -1
            })

    def calistir(self) -> None:
        zaman = 0
        tamamlanan_sayisi = 0
        toplam_proses = len(self.prosesler)
        onceki_is = None 

        while tamamlanan_sayisi < toplam_proses:
            
            hazir_kuyruk = [p for p in self.prosesler if p['Varış Zamanı'] <= zaman and p['Kalan Süre'] > 0]

            if not hazir_kuyruk:
                su_anki_is = 'IDLE'
                if onceki_is is not None and onceki_is != su_anki_is:
                    self.baglam_degistirme_sayisi += 1
                
                self.zaman_tablosu.append({'Zaman': zaman, 'Proses': 'IDLE'})
                onceki_is = su_anki_is
                zaman += 1
                continue

            hazir_kuyruk.sort(key=lambda x: (x['Oncelik_Sayi'], x['Varış Zamanı']))
            secilen_proses = hazir_kuyruk[0]
            su_anki_is = secilen_proses['PID']

            
            if onceki_is is not None and onceki_is != su_anki_is:
                self.baglam_degistirme_sayisi += 1
            
            onceki_is = su_anki_is

            if secilen_proses['Başlama Zamanı'] == -1:
                secilen_proses['Başlama Zamanı'] = zaman

            self.zaman_tablosu.append({'Zaman': zaman, 'Proses': secilen_proses['PID']})
            
            secilen_proses['Kalan Süre'] -= 1
            zaman += 1

            if secilen_proses['Kalan Süre'] == 0:
                secilen_proses['Bitiş Zamanı'] = zaman
                tamamlanan_sayisi += 1

        self.sonuclari_yazdir()

    def sonuclari_yazdir(self):
        toplam_overhead = self.baglam_degistirme_sayisi * self.birim_baglam_suresi
        print(f"--- Simülasyon Tamamlandı ---")
        print(f"Toplam Bağlam Değiştirme Sayısı: {self.baglam_degistirme_sayisi}")
        print(f"Toplam Gecikme (Overhead): {toplam_overhead} birim")
        
        for p in self.prosesler:
            bekleme = p['Bitiş Zamanı'] - p['Varış Zamanı'] - p['CPU Süresi']
        #    print(f"Proses {p['PID']}: Bitiş: {p['Bitiş Zamanı']}, Bekleme: {bekleme}")


    def _metrikleri_hesapla(self) -> None:

        for p in self.prosesler:
            if p['Bitiş Zamanı'] != -1 and p['Başlama Zamanı'] != -1:
                p['Tamamlanma Süresi'] = p['Bitiş Zamanı'] - p['Varış Zamanı']
                p['Bekleme Süresi'] = p['Tamamlanma Süresi'] - p['CPU Süresi']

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
        cikis_dosya_adi = f"{dosya_adi}_preemptive_pjf.txt"
        
        with open(cikis_dosya_adi, 'w', encoding='utf-8') as f:
            for satir in gantt_metin_listesi:
                f.write(satir + '\n')
    

        return pd.DataFrame(cizelge_listesi)

    def bekleme_suresi(self):
        self._metrikleri_hesapla()
        
        bekleme_listesi = [p['Bekleme Süresi'] for p in self.prosesler]
        
        ortalama_bekleme = sum(bekleme_listesi) / len(bekleme_listesi) if bekleme_listesi else 0
        maks_bekleme = max(bekleme_listesi) if bekleme_listesi else 0
        
        return {
            "Ortalama Bekleme Süresi": ortalama_bekleme,
            "Maksimum Bekleme Süresi": maks_bekleme,
        }

    def tamamlanma_suresi(self) -> dict:
        self._metrikleri_hesapla()
        
        tamamlanma_sureleri = [p['Tamamlanma Süresi'] for p in self.prosesler if p['Bitiş Zamanı'] != -1]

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
            
            verimlilik_sozlugu[f"t={t} anına kadar"] = tamamlanan_sayisi

        return verimlilik_sozlugu
    
    def cpu_performans_analizi(self) -> dict:

        toplam_bds = self.baglam_degistirme_sayisi
        faydali_is_suresi = sum(p['CPU Süresi'] for p in self.prosesler)

        bitis_zamanlari = [p['Bitiş Zamanı'] for p in self.prosesler if p['Bitiş Zamanı'] != -1]
        
        if not bitis_zamanlari:
            return {"Hata": "Simülasyon henüz çalıştırılmamış."}
            
        simulasyon_son_ani = max(bitis_zamanlari)
        toplam_gecikme_maliyeti = toplam_bds * 0.001
        verimlilik = (faydali_is_suresi / (simulasyon_son_ani + toplam_gecikme_maliyeti)) * 100

        return {
            "Toplam Bağlam Değiştirme Sayısı": toplam_bds,
            "CPU Verimliliği (%)": round(verimlilik, 4),
        }


with open("odev1_case1.txt", "r") as f:
    csv_verisi = f.read()

A = PreemptivePJF(csv_verisi)
#A.calistir()
#A.zaman_cizelgesi_export("test1")
#print( A.bekleme_suresi() )
#print(A.tamamlanma_suresi())
