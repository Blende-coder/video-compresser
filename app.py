import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
from compressor import get_video_duration, calculate_bitrate, compress_video

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")  # "blue", "green", "dark-blue", etc.

class VideoCompressorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title('Video Compressor')
        self.geometry('430x520')
        self.resizable(False, False)
        self.configure(bg="#ededed")  # very slight off-white, still neutral

        # --- Card: fills almost entire window (no thick border padding) ---
        self.card_frame = ctk.CTkFrame(self, corner_radius=26, fg_color="#f7f8fa")
        self.card_frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.95, relheight=0.95)

        # --- Title ---
        title_font = ctk.CTkFont(size=22, weight="bold")
        self.title_label = ctk.CTkLabel(self.card_frame, text="Video Compressor", font=title_font)
        self.title_label.pack(pady=(22, 9))

        # --- Input Video Row ---
        row1 = ctk.CTkFrame(self.card_frame, fg_color="transparent")
        row1.pack(fill="x", padx=24, pady=(6, 8))
        label1 = ctk.CTkLabel(row1, text="Input Video:", font=ctk.CTkFont(size=14, weight="bold"), anchor="w", width=110)
        label1.pack(side="left")
        self.input_entry = ctk.CTkEntry(row1, width=184, height=36, corner_radius=12)
        self.input_entry.pack(side="left", padx=(8,8), fill="x", expand=True)
        browse1 = ctk.CTkButton(
            row1, text="📂", width=38, height=36, corner_radius=12, fg_color="#4291ef", text_color="white",
            command=self.browse_input
        )
        browse1.pack(side="left")

        # --- Output Video Row ---
        row2 = ctk.CTkFrame(self.card_frame, fg_color="transparent")
        row2.pack(fill="x", padx=24, pady=8)
        label2 = ctk.CTkLabel(row2, text="Output Video:", font=ctk.CTkFont(size=14, weight="bold"), anchor="w", width=110)
        label2.pack(side="left")
        self.output_entry = ctk.CTkEntry(row2, width=184, height=36, corner_radius=12)
        self.output_entry.pack(side="left", padx=(8,8), fill="x", expand=True)
        browse2 = ctk.CTkButton(
            row2, text="📂", width=38, height=36, corner_radius=12, fg_color="#4291ef", text_color="white",
            command=self.browse_output
        )
        browse2.pack(side="left")

        # --- Bitrate row ---
        row3 = ctk.CTkFrame(self.card_frame, fg_color="transparent")
        row3.pack(fill="x", padx=24, pady=8)
        label3 = ctk.CTkLabel(row3, text="Target Bitrate (kbps):", font=ctk.CTkFont(size=14, weight="bold"), anchor="w", width=170)
        label3.pack(side="left")
        self.bitrate_entry = ctk.CTkEntry(row3, width=82, height=36, corner_radius=12)
        self.bitrate_entry.pack(side="right")
        self.bitrate_entry.insert(0, "1000")

        # --- Slider for Bitrate ---
        self.bitrate_slider = ctk.CTkSlider(self.card_frame, from_=100, to=5000, number_of_steps=49, command=self.slider_changed, height=18)
        self.bitrate_slider.set(1000)
        self.bitrate_slider.pack(padx=42, pady=(2,10), fill="x")
        self.bitrate_entry.bind("<KeyRelease>", self.entry_changed)

        # --- Target Size (MB) ---
        size_label = ctk.CTkLabel(self.card_frame, text="Target Size (MB):", font=ctk.CTkFont(size=14, weight="bold"), anchor="w")
        size_label.pack(anchor="w", padx=34, pady=(8,0))
        self.size_entry = ctk.CTkEntry(self.card_frame, width=160, height=36, corner_radius=12)
        self.size_entry.pack(fill="x", padx=34, pady=(2,14))

        # --- Progress Bar ---
        self.progress = ctk.CTkProgressBar(self.card_frame, height=12, progress_color="#4291ef", corner_radius=6)
        self.progress.set(0)
        self.progress.pack(fill="x", padx=26, pady=(14,8))
        self.progress.pack_forget()

        # --- Compress Button ---
        self.compress_btn = ctk.CTkButton(
            self.card_frame, text="Compress Video", width=260, height=48, corner_radius=22,
            font=ctk.CTkFont(size=18, weight="bold"), fg_color="#4291ef", hover_color="#2563eb",
            command=self.start_compression_thread
        )
        self.compress_btn.pack(pady=(12, 8))

    def browse_input(self):
        fname = filedialog.askopenfilename()
        if fname:
            self.input_entry.delete(0, "end")
            self.input_entry.insert(0, fname)

    def browse_output(self):
        fname = filedialog.asksaveasfilename(defaultextension='.mp4')
        if fname:
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, fname)

    def slider_changed(self, value):
        val = int(round(float(value)))
        self.bitrate_entry.delete(0, "end")
        self.bitrate_entry.insert(0, str(val))

    def entry_changed(self, event=None):
        val = self.bitrate_entry.get()
        try:
            v = int(val)
            self.bitrate_slider.set(v)
        except:
            pass  # ignore bad input

    def start_compression_thread(self):
        input_path = self.input_entry.get()
        output_path = self.output_entry.get()
        target_size = self.size_entry.get().strip()
        bitrate = self.bitrate_entry.get()

        if not input_path or not output_path or (not bitrate and not target_size):
            messagebox.showwarning("Input Error", "Please provide input, output, and either bitrate or target size.")
            return

        self.progress.pack(fill="x", padx=26, pady=(14,8))
        self.progress.set(0)
        self.compress_btn.configure(state="disabled")

        def compression_task():
            try:
                duration = get_video_duration(input_path)
                use_bitrate = bitrate

                if target_size:
                    try:
                        size_val = float(target_size)
                        bitrate_val = calculate_bitrate(size_val, duration)
                        use_bitrate = str(bitrate_val)
                        self.bitrate_entry.delete(0, "end")
                        self.bitrate_entry.insert(0, str(bitrate_val))
                        self.bitrate_slider.set(float(bitrate_val))
                    except Exception:
                        messagebox.showerror("Input Error", "Invalid target size value.")
                        return
                compress_video(input_path, output_path, use_bitrate + "k", self.update_progress)
                messagebox.showinfo("Success", f"Compressed video saved as {output_path}.")
            except Exception as e:
                messagebox.showerror("Error", str(e))
            finally:
                self.progress.pack_forget()
                self.compress_btn.configure(state="normal")

        threading.Thread(target=compression_task, daemon=True).start()

    def update_progress(self, percent):
        self.progress.set(percent / 100)
        self.update_idletasks()

if __name__ == "__main__":
    app = VideoCompressorApp()
    app.mainloop()