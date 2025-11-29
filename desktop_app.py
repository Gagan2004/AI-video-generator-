import customtkinter as ctk
import threading
import sys
import os
import queue
from complete_pipeline import CompletePipeline
from bulk_video_generator import parse_topics_file
from PIL import Image

# --- Configuration & Theme ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

# Color Palette (Cyber/Modern)
COLORS = {
    "bg_dark": "#0f172a",        # Very dark blue/slate
    "bg_card": "#1e293b",        # Slightly lighter card bg
    "accent": "#38bdf8",         # Cyan/Sky blue
    "accent_hover": "#0ea5e9",   # Darker cyan
    "text_main": "#f8fafc",      # White-ish
    "text_sub": "#94a3b8",       # Gray
    "success": "#22c55e",        # Green
    "danger": "#ef4444",         # Red
    "console_bg": "#020617"      # Almost black
}

class ThreadSafeLogger:
    def __init__(self, log_queue):
        self.log_queue = log_queue

    def write(self, message):
        self.log_queue.put(message)

    def flush(self):
        pass

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window setup
        self.title("AI Video Studio Pro")
        self.geometry("1200x800")
        self.configure(fg_color=COLORS["bg_dark"])

        # Grid layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Initialize Pipeline
        self.pipeline = None
        self.original_stdout = sys.stdout
        self.original_stderr = sys.stderr
        
        # Logging Setup
        self.log_queue = queue.Queue()
        self.logger = ThreadSafeLogger(self.log_queue)
        
        # Start polling for logs
        self.after(100, self.check_log_queue)

        # UI Components
        self.create_sidebar()
        self.create_main_area()

    def check_log_queue(self):
        """Polls the queue for new log messages and updates the console."""
        try:
            while True:
                message = self.log_queue.get_nowait()
                self.update_console(message)
        except queue.Empty:
            pass
        finally:
            self.after(100, self.check_log_queue)

    def update_console(self, message):
        """Updates the active console."""
        # Update Single Video Console
        if hasattr(self, 'console_text'):
            self.console_text.configure(state="normal")
            self.console_text.insert("end", message)
            self.console_text.see("end")
            self.console_text.configure(state="disabled")
            
        # Update Bulk Console
        if hasattr(self, 'bulk_console'):
            self.bulk_console.configure(state="normal")
            self.bulk_console.insert("end", message)
            self.bulk_console.see("end")
            self.bulk_console.configure(state="disabled")

    def create_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=COLORS["bg_card"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(4, weight=1)

        # Logo / Title
        self.logo_label = ctk.CTkLabel(
            self.sidebar, 
            text="VIDEO\nSTUDIO AI", 
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=COLORS["accent"]
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(40, 30))

        # Navigation Buttons
        self.btn_single = self.create_nav_button("✨ Create Video", "Single Video", 1)
        self.btn_bulk = self.create_nav_button("📚 Bulk Generator", "Bulk Generate", 2)

        # Footer / Info
        self.version_label = ctk.CTkLabel(
            self.sidebar, 
            text="v2.0.0 Pro", 
            text_color=COLORS["text_sub"],
            font=ctk.CTkFont(size=12)
        )
        self.version_label.grid(row=5, column=0, padx=20, pady=20)

    def create_nav_button(self, text, value, row):
        btn = ctk.CTkButton(
            self.sidebar, 
            text=text, 
            command=lambda: self.select_tab(value),
            fg_color="transparent", 
            text_color=COLORS["text_main"],
            hover_color=COLORS["bg_dark"],
            anchor="w",
            height=50,
            font=ctk.CTkFont(size=16)
        )
        btn.grid(row=row, column=0, padx=10, pady=5, sticky="ew")
        return btn

    def create_main_area(self):
        # Tabview with hidden tabs (we control via sidebar)
        self.tabview = ctk.CTkTabview(
            self, 
            fg_color="transparent", 
            segmented_button_fg_color=COLORS["bg_card"],
            segmented_button_selected_color=COLORS["accent"],
            text_color=COLORS["text_main"]
        )
        self.tabview.grid(row=0, column=1, padx=30, pady=20, sticky="nsew")
        
        # Hide the tab buttons themselves to create a cleaner look
        self.tabview._segmented_button.grid_remove()

        self.tabview.add("Single Video")
        self.tabview.add("Bulk Generate")

        self.setup_single_video_tab()
        self.setup_bulk_video_tab()

    def setup_single_video_tab(self):
        tab = self.tabview.tab("Single Video")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(2, weight=1) # Console expands

        # Header
        header = ctk.CTkLabel(
            tab, 
            text="Create New Video", 
            font=ctk.CTkFont(family="Segoe UI", size=32, weight="bold"),
            text_color=COLORS["text_main"],
            anchor="w"
        )
        header.grid(row=0, column=0, padx=0, pady=(10, 20), sticky="w")

        # Content Container
        content = ctk.CTkFrame(tab, fg_color="transparent")
        content.grid(row=1, column=0, sticky="ew")
        content.grid_columnconfigure(0, weight=2)
        content.grid_columnconfigure(1, weight=1)

        # Left Column: Inputs
        left_col = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=15)
        left_col.grid(row=0, column=0, padx=(0, 20), pady=0, sticky="nsew")
        
        # Topic Input
        ctk.CTkLabel(left_col, text="What is your video about?", font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["accent"]).pack(padx=20, pady=(20, 5), anchor="w")
        self.topic_entry = ctk.CTkEntry(
            left_col, 
            placeholder_text="e.g., The future of artificial intelligence...",
            height=50,
            font=ctk.CTkFont(size=15),
            border_color=COLORS["bg_dark"],
            fg_color=COLORS["bg_dark"]
        )
        self.topic_entry.pack(padx=20, pady=(0, 20), fill="x")

        # Settings Grid
        settings_grid = ctk.CTkFrame(left_col, fg_color="transparent")
        settings_grid.pack(padx=20, pady=0, fill="x")
        settings_grid.grid_columnconfigure((0, 1), weight=1)

        # Style
        ctk.CTkLabel(settings_grid, text="Video Style", text_color=COLORS["text_sub"]).grid(row=0, column=0, sticky="w", pady=(0, 5))
        self.style_option = ctk.CTkOptionMenu(
            settings_grid, 
            values=["motivational", "educational", "entertaining"],
            fg_color=COLORS["bg_dark"],
            button_color=COLORS["accent"],
            button_hover_color=COLORS["accent_hover"]
        )
        self.style_option.grid(row=1, column=0, sticky="ew", padx=(0, 10))

        # Duration
        self.duration_label = ctk.CTkLabel(settings_grid, text="Duration: 60s", text_color=COLORS["text_sub"])
        self.duration_label.grid(row=0, column=1, sticky="w", pady=(0, 5))
        self.duration_slider = ctk.CTkSlider(
            settings_grid, 
            from_=15, to=180, 
            number_of_steps=11, 
            command=self.update_duration_label,
            button_color=COLORS["accent"],
            progress_color=COLORS["accent"]
        )
        self.duration_slider.set(60)
        self.duration_slider.grid(row=1, column=1, sticky="ew")

        # Videos per prompt
        ctk.CTkLabel(left_col, text="Visual Density (Videos per scene)", text_color=COLORS["text_sub"]).pack(padx=20, pady=(20, 5), anchor="w")
        self.vpp_slider = ctk.CTkSlider(
            left_col, 
            from_=1, to=5, 
            number_of_steps=4,
            button_color=COLORS["accent"],
            progress_color=COLORS["accent"]
        )
        self.vpp_slider.set(2)
        self.vpp_slider.pack(padx=20, fill="x")

        # Right Column: Actions & Toggles
        right_col = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=15)
        right_col.grid(row=0, column=1, sticky="nsew")

        self.slideshow_switch = ctk.CTkSwitch(
            right_col, 
            text="Slideshow Mode", 
            progress_color=COLORS["accent"],
            font=ctk.CTkFont(size=14)
        )
        self.slideshow_switch.pack(padx=20, pady=30)

        self.generate_btn = ctk.CTkButton(
            right_col, 
            text="GENERATE VIDEO", 
            command=self.start_generation_thread,
            height=60,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            font=ctk.CTkFont(size=18, weight="bold"),
            corner_radius=10
        )
        self.generate_btn.pack(padx=20, pady=(20, 20), fill="x", side="bottom")

        # Console Area
        console_frame = ctk.CTkFrame(tab, fg_color=COLORS["console_bg"], corner_radius=10)
        console_frame.grid(row=2, column=0, pady=(20, 0), sticky="nsew")
        console_frame.grid_columnconfigure(0, weight=1)
        console_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(console_frame, text="> SYSTEM LOG", font=ctk.CTkFont(family="Consolas", size=12), text_color=COLORS["text_sub"]).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        
        self.console_text = ctk.CTkTextbox(
            console_frame, 
            font=ctk.CTkFont(family="Consolas", size=12),
            fg_color="transparent",
            text_color="#33ff33" # Matrix green text
        )
        self.console_text.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")
        self.console_text.configure(state="disabled")

    def setup_bulk_video_tab(self):
        tab = self.tabview.tab("Bulk Generate")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        header = ctk.CTkLabel(
            tab, 
            text="Bulk Processing", 
            font=ctk.CTkFont(family="Segoe UI", size=32, weight="bold"),
            text_color=COLORS["text_main"],
            anchor="w"
        )
        header.grid(row=0, column=0, padx=0, pady=(10, 20), sticky="w")

        container = ctk.CTkFrame(tab, fg_color=COLORS["bg_card"], corner_radius=15)
        container.grid(row=1, column=0, sticky="nsew")
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(2, weight=1)

        info_frame = ctk.CTkFrame(container, fg_color="transparent")
        info_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        
        ctk.CTkLabel(info_frame, text="Batch Processing Queue", font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(info_frame, text="Reads from 'topics.txt'. Format: 'Topic - style'", text_color=COLORS["text_sub"]).pack(anchor="w")

        self.bulk_btn = ctk.CTkButton(
            container, 
            text="START BATCH JOB", 
            command=self.start_bulk_thread,
            height=50,
            fg_color=COLORS["success"],
            hover_color="#16a34a",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.bulk_btn.grid(row=1, column=0, padx=20, pady=10, sticky="ew")

        self.bulk_console = ctk.CTkTextbox(
            container, 
            fg_color=COLORS["console_bg"],
            text_color="#33ff33",
            font=ctk.CTkFont(family="Consolas", size=12)
        )
        self.bulk_console.grid(row=2, column=0, padx=20, pady=20, sticky="nsew")
        self.bulk_console.configure(state="disabled")

    def select_tab(self, name):
        self.tabview.set(name)
        
    def update_duration_label(self, value):
        self.duration_label.configure(text=f"Duration: {int(value)}s")

    def start_generation_thread(self):
        topic = self.topic_entry.get()
        if not topic:
            return
            
        self.generate_btn.configure(state="disabled", text="PROCESSING...", fg_color=COLORS["text_sub"])
        sys.stdout = self.logger
        sys.stderr = self.logger
        threading.Thread(target=self.run_generation, args=(topic,)).start()

    def run_generation(self, topic):
        try:
            if not self.pipeline:
                self.pipeline = CompletePipeline()
            
            self.pipeline.generate_complete_video(
                topic=topic,
                duration=int(self.duration_slider.get()),
                style=self.style_option.get(),
                videos_per_prompt=int(self.vpp_slider.get()),
                use_slideshow=bool(self.slideshow_switch.get())
            )
        except Exception as e:
            print(f"Error: {e}")
        finally:
            sys.stdout = self.original_stdout
            sys.stderr = self.original_stderr
            self.after(0, self.reset_ui)

    def reset_ui(self):
        self.generate_btn.configure(state="normal", text="GENERATE VIDEO", fg_color=COLORS["accent"])

    def start_bulk_thread(self):
        self.bulk_btn.configure(state="disabled", text="PROCESSING BATCH...")
        sys.stdout = self.logger
        sys.stderr = self.logger
        threading.Thread(target=self.run_bulk).start()

    def run_bulk(self):
        try:
            topics = parse_topics_file()
            if not topics:
                print("No topics found in topics.txt")
                return

            if not self.pipeline:
                self.pipeline = CompletePipeline()
                
            for i, item in enumerate(topics, 1):
                print(f"\n>>> PROCESSING JOB {i}/{len(topics)}: {item['topic']}")
                self.pipeline.generate_complete_video(
                    topic=item['topic'],
                    style=item['style'],
                    duration=30,
                    videos_per_prompt=1,
                    use_slideshow=False
                )
        except Exception as e:
            print(f"Bulk Error: {e}")
        finally:
            sys.stdout = self.original_stdout
            sys.stderr = self.original_stderr
            self.after(0, lambda: self.bulk_btn.configure(state="normal", text="START BATCH JOB"))

if __name__ == "__main__":
    app = App()
    app.mainloop()
