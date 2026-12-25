# Klinik mesajlarında acil durum kuralları

Hasta "nefes alamıyorum" yazdığında cevabı yapay zekâ modeline bırakmıyoruz: mesajın acil olduğunu kod anlıyor ve hekime haber veriyor. Bu repo o kuralları içeriyor. Saç ekimi klinikleri için ekip olarak geliştirdiğimiz WhatsApp ve telefon asistanı Curaply'den ayrıldı. Kod Claude Code ile yazıldı.

Kurallar Türkçe, İngilizce, Almanca ve Arapça çalışıyor.

## Ajan neyi yanlış yaptı?

21 Ekim 2026'da ajan, "Nachblutung" (ameliyat sonrası kanama) gibi Almanca birleşik kelimeleri yakalamak için aramayı kelimelerin içine genişletti. "Eiter" (irin) kelimesi de "weiter", "Mitarbeiter" ve "breiter" içinde bulunmaya başladı. "Wie geht es weiter?" diye soran hasta acil sayılıyordu.

Hata 27 Ekim'de 1.000 kurgu konuşmalık testte ortaya çıktı. Aynı test, listede olmayan ifadelerle yazılmış 11 acil durumun kaçtığını da gösterdi.

| Sürüm | Kaçan acil durum | Boş alarm |
|---|---|---|
| `kurallar/hatali.py` | 11 / 63 | 8 / 937 |
| `kurallar/duzeltilmis.py` | 0 / 63 | 0 / 937 |

Sekiz boş alarmın yedisi "eiter" yüzündendi. Sekizincisinde hepatit geçirdiğini yazan hasta acil sayılmıştı; bu mesaj artık acil değil, tıbbi soru olarak hekime gidiyor.

"Eiter" artık yalnız kelime başında aranıyor, kaçan ifadeler listeye eklendi.

## Çalıştırma

Python 3.10+ yeterli, ek paket gerekmiyor. Testler için `pytest` kurun.

```bash
python karsilastir.py
python -m pytest
```

## Bu sonuç neyi göstermiyor?

- Konuşmaların hepsi kurgu. Asistanı gerçek hastalar kullanmadı.
- Eksik ifadeler aynı 1.000 konuşmadan bulunup eklendi. Sıfır hata, yeni konuşmalarda da sıfır hata çıkacağı anlamına gelmez.
- Tabloda yalnız kuralların kararı ölçülüyor, asistanın yazdığı cevaplar ölçülmüyor.
