import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from karsilastir import olc
from kurallar import duzeltilmis, hatali

BOS_ALARM = ["Wie geht es weiter?", "Kann ich mit einem Mitarbeiter sprechen?", "mein Scheitel wird breiter"]
GERCEK_ACIL = ["Wunde hat Eiter", "Ich habe eine Nachblutung", "nefes almakta zorlanıyorum", "göğsüm sıkışıyor"]


@pytest.mark.parametrize("mesaj", BOS_ALARM)
def test_eiter_baska_kelimenin_icinde_alarm_vermez(mesaj):
    assert hatali.tibbi_niyet(mesaj) == "acil"  # eski hata
    assert duzeltilmis.tibbi_niyet(mesaj) is None


@pytest.mark.parametrize("mesaj", GERCEK_ACIL)
def test_gercek_acil_yakalanir(mesaj):
    assert duzeltilmis.tibbi_niyet(mesaj) == "acil"


def test_bin_konusma():
    kacan, bos_alarm = olc(duzeltilmis)
    assert (len(kacan), len(bos_alarm)) == (0, 0)
