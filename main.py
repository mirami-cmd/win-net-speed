import tkinter as tk
from tkinter import ttk
import threading
import time
import urllib.request
import socket

class NetSpeed:
    TEST_URL = "https://speed.cloudflare.com/__down?bytes=10000000"
    TEST_SIZE = 10 * 1024 * 1024

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Network Speed Test")
        self.root.geometry("400x300")
        self.root.resizable(False, False)

        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        title = ttk.Label(main_frame, text="Internet Speed Test", font=("", 14, "bold"))
        title.pack(pady=10)

        self.status_label = ttk.Label(main_frame, text="Click 'Start Test'", font=("", 10))
        self.status_label.pack(pady=10)

        info_frame = ttk.LabelFrame(main_frame, text="Results", padding="15")
        info_frame.pack(fill=tk.BOTH, expand=True)

        self.download_label = ttk.Label(info_frame, text="Download: -- Mbps", font=("", 12))
        self.download_label.pack(pady=5)

        self.upload_label = ttk.Label(info_frame, text="Upload: -- Mbps", font=("", 12))
        self.upload_label.pack(pady=5)

        self.ping_label = ttk.Label(info_frame, text="Ping: -- ms", font=("", 12))
        self.ping_label.pack(pady=5)

        self.progress = ttk.Progressbar(main_frame, mode="indeterminate")
        self.progress.pack(fill=tk.X, pady=10)

        self.start_btn = ttk.Button(main_frame, text="Start Test", command=self.start_test)
        self.start_btn.pack(pady=10)

    def start_test(self):
        self.start_btn.config(state="disabled")
        self.status_label.config(text="Testing...")
        self.download_label.config(text="Download: testing...")
        self.upload_label.config(text="Upload: testing...")
        self.ping_label.config(text="Ping: testing...")
        self.progress.start()

        thread = threading.Thread(target=self._run_test, daemon=True)
        thread.start()

    def _run_test(self):
        try:
            ping = self._measure_ping()
            self.root.after(0, lambda: self.ping_label.config(text=f"Ping: {ping:.0f} ms"))

            download = self._measure_speed(self.TEST_URL, is_upload=False)
            self.root.after(0, lambda: self.download_label.config(text=f"Download: {download:.1f} Mbps"))

            # Use a small upload test
            upload_url = "https://speed.cloudflare.com/__up"
            upload = self._measure_upload_speed(upload_url)
            self.root.after(0, lambda: self.upload_label.config(text=f"Upload: {upload:.1f} Mbps"))

            self.root.after(0, lambda: self.status_label.config(text="Test complete!"))
        except Exception as e:
            self.root.after(0, lambda: self.status_label.config(text=f"Error: {str(e)[:50]}"))

        self.root.after(0, self.progress.stop)
        self.root.after(0, lambda: self.start_btn.config(state="normal"))

    def _measure_ping(self):
        try:
            start = time.time()
            urllib.request.urlopen("https://cloudflare.com", timeout=5)
            return (time.time() - start) * 1000
        except:
            return 0

    def _measure_speed(self, url, is_upload=False):
        try:
            start = time.time()
            response = urllib.request.urlopen(url, timeout=30)
            total = 0
            while True:
                chunk = response.read(65536)
                if not chunk:
                    break
                total += len(chunk)

            elapsed = time.time() - start
            if elapsed > 0:
                return (total * 8) / (elapsed * 1_000_000)
            return 0
        except Exception as e:
            raise e

    def _measure_upload_speed(self, url):
        try:
            data = b"x" * (1 * 1024 * 1024)
            start = time.time()
            req = urllib.request.Request(url, data=data, method="POST")
            response = urllib.request.urlopen(req, timeout=30)
            elapsed = time.time() - start
            if elapsed > 0:
                return (len(data) * 8) / (elapsed * 1_000_000)
            return 0
        except:
            return 0

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    NetSpeed().run()
