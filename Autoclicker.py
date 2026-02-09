import customtkinter as ctk
import threading
import time
from pynput.mouse import Button, Controller
from pynput import keyboard

# Configuration for High DPI displays
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class AutoClickerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("High-Performance Global Autoclicker")
        self.geometry("400x450")
        self.resizable(False, False)

        # Variables
        self.cps_var = ctk.DoubleVar(value=10.0)
        self.is_clicking = False
        self.hotkey = keyboard.Key.f6
        self.hotkey_text = ctk.StringVar(value="F6")
        self.waiting_for_hotkey = False
        
        # Mouse Controller
        self.mouse = Controller()

        # UI Layout
        self.create_widgets()

        # Threads
        self.click_thread = threading.Thread(target=self.clicking_loop, daemon=True)
        self.click_thread.start()

        self.listener = keyboard.Listener(on_press=self.on_key_press)
        self.listener.start()

    def create_widgets(self):
        # Title
        self.label_title = ctk.CTkLabel(self, text="Autoclicker Pro", font=("Roboto", 24, "bold"))
        self.label_title.pack(pady=20)

        # Status Indicator
        self.status_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.status_frame.pack(pady=5)
        self.status_label = ctk.CTkLabel(self.status_frame, text="STATUS:", font=("Roboto", 14))
        self.status_label.pack(side="left", padx=5)
        self.status_indicator = ctk.CTkLabel(self.status_frame, text="STOPPED", text_color="#ff5555", font=("Roboto", 14, "bold"))
        self.status_indicator.pack(side="left")

        # Tab View
        self.tabview = ctk.CTkTabview(self, width=360, height=250)
        self.tabview.pack(pady=20)
        self.tabview.add("Clicker")
        self.tabview.add("Settings")

        # --- Clicker Tab ---
        self.setup_clicker_tab()

        # --- Settings Tab ---
        self.setup_settings_tab()

    def setup_clicker_tab(self):
        tab = self.tabview.tab("Clicker")
        
        # CPS Controls
        ctk.CTkLabel(tab, text="Clicks Per Second (CPS)", font=("Roboto", 14)).pack(pady=(20, 5))
        
        self.cps_entry = ctk.CTkEntry(tab, textvariable=self.cps_var, width=80, justify="center")
        self.cps_entry.pack(pady=5)
        self.cps_entry.bind("<Return>", self.update_slider_from_entry)
        self.cps_entry.bind("<FocusOut>", self.update_slider_from_entry)

        self.cps_slider = ctk.CTkSlider(tab, from_=0.1, to=5000, variable=self.cps_var, number_of_steps=49999, command=self.update_entry_from_slider)
        self.cps_slider.pack(pady=10, padx=20, fill="x")

        # Start/Stop Button (Visual only, controlled by hotkey mainly)
        self.btn_toggle = ctk.CTkButton(tab, text="Start (F6)", command=self.toggle_clicking, font=("Roboto", 16, "bold"), height=40, fg_color="#2cc985", hover_color="#26ad73")
        self.btn_toggle.pack(pady=20)
        self.update_toggle_button_text()

    def setup_settings_tab(self):
        tab = self.tabview.tab("Settings")
        
        ctk.CTkLabel(tab, text="Toggle Hotkey", font=("Roboto", 14)).pack(pady=(30, 10))
        
        self.btn_hotkey = ctk.CTkButton(tab, textvariable=self.hotkey_text, command=self.start_hotkey_listening, width=150, height=35)
        self.btn_hotkey.pack(pady=5)
        
        self.lbl_hotkey_status = ctk.CTkLabel(tab, text="Click to change", text_color="gray")
        self.lbl_hotkey_status.pack(pady=5)

    def update_entry_from_slider(self, value):
        self.cps_var.set(round(value, 1))

    def update_slider_from_entry(self, event=None):
        try:
            val = float(self.cps_var.get())
            if val < 0.1: val = 0.1
            if val > 5000: val = 5000
            self.cps_var.set(val)
        except ValueError:
            pass



    def update_status(self):
        if self.is_clicking:
            self.status_indicator.configure(text="RUNNING", text_color="#55ff55")
            self.btn_toggle.configure(text=f"Stop ({self.hotkey_text.get()})", fg_color="#ff5555", hover_color="#d94444")
        else:
            self.status_indicator.configure(text="STOPPED", text_color="#ff5555")
            self.btn_toggle.configure(text=f"Start ({self.hotkey_text.get()})", fg_color="#2cc985", hover_color="#26ad73")

    def update_toggle_button_text(self):
         # Just ensures the button text matches the current hotkey text
         if not self.is_clicking:
             self.btn_toggle.configure(text=f"Start ({self.hotkey_text.get()})")

    # --- Hotkey Handling ---
    def start_hotkey_listening(self):
        self.waiting_for_hotkey = True
        self.lbl_hotkey_status.configure(text="Press any key...", text_color="#55ff55")
        self.btn_hotkey.configure(state="disabled")

    def on_key_press(self, key):
        if self.waiting_for_hotkey:
            self.hotkey = key
            self.waiting_for_hotkey = False
            
            # Schedule UI updates on the main thread
            self.after(0, lambda: self.update_hotkey_ui(key))
        else:
            if key == self.hotkey:
                # toggle_clicking handles its own threading safety now
                self.toggle_clicking()

    def update_hotkey_ui(self, key):
        # Format key name directly
        key_name = str(key).replace("Key.", "").upper()
        if hasattr(key, 'char') and key.char:
            key_name = key.char.upper()
        
        self.hotkey_text.set(key_name)
        self.update_toggle_button_text()
        
        self.lbl_hotkey_status.configure(text="Saved!", text_color="gray")
        self.btn_hotkey.configure(state="normal")
        self.after(1000, lambda: self.lbl_hotkey_status.configure(text="Click to change"))


    def toggle_clicking(self):
        self.is_clicking = not self.is_clicking
        # Schedule GUI update on the main thread to be thread-safe
        self.after(0, self.update_status)

    # --- Core Clicking Logic ---
    def clicking_loop(self):
        while True:
            if self.is_clicking:
                cps = self.cps_var.get()
                if cps <= 0: cps = 0.1
                delay = 1.0 / cps
                
                start_time = time.perf_counter()
                
                self.mouse.click(Button.left)
                
                # Precision sleep logic to handle high CPS
                elapsed = time.perf_counter() - start_time
                wait_time = delay - elapsed
                if wait_time > 0:
                    time.sleep(wait_time)
            else:
                time.sleep(0.01) # Low CPU usage when idle

if __name__ == "__main__":
    app = AutoClickerApp()
    app.mainloop()