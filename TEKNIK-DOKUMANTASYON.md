# Atelier — Derin Teknik Dokümantasyon

Bu belge, **Atelier** platformunun altında yatan algoritmaları, matematiksel modelleri, grafik shader'larını, ses sentez sistemini, canlı gösterim modlarını ve kriptografik mimariyi detaylandırmaktadır.

---

## 1. Çekirdek Sinyalleşme ve EventBus Mimarisi

Çekirdek (`atelier-core/`), senkron/asenkron iş parçacıklarından oluşan modüler bir Pub/Sub event bus mimarisine sahiptir.

```
+------------------+      +-------------------+
| AudioCapture     | ---> | EventBus          |
| (PyAudio/sounddev)|     | (pub-sub, in-mem) |
+------------------+      +---------+---------+
                                    |
+------------------+                v
| MidiCapture      | ---> +-------------------+      WebSocket      +-------------------+
| (mido/rtmidi)    |      | WebSocketBridge   | ==================> | WebGL Client      |
+------------------+      | (port 8765)       |                     | (Three.js/Canvas) |
                          +-------------------+                     +-------------------+
```

### Olay (Event) JSON Şeması

WebSocket üzerinden yayınlanan her olay aşağıdaki formattadır:

```json
{
  "type": "note_onset",
  "payload": {
    "pitch_hz": 440.0,
    "velocity": 0.85,
    "midi_note": 69
  },
  "timestamp": 1723324800.123
}
```

#### Olay Tipleri:
- `audio_frame`: Her ~46ms ses bloğunda yayınlanır (`{ "rms": float, "pitch_hz": float | null }`).
- `note_onset`: Yeni bir nota vuruşu algılandığında veya MIDI tuşuna basıldığında yayınlanır (`{ "pitch_hz": float, "velocity": float }`).
- `breath_cycle`: Nefes dedektörü faz değiştirdiğinde yayınlanır (`{ "phase": "inhale" | "exhale", "depth": float, "bpm": float }`).

---

## 2. Ses Analizi ve Kalibrasyon Algoritması

### A. Temel Frekans (Pitch) Tespiti
Yüksek CPU yükü getiren ağır derin öğrenme modelleri yerine, hafif autocorrelation (öz-ilişki) algoritması kullanılır:

$$\text{Autocorr}(\tau) = \sum_{n} x[n] \cdot x[n+\tau]$$

Frekans aralığı pes sesler (60 Hz) ile tiz sesler (2000 Hz) arasında sınırlandırılır. $\text{Autocorr}(\tau)$ dizisindeki maksimum tepe noktası ($\tau_{\text{peak}}$) bulunarak temel frekans hesaplanır:

$$f_0 = \frac{f_s}{\tau_{\text{peak}}}$$

### B. Vuruş (Onset) Tespiti: Spectral Flux
Yeni bir notanın basılıp basılmadığını anlamak için ardışık spektrumlar arasındaki pozitif fark (Spectral Flux) hesaplanır:

$$\text{Flux} = \sum_{k} \max\Big(|X_{\text{current}}[k]| - |X_{\text{prev}}[k]|, \; 0\Big)$$

Eğer $\text{Flux} > \text{ONSET\_THRESHOLD}$ ise `note_onset` tetiklenir.

---

## 3. WebGL GPU Akışkanlar Mekaniği (Ebru Simülasyonu)

`ebru.html` ve `sentez.html`, Navier-Stokes sıkıştırılamaz akışkan denklemlerini GPU parçacık shader'ları üzerinde çözer:

$$\frac{\partial \mathbf{u}}{\partial t} + (\mathbf{u} \cdot \nabla)\mathbf{u} = -\frac{1}{\rho}\nabla p + \nu \nabla^2 \mathbf{u} + \mathbf{f}$$

$$\nabla \cdot \mathbf{u} = 0 \quad (\text{Sıkıştırılamazlık Şartı})$$

### Shader Adımları:
1. **Advection (Taşınım):** Hız ve renk alanlarının bir önceki zaman adımındaki konuma göre geriye doğru taşınması (Semi-Lagrangian advection).
2. **Curl & Vorticity Confinement:** Sıvı içindeki küçük girdapları canlı tutmak için rotasyonel kuvvet eklenmesi:
   $$\mathbf{w} = \nabla \times \mathbf{u}$$
3. **Divergence (Iraksama):** Hız alanındaki hacim değişiminin hesaplanması.
4. **Jacobi Pressure Iteration:** Basınç alanının Poisson denklemi ile 20 iterasyonda çözülmesi.
5. **Gradient Subtract:** Hız alanından basınç gradyanı çıkarılarak sıvının sıkıştırılamaz hale getirilmesi:
   $$\mathbf{u}_{\text{yeni}} = \mathbf{u} - \nabla p$$

