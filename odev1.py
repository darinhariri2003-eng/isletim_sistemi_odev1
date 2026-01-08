
import matplotlib.pyplot as plt
import threading
from FCFSZamanlayici import FCFSZamanlayici
from Non_preemtivepriotity import NonPreemptivePJF
from nonpreemptivesjfscheduler import  NonPreemptiveSJF
from preemtivesjf import PreemptiveSJF
from preemtive_priority import PreemptivePJF
from round_robin import RoundRobinZamanlayici
import sys
import os

import pandas as pd

def bekleme_tablosu(schedulers) :
    karsilastirma_verisi = []

    for isim, algo_nesnesi in schedulers.items():
        metrikler = algo_nesnesi.bekleme_suresi()
        satir = {
            "Algoritma": isim.strip(),
            "Ortalama Bekleme Süresi": metrikler["Ortalama Bekleme Süresi"],
            "Maksimum Bekleme Süresi": metrikler["Maksimum Bekleme Süresi"]
        }
        karsilastirma_verisi.append(satir)

    df_karsilastirma = pd.DataFrame(karsilastirma_verisi)
    df_to_image (df_karsilastirma, "bekleme_zamani.png")
    return df_karsilastirma

def tamamlama_tablosu(schedulers) :
    karsilastirma_verisi = []

    for isim, algo_nesnesi in schedulers.items():
        metrikler = algo_nesnesi.tamamlanma_suresi()
        satir = {
            "Algoritma": isim.strip(),
            "Ortalama Tamamlanma Süresi": metrikler["Ortalama Tamamlanma Süresi"],
            "Maksimum Tamamlanma Süresi": metrikler["Maksimum Tamamlanma Süresi"]
        }
        karsilastirma_verisi.append(satir)

    df_karsilastirma = pd.DataFrame(karsilastirma_verisi)
    df_to_image (df_karsilastirma, "tamamlama_tablosu.png")

    return df_karsilastirma


def verimlilik_karsilastir(schedulers):
    verimlilik_verisi = []

    for isim, algo_nesnesi in schedulers.items():
        
        sonuclar = algo_nesnesi.verimlilik()
        
        
        satir = {"Algoritma": isim.strip()}
        

        for t, miktar in sonuclar.items():
            satir[f"t={t} İş Tamamlama"] = miktar
            
        verimlilik_verisi.append(satir)
        verimlilik_df = pd.DataFrame(verimlilik_verisi)
    df_to_image (verimlilik_df, "verimlilik_tablosu.png")

    return pd.DataFrame(verimlilik_df)


def cpu_performans_analizi(schedulers) :
    karsilastirma_verisi = []

    for isim, algo_nesnesi in schedulers.items():
        metrikler = algo_nesnesi.cpu_performans_analizi()
        satir = {
            "Algoritma": isim.strip(),
            "Toplam Bağlam Değiştirme Sayısı": metrikler["Toplam Bağlam Değiştirme Sayısı"],
            "CPU Verimliliği (%)": metrikler["CPU Verimliliği (%)"]
        }
        karsilastirma_verisi.append(satir)

    df_karsilastirma = pd.DataFrame(karsilastirma_verisi)
    df_to_image (df_karsilastirma, "cpu_performans_analizi.png")

    return df_karsilastirma


def df_to_image(df, dosya_adi="karsilastirma_tablosu.png"):
    
    fig, ax = plt.subplots(figsize=(12, 4)) 
    ax.axis('off') 

    
    tablo = ax.table(
        cellText=df.values, 
        colLabels=df.columns, 
        cellLoc='center', 
        loc='center',
        colColours=["#f2f2f2"] * len(df.columns) 
    )


    tablo.auto_set_font_size(False)
    tablo.set_fontsize(10)
    tablo.scale(1.2, 1.5) 

    plt.savefig(dosya_adi, bbox_inches='tight', dpi=300)
    plt.close()
    print(f"Tablo başarıyla kaydedildi: {dosya_adi}")


def main():

    if len(sys.argv)< 2:
        print("Hata: csv dosyası eklenmedi!")
        return
    if  len(sys.argv) >= 2:
        csv_file = sys.argv[1]

        if not os.path.exists(csv_file):
            print(f"Hata: '{csv_file}' dosyası bulunamadı!")
            return
        
        try:
            with open(csv_file, "r", encoding="utf-8") as f:
                csv_verisi = f.read()
        except Exception as e:
            print(f"Dosya okuma hatası: {e}")
            return

        fcfs = FCFSZamanlayici(csv_verisi)
        Non_preemtivepriotity= NonPreemptivePJF(csv_verisi)                                     
        nonpreemptivesjfscheduler = NonPreemptiveSJF(csv_verisi)
        preemtivesjf = PreemptiveSJF(csv_verisi)
        preemtive_priority = PreemptivePJF(csv_verisi)
        round_robin = RoundRobinZamanlayici(csv_verisi)


        t1 = threading.Thread(target=fcfs.calistir)
        t2=threading.Thread(target=Non_preemtivepriotity.calistir)
        t3=threading.Thread(target=nonpreemptivesjfscheduler.calistir)
        t4=threading.Thread(target=preemtivesjf.calistir)
        t5=threading.Thread(target=preemtive_priority.calistir)
        t6=threading.Thread(target=round_robin.calistir)



        t1.start()
        t2.start()
        t3.start()
        t4.start()
        t5.start()
        t6.start()

        t1.join()
        t2.join()
        t3.join()
        t4.join()
        t5.join()
        t6.join()




        schedulers= {
            "FCFS": fcfs,
            " Non_preemtivepriotity": Non_preemtivepriotity,
            "nonpreemptivesjfscheduler":nonpreemptivesjfscheduler,
            "preemtivesjf ":preemtivesjf ,
            "preemtive_priority":preemtive_priority,
            "round_robin":round_robin,
            
        }


        
        for name, sc in schedulers.items():
            sc.zaman_cizelgesi_export("sonuc")

        print(bekleme_tablosu(schedulers))
        print(tamamlama_tablosu(schedulers))
        print(verimlilik_karsilastir(schedulers))
        print(cpu_performans_analizi(schedulers))

if __name__ == "__main__":
    main()