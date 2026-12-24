# Atelier (Atölye) — Sanat, Yazılım & Tasavvuf Platformu

> **"Kusursuz olmak zorunda değil — iz olmak zorunda.<br>Kaydedilemez, tekrar edilemez, sonsuz."**

![Atelier Stack](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![WebGL](https://img.shields.io/badge/WebGL-GPU%20Simulation-gold?style=for-the-badge&logo=webgl)
![Three.js](https://img.shields.io/badge/Three.js-Mandala-teal?style=for-the-badge&logo=three.js)
![Web Audio](https://img.shields.io/badge/Web%20Audio-53%20Koma%20Makam-red?style=for-the-badge)

**Atelier (Atölye)**; yazılım, geleneksel Türk/İslam sanatları (Semâ, Ebru, Tezhip), mikrotonal Osmanlı makam musikisi ve dijital felsefenin kesişiminde duran modüler bir sanat platformudur.

Canlı piyano doğaçlaması, mikrofon veya MIDI girdisini gerçek zamanlı işleyerek diske kaydedilmeyen, tekrar edilemeyen ve o ana özgü işitsel/görsel izler bırakır.

---

## 🏛️ Mimari & Modüller

Proje iki temel felsefi kutuptan oluşur:

1. **Geçici Katman ("Fenâ" / Anlık Akış):** Hiçbir verinin diske yazılmadığı, sadece bellek üzerinde akıp sayfa/oturum kapatılınca yok olan modüller.
2. **Kalıcı Katman ("Eser" / Somut İz):** Şiirden/metinden türetilen ve saklanabilen eserler.

```
                               ┌─────────────────────────────────────────┐
                               │  Atelier Master CLI (atelier.py)        │
                               └────────────────────┬────────────────────┘
                                                    │
                               ┌────────────────────┴────────────────────┐
                               ▼                                         ▼
                 ┌──────────────────────────┐               ┌──────────────────────────┐
                 │ atelier-core (Python)    │               │ gizli-defter (Python)    │
                 │ mikrofon/MIDI → Audio    │               │ AES/Fernet + SQLite      │
                 │ Capture → EventBus       │               │ Turtle-Walk Sigil        │
                 └─────────────┬────────────┘               └────────────┬─────────────┘
                               │ (ws://localhost:8765)                   │
         ┌─────────────────────┼─────────────────────┐                   │
         ▼                     ▼                     ▼                   ▼
    devir.html            ebru.html             sentez.html       sigil_galeri.html
 (Three.js Mandala)    (WebGL Fluid Sim)     (Master Birleşik Tuval) (HTML Sigil Galerisi)

  vird.html — Bağımsız (Web Audio API, 53-Koma Mikrotonalite + Yaşlanma Entropisi)
  tezhip.html — Bağımsız (Mısradan Deterministik SVG İllümine Desen)
```

---

## 🎨 Modül Galerisi

### 🌌 1. Atelier Synth (`sentez.html`) — Birleşik Sanat Ekranı
Ebru akışkan simülasyonunu arka planda, Devir sema parçacıklarını orta planda ve Vird mikrotonal zikir motorunu ses katmanında buluşturan master tuval.

### 🌀 2. Devir (`devir.html`) — Semâ & Piyano Mandala
Three.js tabanlı parçacık sistemi. Piyano vuruşlarıyla merkezden doğan sema kolları döner; tiz notalar hızlı, pes notalar ağır hareket eder. İz bırakıp mürekkep gibi yayılır ve kaybolur.

### 🌊 3. Ebru (`ebru.html`) — Makam Güdümlü GPU Akışkan Simülasyonu
WebGL Navier-Stokes GPU sıvı simülasyonu. Ses frekansları, **53 komalı Türk makam sistemine** göre inceltilmiş mikrotonal renklerle tuvale boya damlatır. Girdap (vorticity) ve sönümleme ayarları ile canlı PNG tablo çıktısı sunar.

### 🎵 4. Vird (`vird.html`) — Sonsuz Makam & Yaşlanma Entropisi
Web Audio API ile çalışan, hiç tekrar etmeyen ambient ses motoru. Uşşak, Rast, Hicaz, Nihavend, Hüseyni ve Segah makamlarındaki perdelerle ses üretir. Zamanla sistemi geri dönülemez şekilde yaşlandıran feromon hafızası ve filtre kararma entropisi barındırır.

### 📜 5. Tezhip (`tezhip.html`) — Mısradan Desen
Girilen mısrayı seed alarak Türkçe hece sayımına göre N-katlı simetrik rumi/hatai tezhip motifleri çizen SVG üreticisi. Aynısı girildiğinde aynı eseri yeniden üretir.

### 🔒 6. Gizli Defter & Sigil Galerisi (`gizli-defter/`)
Python + SQLite tabanlı şifreli günlük. Girilen metinler AES/Fernet ile şifrelenir; şifreli baytlardan türetilen rastgele gibi görünen ama deterministik "turtle-walk" sigil sembolleri oluşturulur. `sigil_galeri.html` üzerinden içerik ele vermeden sergilenebilir. Otomatik unutma ("fenâ") süresi ile eski notları silebilir.

---

## 🚀 Hızlı Başlangıç

### Kurulum

```bash
# Bağımlılıkları yükle
cd atelier-core
pip install -r requirements.txt

cd ../gizli-defter
pip install cryptography
```

### Çalıştırma (Master CLI)

Projenin kök dizinindeki `atelier.py` betiği üzerinden tüm modülleri yönetebilirsin:

```bash
# 1. Çekirdek WebSocket sunucusunu başlat ve Atölye Hub'ı aç:
python atelier.py core

# 2. Mikrofonsuz test modunda çalıştırmak için:
python atelier.py core --simulate

# 3. Ortam dip gürültüsünü otomatik kalibre etmek için:
python atelier.py core --calibrate

# 4. USB MIDI klavye desteğiyle çalıştırmak için:
python atelier.py core --midi

# 5. Gizli Defter Sigil Galerisini açmak için:
python atelier.py galeri

# 6. Gizli Defter'e şifreli giriş eklemek için:
python atelier.py defter add "bugün bir mısra duydu yüreğim..."

# 7. Mısradan Tezhip ürettirip tarayıcıda açmak için:
python atelier.py tezhip --misra "sükût uzadıkça derinleşir"
```

---

## 📜 Lisans & Telif

Atelier projesi Hüseyin Sami Arıcı'ya aittir tüm hakları saklıdır.
