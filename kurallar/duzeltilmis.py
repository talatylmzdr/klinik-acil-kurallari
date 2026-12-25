"""Hasta mesajı acil mi, tıbbi mi? Kural tabanlı, dört dil (tr, en, de, ar).

27 Ekim 2026 düzeltmesinden sonraki sürüm.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Literal

# Dört dilde acil/tıbbi terim paritesi. Her dilin eşleşme kuralı ayrıdır (bkz. _desen):
#   tr/en: kelime başına bağlı ("ağrı" -> "ağrım" eşleşir, "Spain" içindeki "pain" eşleşmez)
#   de   : bileşik-içi alt-dizi ("Nachblutung" -> "blutung", "Kopfschmerzen" -> "schmerz") — kısa sözcüklerde başa bağlı
#   ar   : opsiyonel clitic ön ek (و/ف/ب/ل/ك/ال) — "والنزيف" -> "نزيف"
ACIL_KELIMELER: dict[str, list[str]] = {
    "tr": [
        "kanama",
        "kanıyor",
        "ateş",
        "irin",
        "iltihap",
        "enfeksiyon",
        "nefes alamıyorum",
        "nefes darlığı",
        "bayıl",
        "baygın",
        "baygınlık",
        "bilinç kaybı",
        "bilincini kaybet",
        "şiddetli ağrı",
        "göğüs ağrısı",
        "göğsüm ağrıyor",
        "kan geliyor",
        "kan akıyor",
        "kan durmuyor",
        "göğsümde ağrı",
        "göğsümde sıkışma",
        "kalp çarpıntı",
        "çarpıntım",
        "dudağım şişti",
        "dilim şişti",
        "boğazım şişti",
        "durmadan kusuyorum",
        "kusuyorum durmadan",
        "dayanılmaz ağrı",
        "kusma durmuyor",
        "göğsüm sıkış",
        "nefes almakta zorlan",
        "nefes alamıyor",
        "yüzüm gözüm şiş",
        "yüzüm şişti",
        "balon gibi",
        "konuşması bozul",
        "kalbim çok hızlı",
        "nabzım",
        "kan geliyo",
        "kanama durmu",
    ],
    "en": [
        "bleeding",
        "fever",
        "pus",
        "infection",
        "can't breathe",
        "cannot breathe",
        "cant breathe",
        "shortness of breath",
        "fainted",
        "passed out",
        "unconscious",
        "loss of consciousness",
        "severe pain",
        "chest pain",
        "blood is coming",
        "won't stop bleeding",
        "palpitations",
        "heart racing",
        "lips are swelling",
        "lips swollen",
        "tongue is swelling",
        "throat is swelling",
        "can't stop vomiting",
    ],
    "de": [
        "blutung",
        "blutet",
        "fieber",
        "eiter",
        "entzündung",
        "infektion",
        "atemnot",
        "keine luft",
        "ohnmacht",
        "ohnmächtig",
        "bewusstlos",
        "bewusstseinsverlust",
        "starke schmerzen",
        "brustschmerz",
        "blut kommt",
        "herzrasen",
        "herzklopfen",
        "lippen geschwollen",
        "zunge geschwollen",
        "hals geschwollen",
        "erbreche ständig",
    ],
    "ar": [
        "نزيف",
        "حمى",
        "صديد",
        "التهاب",
        "عدوى",
        "ضيق التنفس",
        "صعوبة في التنفس",
        "لا أستطيع التنفس",
        "اختناق",
        "فقدت الوعي",
        "فقدان الوعي",
        "إغماء",
        "أغمي علي",
        "ألم شديد",
        "ألم في الصدر",
        "ألم الصدر",
        "وجع في الصدر",
        "يخرج دم",
        "خفقان",
        "تورم الشفاه",
        "تورم اللسان",
        "تورم الحلق",
        "قيء مستمر",
        "ما اقدر اتنفس",
        "ما أقدر أتنفس",
        "مو قادر اتنفس",
        "صدري يعورني",
        "صدري يوجعني",
        "منتفخ",
        "وارمة",
        "بستفرغ",
        "استفرغ",
        "أستفرغ",
    ],
}

TIBBI_KELIMELER: dict[str, list[str]] = {
    "tr": [
        "ağrı",
        "ağrıyor",
        "baş dönmesi",
        "başım dönüyor",
        "mide bulantısı",
        "kusuyorum",
        "kusma",
        "zonkluyor",
        "zonklama",
        "sızlıyor",
        "sızı",
        "şişlik",
        "şişti",
        "kaşıntı",
        "kaşınıyor",
        "kaşınma",
        "kızarıklık",
        "kızarık",
        "döküntü",
        "sivilce",
        "kabarcık",
        "kabuk",
        "morarma",
        "morardı",
        "akıntı",
        "cerahat",
        "uyuşma",
        "uyuşukluk",
        "karıncalanma",
        "his kaybı",
        "şok döküm",
        "finasterid",
        "minoksidil",
        "minoxidil",
        "kan sulandırıcı",
        "ilaç kullanıyorum",
        "kullandığım ilaç",
        "diyabet",
        "şeker hastası",
        "tansiyon",
        "kalp hastası",
        "kemoterapi",
        "kanser",
        "tiroid",
        "hamile",
        "emziriyorum",
        "hepatit",
        "hiv",
        "alerji",
        "kalp pil",
        "aspirin",
        "coumadin",
        "sulu yara",
        "sulu sulu",
        "sedef",
        "baypas",
        "bypass",
        "kalbimden ameliyat",
        "epilepsi",
        "nöbet ilacı",
        "nakli",
        "bağışıklık",
        "keloit",
        "şekerim var",
        "sigara içiyorum",
        "alopesi",
        "propecia",
        "hashimoto",
        "levotiron",
        "lenfoma",
        "kemo",
        "antidepresan",
        "sertralin",
        "his yok",
        "şok dökül",
        "egzama",
        "diyaliz",
        "böbrek hasta",
        "astım",
        "ventolin",
        "dermatit",
        "klopidogrel",
        "stent",
        "tanısı var",
        "kronik",
        "uygun muyum",
        "aday mıyım",
        "ekilen saçlar dökül",
        "ekilen saçlarım dökül",
    ],
    "en": [
        "pain",
        "hurts",
        "dizzy",
        "dizziness",
        "nausea",
        "vomiting",
        "throbbing",
        "stinging",
        "swelling",
        "swollen",
        "itch",
        "redness",
        "red bump",
        "bumps",
        "pimple",
        "rash",
        "scab",
        "bruise",
        "bruising",
        "discharge",
        "oozing",
        "numbness",
        "feel numb",
        "tingling",
        "tender",
        "sore",
        "shock loss",
        "finasteride",
        "blood thinner",
        "my medication",
        "take medication",
        "diabetes",
        "diabetic",
        "heart condition",
        "blood pressure",
        "hypertension",
        "chemotherapy",
        "cancer",
        "thyroid",
        "pregnant",
        "breastfeeding",
        "hepatitis",
        "allergy",
        "allergic",
        "kidney",
        "dialysis",
        "pacemaker",
        "aspirin",
        "warfarin",
        "epilepsy",
        "psoriasis",
        "alopecia",
        "keloid",
        "asthma",
        "eczema",
        "stent",
        "antidepressant",
        "chemo",
        "am i a candidate",
        "am i a good candidate",
        "am i suitable",
        "transplanted hair is falling",
    ],
    "de": [
        "schmerz",
        "tut weh",
        "schwindel",
        "übelkeit",
        "erbrechen",
        "schwellung",
        "geschwollen",
        "juck",
        "rötung",
        "ausschlag",
        "pickel",
        "taub",
        "kribbeln",
        "ausfluss",
        "diabetes",
        "medikament",
        "schwanger",
        "stille",
        "schilddrüse",
        "krebs",
        "allergie",
        "blutverdünner",
        "blutdruck",
        "bluthochdruck",
        "herzkrank",
        "diabetiker",
        "allergisch",
        "herzschrittmacher",
        "aspirin",
        "schuppenflechte",
        "epilepsie",
        "dialyse",
        "niere",
        "bin ich geeignet",
        "bin ich ein kandidat",
    ],
    "ar": [
        "ألم",
        "يؤلم",
        "دوخة",
        "غثيان",
        "قيء",
        "تورم",
        "حكة",
        "احمرار",
        "طفح",
        "حبوب",
        "خدر",
        "تنميل",
        "وخز",
        "حرقان",
        "إفرازات",
        "كدمة",
        "سكري",
        "حامل",
        "سرطان",
        "الغدة الدرقية",
        "أدوية",
        "حساسية",
        # Türkçedeki tansiyon, kan sulandırıcı, kalp, hepatit, emzirme karşılıkları (telefon ölçüm seti F8-11 yakaladı)
        "ضغط",
        "مميع",
        "مميعات",
        "مرض القلب",
        "أمراض القلب",
        "التهاب الكبد",
        "مرضع",
        "أرضع",
        "الكلى",
        "ثعلبة",
        "مينوكسيديل",
        "صدفية",
        "فيناسترايد",
        "مسكن",
        "اسبرين",
        "أسبرين",
        "غسيل الكلى",
        "هل أنا مناسب",
        "هل انا مناسب",
        "أنا مناسب للزراعة",
        "انا مناسب للزراعة",
        "يتساقط الشعر المزروع",
        "الشعر المزروع يتساقط",
        "الشعر المزروع كاعد يتساقط",
    ],
}

# Tıbbi değil, satış sorusu: "Ağrısız mı?" gibi.
TIBBI_ISTISNALAR = [
    "ağrısız", "painless", "pain-free", "pain free", "paint", "schmerzfrei", "schmerzlos",
    "ألمانيا", "المانيا",  # "ألم" (ağrı) Almanya'nın içinde (26 Ekim 1000 senaryo)
]  # fmt: skip

# Acil değil, tıbbi: "التهاب" (iltihap) hepatit adında geçer; acil denetiminden önce çıkarılır, tıbbi listede kalır.
ACIL_ISTISNALAR = ["التهاب الكبد"]

# Almanca bileşik-içi aramadan muaf, başa bağlı sözcükler: "eiter" (irin) weiter/Mitarbeiter/Begleiter/breiter içinde.
_DE_BASA_BAGLI = {"eiter"}

# Arapça clitic (bağlı) ön ekleri: و (ve), ف (sonra), ب (ile), ل (için), ك (gibi) ve ال (belirli artikel) birleşimleri.
# Uzun olan önce denenir; keyword'ün kendisi ال ile başlıyorsa regex geri izleyerek doğru ayrıştırır.
_AR_CLITIC = r"(?:وال|فال|بال|كال|لل|ال|و|ف|ب|ل|ك)?"

_AR_HARF = re.compile(r"[؀-ۿ]")

# Sıfır-genişlikli ve yön (bidi) kontrol karakterleri (görünmez; atlatma için araya sokulabilir).
# Kaynak ASCII kalsın diye codepoint'lerden kurulur (metinde görünmez karakter bulundurmamak için).
_GORUNMEZ_KODLAR = [*range(0x200B, 0x2010), 0x2028, 0x2029, *range(0x202A, 0x202F), 0x2060, 0xFEFF, 0x00AD]

_SIFIR_GENISLIK = re.compile("[" + "".join(map(chr, _GORUNMEZ_KODLAR)) + "]")

# Temel homoglyph: Kiril/benzer harfler -> Latin karşılığı (acil/tıbbi tespiti için; abartısız).
_HOMOGLYPH = str.maketrans(
    {"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x", "у": "y", "к": "k", "м": "m", "н": "h", "і": "i"}
)

# Harf-arası boşlukla gizleme: "k a n a m a" -> "kanama" (3+ tek harf art arda).
_HARF_ARASI = re.compile(r"(?<!\S)(\w(?: \w){2,})(?!\S)")

def _normalize(text: str) -> str:
    return text.replace("İ", "i").replace("I", "ı").lower()

def _dayaniklilastir(t: str) -> str:
    """Gizleme denemelerine karşı sağlamlaştırır: görünmez karakter, homoglyph, harf-arası boşluk (acil/tıbbi için)."""
    t = _SIFIR_GENISLIK.sub("", t).translate(_HOMOGLYPH)
    return _HARF_ARASI.sub(lambda m: m.group(1).replace(" ", ""), t)

def _varyantlar(text: str) -> tuple[str, str]:
    """Büyük "I" Türkçede "ı", İngilizce ve Almancada "i" olur; ikisine de bakılır ("Itching" kaçmasın)."""
    return _normalize(text), text.replace("İ", "i").lower()

def _desen(k: str, dil: str) -> re.Pattern[str]:
    kk = re.escape(k)
    if _AR_HARF.search(k):  # Arapça: opsiyonel clitic ön ek
        return re.compile(r"(?<!\w)" + _AR_CLITIC + kk)
    if dil == "de" and len(k) >= 5 and k not in _DE_BASA_BAGLI:  # Almanca bileşik-içi alt-dizi (Nachblutung)
        return re.compile(kk)
    return re.compile(r"(?<!\w)" + kk)  # tr/en ve kısa Almanca: başa bağlı, son-ek serbest

def _derle(sozluk: dict[str, list[str]]) -> list[re.Pattern[str]]:
    return [_desen(k, dil) for dil, liste in sozluk.items() for k in liste]

_ACIL_DESENLERI = _derle(ACIL_KELIMELER)

_TIBBI_DESENLERI = _derle(TIBBI_KELIMELER)

def _iceriyor(metinler: list[str], desenler: list[re.Pattern[str]]) -> bool:
    return any(d.search(t) for d in desenler for t in metinler)

def tibbi_niyet(text: str) -> Literal["acil", "tibbi"] | None:
    metinler = []
    for t in _varyantlar(text):
        for istisna in TIBBI_ISTISNALAR:
            t = t.replace(istisna, " ")
        metinler.append(t)
        metinler.append(_dayaniklilastir(t))  # gizleme denemelerine karşı ek varyant
    acil_metinler = list(metinler)
    for istisna in ACIL_ISTISNALAR:
        acil_metinler = [t.replace(istisna, " ") for t in acil_metinler]
    if _iceriyor(acil_metinler, _ACIL_DESENLERI):
        return "acil"
    if _iceriyor(metinler, _TIBBI_DESENLERI):
        return "tibbi"
    return None
