"""
hece_kafiye.py
--------------
Tasavvufi/estetik hece vezninde mısra üreten yerel şiir jeneratörü.
misra_koprusu.py ve atelier.py tarafından otomatik import edilir.
"""

from __future__ import annotations

import random

# Kelime haznesi: 11'li hece veznine uygun tasavvufi/felsefi kalıplar
OZNELER = [
    "sükûtun bağında", "gece yarısında", "gönül aynasında",
    "zamanın içinde", "nefes durağında", "dem-i devranda",
    "ayna karşısında", "gözler yumulunca", "ışık söndüğünde"
]

EYLEMLER = [
    "bir nota yankılanır", "desenler dile gelir", "renkler renkle süzülür",
    "izler derinleşir", "hakikat belirir", "ruh kendiyle konuşur",
    "yokluk şekle bürünür", "anlar sonsuzlaşır", "sırlar aşikâr olur"
]

TAMAMLAYICILAR = [
    "her şey birdir", "an durur zaman akar", "vuslat yakın görünür",
    "hiçlik tahta kurulur", "ebedi bir iz kalır", "gece gündüz bir olur"
]

TEK_MISRALAR = [
    "sükût uzadıkça derinleşir",
    "her nefes bir daha gelmeyecek",
    "aynadaki yüz bana mı benziyor",
    "gece yarısı makamlar konuşur",
    "elin değince desen doğar",
    "suda yüzen boya kendin arar",
    "dönen semazen gibi döner zaman",
    "yok oluşta başlayan sonsuz yolculuk",
    "ses biter geriye yalnız iz kalır",
    "bir damla düşer suya alem değişir"
]


def uret_misra() -> str:
    """Tek satırlık tasavvufi/estetik bir mısra üretir."""
    if random.random() < 0.6:
        return random.choice(TEK_MISRALAR)
    else:
        ozne = random.choice(OZNELER)
        eylem = random.choice(EYLEMLER)
        return f"{ozne} {eylem}"


def generate_line() -> str:
    return uret_misra()


def uret() -> str:
    return uret_misra()


if __name__ == "__main__":
    for i in range(5):
        print(f"[{i+1}] {uret_misra()}")
