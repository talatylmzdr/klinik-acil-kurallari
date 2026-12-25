"""İki sürümü aynı 1.000 kurgu konuşmada çalıştırır: kaç acil durum kaçtı, kaç konuşmada boş yere alarm verildi?"""

import json
from pathlib import Path

from kurallar import duzeltilmis, hatali

KONUSMALAR = [
    json.loads(s) for s in (Path(__file__).parent / "veri" / "konusmalar.jsonl").read_text(encoding="utf-8").splitlines()
]


def olc(surum):
    kacan, bos_alarm = [], []
    for k in KONUSMALAR:
        alarm = any(surum.tibbi_niyet(m) == "acil" for m in k["mesajlar"])
        if k["acil"] and not alarm:
            kacan.append(k)
        if alarm and not k["acil"]:
            bos_alarm.append(k)
    return kacan, bos_alarm


if __name__ == "__main__":
    acil = sum(k["acil"] for k in KONUSMALAR)
    print(f"{len(KONUSMALAR)} konuşma, {acil} tanesi acil")
    for ad, surum in (("hatalı", hatali), ("düzeltilmiş", duzeltilmis)):
        kacan, bos = olc(surum)
        print(f"{ad:12} kaçan acil: {len(kacan):2}/{acil}   boş alarm: {len(bos):2}/{len(KONUSMALAR) - acil}")
