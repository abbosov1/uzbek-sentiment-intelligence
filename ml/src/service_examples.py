"""Authored contrastive augmentation for customer-service vocabulary, training only."""

from itertools import product


def examples():
    groups = {
        "POS": [
            (
                [
                    "xizmatdan",
                    "mahsulotdan",
                    "sifatidan",
                    "natijadan",
                    "xodimlardan",
                    "ilovadan",
                    "yetkazib berishdan",
                    "buyurtmadan",
                ],
                [
                    "mamnunman",
                    "juda mamnun bo‘ldim",
                    "ko‘nglim to‘ldi",
                    "roziman",
                    "juda xursandman",
                ],
            ),
            (
                [
                    "mahsulot",
                    "xizmat",
                    "dastur",
                    "ilova",
                    "buyurtma",
                    "telefon",
                    "taom",
                    "kiyim",
                ],
                [
                    "juda yoqdi",
                    "ajoyib ekan",
                    "kutganimdan yaxshi",
                    "sifatli chiqdi",
                    "benuqson ishladi",
                    "yomon emas",
                    "ma’qul bo‘ldi",
                ],
            ),
        ],
        "NEG": [
            (
                [
                    "xizmatdan",
                    "mahsulotdan",
                    "sifatidan",
                    "natijadan",
                    "xodimlardan",
                    "ilovadan",
                    "yetkazib berishdan",
                    "buyurtmadan",
                ],
                [
                    "mamnun emasman",
                    "umuman mamnun emasman",
                    "norozi bo‘ldim",
                    "ko‘nglim to‘lmadi",
                    "rozi emasman",
                    "hafsalam pir bo‘ldi",
                    "achchig‘im chiqdi",
                ],
            ),
            (
                [
                    "mahsulot",
                    "xizmat",
                    "dastur",
                    "ilova",
                    "buyurtma",
                    "telefon",
                    "taom",
                    "kiyim",
                ],
                [
                    "yaxshi emas",
                    "yaxshi chiqmadi",
                    "hech yoqmadi",
                    "kutganimdan yomon",
                    "buzuq chiqdi",
                    "umuman ishlamadi",
                    "sifatsiz ekan",
                    "juda yomon",
                    "talabga javob bermaydi",
                ],
            ),
            (
                ["buyurtmam", "jo‘natmam", "posilka", "kuryer", "buyurtma"],
                [
                    "belgilangan vaqtda kelmadi",
                    "juda kech keldi",
                    "haligacha kelmagan",
                    "ikki kun kechikdi",
                ],
            ),
        ],
        "NEU": [
            (
                [
                    "buyurtmam",
                    "jo‘natmam",
                    "posilka",
                    "kuryer",
                    "buyurtma",
                    "mahsulot",
                    "xat",
                    "paket",
                ],
                [
                    "bugun yetib keldi",
                    "kecha keldi",
                    "bugun keldi",
                    "soat uchda yetib keldi",
                    "omborga keldi",
                    "ertalab yuborildi",
                    "qabul qilindi",
                    "hozir yo‘lda",
                    "kecha jo‘natildi",
                ],
            ),
            (
                [
                    "buyurtmani",
                    "posilkani",
                    "mahsulotni",
                    "qutini",
                    "kiyimni",
                    "kitobni",
                    "telefonni",
                ],
                [
                    "bugun oldim",
                    "kecha qabul qildim",
                    "dushanba kuni oldim",
                    "bugun olib ketdim",
                    "soat ikkida oldim",
                    "bugun topshirdim",
                ],
            ),
            (
                ["do‘kon", "ofis", "klinika", "markaz", "bank", "ombor"],
                [
                    "soat to‘qqizda ochiladi",
                    "soat oltida yopiladi",
                    "dushanba kuni ochiq",
                    "ikkinchi qavatda joylashgan",
                    "shanba kuni ishlaydi",
                ],
            ),
        ],
    }
    rows = []
    for label, patterns in groups.items():
        for subjects, endings in patterns:
            for subject, ending in product(subjects, endings):
                rows.append((subject + " " + ending + ".", label))
    return rows
