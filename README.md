```markdown
# 📊 System Performance Monitor Pro

[![Platform: Windows](https://img.shields.io/badge/platform-Windows-blue.svg?style=flat-square)](https://www.microsoft.com/windows)
[![Python: 3.10+](https://img.shields.io/badge/python-3.10+-3776AB.svg?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

**System Performance Monitor Pro** adalah aplikasi desktop Windows berbasis Python yang dirancang untuk memantau metrik performa perangkat keras secara *real-time*. Dengan antarmuka *Dark Mode* yang modern dan premium, aplikasi ini mendeteksi penggunaan CPU, konsumsi memori (RAM), serta kecepatan lalu lintas jaringan (*upload* & *download*) secara akurat tanpa membebani kinerja komputer Anda.

---

## ✨ Fitur Utama

* **⚡ Real-Time Monitoring:** Pembaruan data performa sistem secara presisi setiap 1,0 detik.
* **🖥️ Modern UI/UX:** Desain antarmuka berbasis *CustomTkinter* bergaya premium, bersih, dan responsif.
* **📉 Network Traffic Delta:** Menghitung kecepatan *upload* dan *download* riil dalam satuan KB/s atau MB/s, bukan sekadar menampilkan total akumulasi data.
* **💾 Low Resource Overhead:** Pengambilan sampel data menggunakan fungsi *non-blocking* sehingga konsumsi CPU dan RAM aplikasi sangat rendah.
* **🛡️ Robust Error Handling:** Aplikasi tetap stabil dan menampilkan indikator visual jika terjadi kegagalan pembacaan *hardware space* atau masalah jaringan.

---

## 🛠️ Persyaratan Sistem

* **Sistem Operasi:** Windows 10 atau Windows 11 (64-bit).
* **Python Version:** Python 3.10 atau versi yang lebih baru.

---

## 🚀 Memulai (Panduan Pengembangan)

Ikuti langkah-langkah di bawah ini untuk menjalankan aplikasi langsung dari kode sumber di komputer Anda:

### 1. Kloning Repositori
```bash
git clone [https://github.com/username](https://github.com/username) Anda/nama-repositori.git
cd nama-repositori

```

### 2. Buat & Aktifkan Virtual Environment (Direkomendasikan)

```bash
python -m venv venv
venv\Scripts\activate

```

### 3. Instal Dependensi

Instal pustaka pihak ketiga yang diperlukan untuk menjembatani interface grafis dan modul pembaca OS:

```bash
pip install customtkinter psutil

```

### 4. Jalankan Aplikasi

```bash
python bandwithmonitor.py

```

---

## 📦 Cara Rilis Menjadi File Executable (.exe)

Anda dapat membungkus kode Python ini menjadi satu file binary `.exe` mandiri agar bisa dijalankan di komputer pengguna lain tanpa perlu menginstal Python terlebih dahulu.

1. Instal **PyInstaller**:
```bash
pip install pyinstaller

```


2. Jalankan perintah kompilasi produksi berikut:
```bash
pyinstaller --noconsole --onefile --name="SystemMonitorPro" bandwithmonitor.py

```


3. Ambil file siap pakai Anda di dalam folder **`dist/SystemMonitorPro.exe`**.

---

## 📐 Arsitektur Proyek

Aplikasi ini mengadopsi prinsip *Separation of Concerns* (SoC) meskipun ditulis dalam satu file tunggal untuk kemudahan distribusi:

```mermaid
graph TD
    A[Windows OS Kernel] -->|psutil API| B[SystemMonitorWorker - Logic Layer]
    B -->|Data Stream Object| C[MetricCard - Reusable UI Component]
    C -->|Render Engine| D[MainApplication - Tkinter Window]

```

* **Core Logic Layer (`SystemMonitorWorker`):** Berinteraksi langsung dengan API kernel Windows untuk menghitung delta matematika *byte* jaringan dan status memori.
* **Presentation Layer (`MetricCard` & `MainApplication`):** Mengelola siklus penataan komponen UI visual secara asinkron menggunakan *internal event clock* `.after()` milik Tkinter.

---

## 📄 Lisensi

Proyek ini dilisensikan di bawah **MIT License** - Lihat file [LICENSE](https://www.google.com/search?q=LICENSE) untuk detail lebih lanjut. Hak cipta sepenuhnya terbuka untuk dimodifikasi atau dijual kembali sebagai produk komersial.

---

## 🤝 Kontribusi

Kontribusi, pelaporan *bug*, dan pengajuan fitur (*feature request*) sangat dipersilakan!

1. Fork repositori ini.
2. Buat branch fitur baru (`git checkout -b fitur/FiturKeren`).
3. Commit perubahan Anda (`git commit -m 'Menambahkan fitur keren'`).
4. Push ke branch tersebut (`git push origin fitur/FiturKeren`).
5. Buat sebuah *Pull Request*.

```

```
