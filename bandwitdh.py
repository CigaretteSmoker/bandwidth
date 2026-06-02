import sys
import time
import psutil
import customtkinter as ctk

# =====================================================================
# 1. CORE LOGIC LAYER (Worker System)
# =====================================================================
class SystemMonitorWorker:
    """
    Kelas Worker bertanggung jawab untuk mengambil data metrik sistem 
    (CPU, Memory, Network) langsung dari Windows OS menggunakan psutil.
    """
    def __init__(self):
        # Inisialisasi data jaringan awal untuk mendapatkan titik acuan delta (t0)
        try:
            initial_net = psutil.net_io_counters()
            self.last_bytes_sent = initial_net.bytes_sent
            self.last_bytes_recv = initial_net.bytes_recv
        except Exception:
            self.last_bytes_sent = 0
            self.last_bytes_recv = 0
            
        self.last_time = time.time()

    def get_metrics(self) -> dict:
        """
        Mengambil metrics terbaru dan menghitung kecepatan jaringan berdasarkan delta waktu.
        Returns dict berisi status sukses beserta nilai metrik sistem.
        """
        try:
            current_time = time.time()
            elapsed_time = current_time - self.last_time
            
            # Antisipasi pembagian dengan nol jika loop berjalan terlalu cepat
            if elapsed_time <= 0:
                elapsed_time = 1.0

            # 1. Hitung Penggunaan CPU & Memory
            # interval=None memastikan psutil tidak memblokir thread utama UI
            cpu_usage = psutil.cpu_percent(interval=None)
            memory_info = psutil.virtual_memory()
            memory_usage = memory_info.percent

            # 2. Hitung Kecepatan Jaringan (Upload / Download)
            current_net = psutil.net_io_counters()
            
            bytes_sent = current_net.bytes_sent - self.last_bytes_sent
            bytes_recv = current_net.bytes_recv - self.last_bytes_recv

            # Kalkulasi kecepatan riil (Bytes per detik)
            upload_speed = bytes_sent / elapsed_time
            download_speed = bytes_recv / elapsed_time

            # Simpan status saat ini sebagai acuan untuk iterasi detik berikutnya
            self.last_bytes_sent = current_net.bytes_sent
            self.last_bytes_recv = current_net.bytes_recv
            self.last_time = current_time

            return {
                "success": True,
                "cpu": cpu_usage,
                "memory": memory_usage,
                "upload": upload_speed,
                "download": download_speed,
                "ram_total_gb": round(memory_info.total / (1024 ** 3), 2),
                "ram_used_gb": round(memory_info.used / (1024 ** 3), 2)
            }
        except Exception as e:
            # Error handling jika terjadi kegagalan pembacaan hardware/OS sandbox
            return {
                "success": False,
                "error": str(e),
                "cpu": 0.0,
                "memory": 0.0,
                "upload": 0.0,
                "download": 0.0,
                "ram_total_gb": 0.0,
                "ram_used_gb": 0.0
            }

    @staticmethod
    def format_speed(bytes_per_sec: float) -> str:
        """
        Mengubah satuan bytes menjadi format yang manusiawi (KB/s atau MB/s).
        """
        kb = bytes_per_sec / 1024
        if kb >= 1024:
            mb = kb / 1024
            return f"{mb:.2f} MB/s"
        return f"{kb:.2f} KB/s"


# =====================================================================
# 2. PRESENTATION LAYER (UI Components)
# =====================================================================
class MetricCard(ctk.CTkFrame):
    """
    Komponen UI Reusable berupa Card untuk menampilkan masing-masing metrik secara modular.
    """
    def __init__(self, master, title: str, unit: str, progress_color: str, **kwargs):
        super().__init__(master, corner_radius=12, fg_color=("#F0F2F5", "#1E293B"), **kwargs)
        
        self.grid_columnconfigure(0, weight=1)
        
        # Label Judul Kategori Metrik
        self.title_label = ctk.CTkLabel(
            self, text=title, font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=("#64748B", "#94A3B8")
        )
        self.title_label.grid(row=0, column=0, padx=15, pady=(12, 2), sticky="w")
        
        # Label Nilai Utama
        self.value_label = ctk.CTkLabel(
            self, text=f"0.0 {unit}", font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold")
        )
        self.value_label.grid(row=1, column=0, padx=15, pady=(0, 5), sticky="w")
        
        # Progress Bar Visual Penunjuk Beban
        self.progress_bar = ctk.CTkProgressBar(self, progress_color=progress_color, height=8)
        self.progress_bar.grid(row=2, column=0, padx=15, pady=(0, 15), sticky="ew")
        self.progress_bar.set(0.0)

    def update_values(self, display_text: str, progress_value: float):
        """
        Memperbarui komponen teks nilai dan posisi progress bar secara aman.
        """
        self.value_label.configure(text=display_text)
        # Batasi nilai progress bar antara 0.0 dan 1.0 agar tidak terjadi glitch visual
        clamped_progress = max(0.0, min(1.0, progress_value))
        self.progress_bar.set(clamped_progress)