---

## 4. Projeksiyon / Canlı Performans Modu

`sentez.html` ekranında sergi ve canlı sahne performansları için **Projeksiyon Modu** entegre edilmiştir:
- **Tetikleyici:** Klavyede **'P'** veya **'p'** tuşuna basıldığında veya arayüzdeki `🖥️ Projeksiyon Modu` butonuna tıklandığında aktif olur.
- **Çalışma Prensibi:** `body.projection-mode` sınıfı eklenerek `#header-hud`, `#controls-panel` ve `#footer-note` pencereleri 0.5 saniyelik pürüzsüz bir opaklık geçişiyle (`opacity: 0`) gizlenir.
- **Geri Dönüş:** Tekrar **'P'**, **'Esc'** tuşuna basılarak veya ekrana tıklanarak kontrol panelleri geri getirilebilir.

---

## 5. 53 Koma Türk Makam Musikisi Matematik Modeli

Geleneksel Türk Musikisinde bir oktav 12 eşit parçaya değil, **53 eşit komaya** bölünür (Arel-Ezgi-Uzdilek sistemi):

$$\text{Cents Per Koma} = \frac{1200}{53} \approx 22.6415 \text{ cent}$$

Karar perdesi (durak) $A_3 = 220\text{ Hz}$ kabul edilerek, çalınan her frekansın koma indeksi hesaplanır:

$$\text{Cents} = 1200 \cdot \log_2\left(\frac{f}{f_{\text{karar}}}\right)$$

$$\text{Koma İndeksi} = \left\lfloor \frac{\text{Cents}}{\text{Cents Per Koma}} \right\rceil \pmod{53}$$

Bu koma indeksi, Osmanlı/İznik paletindeki (Lâl $\rightarrow$ Varak $\rightarrow$ Çini $\rightarrow$ Mor) döngüsel renk gradyanına birebir haritalanır.

---

## 6. Web Audio Sentez & Entropi/Yaşlanma Mimarisi

`vird.html`, mikrotonal üretken ses sentezini zamanla geri dönülmez şekilde sönümleyen iki katmanlı bir entropi modeliyle çalıştırır:

1. **Feromon Hafızası ($w_d$):** Çalınan her makam perdesi kendi ağırlığını güçlendirir, kullanılmayanlar sönümlenir:
   $$w_d(t+1) = w_d(t) \cdot 0.995 + 0.35$$
2. **Sistem Yaşı ve Yorgunluk Faktörü ($\gamma$):** Sayfa açık kaldıkça toplam çalınan nota sayısı ($N$) artar. Yorgunluk faktörü tek yönlü doyumlu bir eğri izler:
   $$\gamma(N) = \frac{N}{N + 400} \in [0, 1)$$
   - Low-pass filtre tavanı kararır: $f_{\text{cutoff}} = f_{\text{base}} \cdot (1 - 0.55 \cdot \gamma)$
   - Reverb oranı artar: Ses kendi yankısında boğulur.
   - Nota aralıkları yavaşlar: $\Delta t_{\text{gap}} = \Delta t_{\text{base}} \cdot (1 + 0.6 \cdot \gamma)$

---

## 7. Gizli Defter: Fernet AES-128 & Canlı Animasyonlu Turtle-Walk Sigil Algoritması

`gizli-defter/`, maksimum gizlilik ilkesine dayanır.

### A. Şifreleme Akışı
1. Kullanıcı parolasından 480.000 iterasyonlu PBKDF2-HMAC-SHA256 ile 256-bit anahtar türetilir.
2. Metin Fernet (AES-128-CBC + HMAC-SHA256) ile şifrelenir.

### B. Vektörel Turtle-Walk Sigil & Çizim Animasyonu
1. Şifrelenmiş anlamsız ciphertext baytları $(b_0, b_1, b_2, \dots)$ çiftler halinde okunur.
2. Merkezden başlanarak her bayt çifti bir açısal dönüş ($\Delta \theta$) ve adım uzunluğu ($L$) belirler:
   $$\Delta \theta = \left(\frac{b_{2i}}{255}\right) \cdot 340^{\circ} - 170^{\circ}$$
   $$L = 6 + \left(\frac{b_{2i+1}}{255}\right) \cdot L_{\max}$$
3. Üretilen `<path>` elemanına `stroke-dasharray: 2500` ve CSS `@keyframes drawSigil` çizim animasyonu tanımlanır. Sigil galerisi açıldığında altın renkli çizgi yolu ekranda 2.5 saniyede canlı olarak çizilir.
