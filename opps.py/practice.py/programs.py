import os
import tempfile
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

try:
    from deep_translator import GoogleTranslator
except ImportError:
    GoogleTranslator = None

try:
    from gtts import gTTS
except ImportError:
    gTTS = None

try:
    from playsound import playsound
except ImportError:
    playsound = None


LANGUAGES = {
    "Telugu": {"translate": "te", "voice": "te"},
    "Hindi": {"translate": "hi", "voice": "hi"},
    "Tamil": {"translate": "ta", "voice": "ta"},
    "Kannada": {"translate": "kn", "voice": "kn"},
    "Malayalam": {"translate": "ml", "voice": "ml"},
    "French": {"translate": "fr", "voice": "fr"},
    "Spanish": {"translate": "es", "voice": "es"},
    "German": {"translate": "de", "voice": "de"},
    "Japanese": {"translate": "ja", "voice": "ja"},
    "Chinese": {"translate": "zh-CN", "voice": "zh-CN"},
}


class TranslatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("English Language Translator")
        self.root.geometry("900x680")
        self.root.minsize(780, 610)
        self.root.configure(bg="#f4f7fb")

        self.selected_language = tk.StringVar(value="Telugu")
        self.status_text = tk.StringVar(value="Ready")
        self.translated_text = ""
        self.is_speaking = False

        self._configure_styles()
        self._build_interface()

    def _configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TButton",
            font=("Segoe UI", 11, "bold"),
            padding=(14, 9),
            borderwidth=0,
            background="#2563eb",
            foreground="white",
        )
        style.map("TButton", background=[("active", "#1d4ed8")])

        style.configure(
            "Secondary.TButton",
            background="#e2e8f0",
            foreground="#0f172a",
        )
        style.map("Secondary.TButton", background=[("active", "#cbd5e1")])

        style.configure(
            "Danger.TButton",
            background="#ef4444",
            foreground="white",
        )
        style.map("Danger.TButton", background=[("active", "#dc2626")])

        style.configure(
            "TCombobox",
            fieldbackground="white",
            background="white",
            padding=8,
            arrowsize=18,
        )

    def _build_interface(self):
        header = tk.Frame(self.root, bg="#172554", padx=28, pady=24)
        header.pack(fill="x")

        tk.Label(
            header,
            text="English Language Translator",
            bg="#172554",
            fg="white",
            font=("Segoe UI", 25, "bold"),
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Translate English into 10 languages with automatic voice output.",
            bg="#172554",
            fg="#bfdbfe",
            font=("Segoe UI", 12),
        ).pack(anchor="w", pady=(6, 0))

        main = tk.Frame(self.root, bg="#f4f7fb", padx=28, pady=24)
        main.pack(fill="both", expand=True)

        top_bar = tk.Frame(main, bg="#f4f7fb")
        top_bar.pack(fill="x", pady=(0, 16))

        tk.Label(
            top_bar,
            text="Target Language",
            bg="#f4f7fb",
            fg="#334155",
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left")

        language_box = ttk.Combobox(
            top_bar,
            textvariable=self.selected_language,
            values=list(LANGUAGES.keys()),
            state="readonly",
            width=24,
            font=("Segoe UI", 11),
        )
        language_box.pack(side="left", padx=(12, 0))

        self.status_label = tk.Label(
            top_bar,
            textvariable=self.status_text,
            bg="#f4f7fb",
            fg="#475569",
            font=("Segoe UI", 10),
        )
        self.status_label.pack(side="right")

        panels = tk.Frame(main, bg="#f4f7fb")
        panels.pack(fill="both", expand=True)
        panels.columnconfigure(0, weight=1)
        panels.columnconfigure(1, weight=1)
        panels.rowconfigure(0, weight=1)

        input_panel = self._create_panel(panels, "English Text")
        input_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        output_panel = self._create_panel(panels, "Translated Text")
        output_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        self.input_box = tk.Text(
            input_panel,
            wrap="word",
            height=15,
            font=("Segoe UI", 12),
            padx=14,
            pady=12,
            borderwidth=0,
            bg="white",
            fg="#0f172a",
            insertbackground="#2563eb",
        )
        self.input_box.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        self.output_box = tk.Text(
            output_panel,
            wrap="word",
            height=15,
            font=("Segoe UI", 12),
            padx=14,
            pady=12,
            borderwidth=0,
            bg="white",
            fg="#0f172a",
            state="disabled",
        )
        self.output_box.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        button_bar = tk.Frame(main, bg="#f4f7fb")
        button_bar.pack(fill="x", pady=(20, 0))

        ttk.Button(button_bar, text="Translate", command=self.translate_text).pack(
            side="left"
        )
        ttk.Button(
            button_bar,
            text="Speak",
            command=lambda: self.speak_text(self.translated_text),
            style="Secondary.TButton",
        ).pack(side="left", padx=(12, 0))
        ttk.Button(
            button_bar,
            text="Copy",
            command=self.copy_translation,
            style="Secondary.TButton",
        ).pack(side="left", padx=(12, 0))
        ttk.Button(
            button_bar,
            text="Clear",
            command=self.clear_all,
            style="Danger.TButton",
        ).pack(side="right")

    def _create_panel(self, parent, title):
        panel = tk.Frame(parent, bg="#e2e8f0", highlightthickness=1)
        panel.configure(highlightbackground="#cbd5e1", highlightcolor="#cbd5e1")

        tk.Label(
            panel,
            text=title,
            bg="#e2e8f0",
            fg="#1e293b",
            font=("Segoe UI", 13, "bold"),
            padx=16,
            pady=12,
        ).pack(anchor="w")

        return panel

    def translate_text(self):
        english_text = self.input_box.get("1.0", "end").strip()
        if not english_text:
            messagebox.showwarning("Empty Input", "Please enter English text first.")
            return

        if GoogleTranslator is None:
            messagebox.showerror(
                "Missing Package",
                "Please install deep-translator:\n\npip install deep-translator",
            )
            return

        self._set_busy("Translating...")
        thread = threading.Thread(
            target=self._translate_worker,
            args=(english_text, self.selected_language.get()),
            daemon=True,
        )
        thread.start()

    def _translate_worker(self, english_text, language_name):
        try:
            language_code = LANGUAGES[language_name]["translate"]
            translated = GoogleTranslator(
                source="en",
                target=language_code,
            ).translate(english_text)
            self.root.after(0, self._show_translation, translated, language_name)
        except Exception as error:
            self.root.after(
                0,
                self._show_error,
                "Translation Error",
                "Could not translate the text. Please check your internet connection "
                f"and try again.\n\nDetails: {error}",
            )

    def _show_translation(self, translated, language_name):
        self.translated_text = translated
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        self.output_box.insert("1.0", translated)
        self.output_box.configure(state="disabled")
        self._set_ready(f"Translated to {language_name}")
        self.speak_text(translated)

    def speak_text(self, text):
        if not text.strip():
            messagebox.showwarning("No Translation", "Translate some text before speaking.")
            return

        if gTTS is None:
            messagebox.showerror(
                "Missing Package",
                "Please install gTTS:\n\npip install gTTS",
            )
            return

        if playsound is None:
            messagebox.showerror(
                "Missing Package",
                "Please install playsound:\n\npip install playsound==1.2.2",
            )
            return

        if self.is_speaking:
            return

        self._set_busy("Preparing voice...")
        thread = threading.Thread(target=self._speak_worker, args=(text,), daemon=True)
        thread.start()

    def _speak_worker(self, text):
        temp_path = None
        try:
            self.is_speaking = True
            language_name = self.selected_language.get()
            voice_code = LANGUAGES[language_name]["voice"]

            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
                temp_path = temp_file.name

            gTTS(text=text, lang=voice_code).save(temp_path)
            playsound(temp_path)
            self.root.after(0, self._set_ready, "Voice playback finished")
        except Exception as error:
            self.root.after(
                0,
                self._show_error,
                "Voice Error",
                "Could not play voice output. Please check your internet connection "
                f"and audio setup.\n\nDetails: {error}",
            )
        finally:
            self.is_speaking = False
            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError:
                    pass

    def copy_translation(self):
        if not self.translated_text.strip():
            messagebox.showwarning("Nothing to Copy", "There is no translated text yet.")
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(self.translated_text)
        self._set_ready("Translation copied to clipboard")

    def clear_all(self):
        self.input_box.delete("1.0", "end")
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        self.output_box.configure(state="disabled")
        self.translated_text = ""
        self._set_ready("Ready")

    def _set_busy(self, message):
        self.status_text.set(message)
        self.status_label.configure(fg="#2563eb")

    def _set_ready(self, message):
        self.status_text.set(message)
        self.status_label.configure(fg="#475569")

    def _show_error(self, title, message):
        self._set_ready("Ready")
        messagebox.showerror(title, message)


if __name__ == "__main__":
    window = tk.Tk()
    app = TranslatorApp(window)
    window.mainloop()