class MainApplication(ctk.CTk):
    """
    Window Utama Aplikasi Performance Monitor Pro.
    """
    def __init__(self):
        super().__init__()
        
        # Konfigurasi Window Utama Windows Desktop
        self.title("Commercial System Monitor Pro")
        self.geometry("680x420")
        self.resizable(False, False)
        
        # Atur tema bawaan premium (Dark Mode)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Inisialisasi engine worker logika
        self.worker = SystemMonitorWorker()
        
        # Membangun tata letak UI komponen
        self._build_ui()
        
        # Memulai loop update otomatis secara berkala (Setiap 1000 milidetik / 1 detik)
        self.update_metrics_loop()

    def _build_ui(self):
        # Konfigurasi Master Grid Layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        # Header Section Aplikasi
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, columnspan=2, padx=20, pady=20, sticky="ew")
        
        self.app_title = ctk.CTkLabel(
            self.header_frame, text="SYSTEM PERFORMANCE MONITOR", 
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold")
        )
        self.app_title.pack(side="left")
        
        self.status_indicator = ctk.CTkLabel(
            self.header_frame, text="● LIVE STATUS", 
            text_color="#10B981", font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold")
        )
        self.status_indicator.pack(side="right")

        # Baris Kesatu: CPU & Memory Cards
        self.cpu_card = MetricCard(self, title="CPU USAGE", unit="%", progress_color="#3B82F6")
        self.cpu_card.grid(row=1, column=0, padx=(20, 10), pady=10, sticky="nsew")
        
        self.ram_card = MetricCard(self, title="MEMORY (RAM)", unit="%", progress_color="#10B981")
        self.ram_card.grid(row=1, column=1, padx=(10, 20), pady=10, sticky="nsew")

        # Baris Kedua: Download & Upload Cards
        self.download_card = MetricCard(self, title="DOWNLOAD SPEED", unit="KB/s", progress_color="#8B5CF6")
        self.download_card.grid(row=2, column=0, padx=(20, 10), pady=10, sticky="nsew")
        
        self.upload_card = MetricCard(self, title="UPLOAD SPEED", unit="KB/s", progress_color="#F59E0B")
        self.upload_card.grid(row=2, column=1, padx=(10, 20), pady=10, sticky="nsew")
        
        # Footer / Info Label Console
        self.footer_label = ctk.CTkLabel(
            self, text="Platform: Windows OS | Refresh Rate: 1.0s", 
            font=ctk.CTkFont(family="Segoe UI", size=11), text_color="#64748B"
        )
        self.footer_label.grid(row=3, column=0, columnspan=2, pady=(15, 10))

    def update_metrics_loop(self):
        """
        Fungsi event loop Tkinter untuk sinkronisasi pengambilan data data hardware
        ke UI tanpa menghambat responsivitas (blocking) window aplikasi.
        """
        metrics = self.worker.get_metrics()
        
        if metrics["success"]:
            # Kembalikan warna teks status ke hijau normal
            self.status_indicator.configure(text="● LIVE STATUS", text_color="#10B981")
            
            # Perbarui metrik CPU
            self.cpu_card.update_values(
                display_text=f"{metrics['cpu']:.1f} %", 
                progress_value=metrics["cpu"] / 100.0
            )
            
            # Perbarui metrik Memory / RAM beserta kapasitas aktualnya
            ram_text = f"{metrics['memory']:.1f} % ({metrics['ram_used_gb']} / {metrics['ram_total_gb']} GB)"
            self.ram_card.update_values(
                display_text=ram_text, 
                progress_value=metrics["memory"] / 100.0
            )
            
            # Perbarui data Jaringan Network.
            # Skala progress bar dinamis diproyeksikan dengan batas atas estimasi sebesar 10MB/s
            max_estimated_speed = 10 * 1024 * 1024 
            
            formatted_down = SystemMonitorWorker.format_speed(metrics["download"])
            self.download_card.update_values(
                display_text=formatted_down,
                progress_value=metrics["download"] / max_estimated_speed
            )
            
            formatted_up = SystemMonitorWorker.format_speed(metrics["upload"])
            self.upload_card.update_values(
                display_text=formatted_up,
                progress_value=metrics["upload"] / max_estimated_speed
            )
        else:
            # Mengubah status visual jika os hardware mengembalikan nilai kegagalan
            self.status_indicator.configure(text="● ERROR READING HARDWARE", text_color="#EF4444")
            self.footer_label.configure(text=f"Log Error: {metrics.get('error')}", text_color="#EF4444")
            
        # Jadwalkan fungsi rekursif pembaruan ini kembali setelah waktu 1 detik terlampaui
        self.after(1000, self.update_metrics_loop)


# =====================================================================
# 3. ENTRY POINT SYSTEM
# =====================================================================
def main():
    """
    Titik masuk utama eksekusi program.
    Memastikan proteksi platform hanya berjalan eksklusif pada sistem operasi Windows.
    """
    if sys.platform != "win32":
        print("[CRITICAL ERROR] Aplikasi ini dikonfigurasi khusus untuk berjalan di lingkungan Windows.")
        sys.exit(1)
        
    try:
        app = MainApplication()
        app.mainloop()
    except KeyboardInterrupt:
        print("\nAplikasi dihentikan dengan aman oleh pengguna.")
        sys.exit(0)
    except Exception as e:
        print(f"[UNHANDLED EXCEPTION] Terjadi kegagalan fatal pada sistem: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
