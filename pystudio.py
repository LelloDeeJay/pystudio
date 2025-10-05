# pystudio_0.6.1_C.R.Software.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext, simpledialog, Listbox, Menu
import os
import venv
import subprocess
import sys
import json
from pathlib import Path
from datetime import datetime
import threading
import re
import urllib.request
import zipfile
import shutil
import queue
import platform
import io

# - PERSONALIZZAZIONE UI -
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("PIL (Pillow) non trovato. Alcune funzionalità grafiche potrebbero essere limitate.")

try:
    import jedi
    JEDI_AVAILABLE = True
except ImportError:
    JEDI_AVAILABLE = False
    print("jedi non trovato. L'autocompletamento non sarà disponibile.")

# - COSTANTI E CONFIGURAZIONE -
APP_NAME = "PyStudio C.R.Software"
VERSION = "0.6.1-Advanced"
AUTHOR = "C.R.Software Studio Concept"
GITHUB_REPO_URL = "https://api.github.com/repos/tuo_utente/pystudio/releases/latest"
UPDATE_CHECK_INTERVAL_DAYS = 3

THEMES = {
    "NeoTokyo": {
        "bg_primary": "#0f0f1a",
        "bg_secondary": "#1a1a2e",
        "bg_tertiary": "#16213e",
        "bg_highlight": "#2a2a4a",
        "accent_primary": "#00eeff",
        "accent_secondary": "#ff00ee",
        "text_primary": "#e0e0ff",
        "text_secondary": "#a0a0c0",
        "border": "#444466",
        "success": "#00ff9d",
        "warning": "#ffd700",
        "error": "#ff4d4d",
        "line_numbers": "#3a3a5a"
    }
}
CURRENT_THEME = THEMES["NeoTokyo"]

TOOLCHAIN_DB = {
    "Audio": {
        "descrizione": "Librerie per la manipolazione e riproduzione di file audio.",
        "tools": {
            "pydub": {"desc": "Manipolazione audio semplice e pythonica.", "install": "pip install pydub"},
            "librosa": {"desc": "Analisi e comprensione dell'audio musicale.", "install": "pip install librosa"},
            "pygame.mixer": {"desc": "Modulo pygame per la riproduzione di suoni.", "install": "pip install pygame"}
        }
    },
    "Video": {
        "descrizione": "Librerie per la lettura, scrittura e modifica di file video.",
        "tools": {
            "moviepy": {"desc": "Modifica video semplice (tagli, concatenazioni, titoli).", "install": "pip install moviepy"},
            "opencv-python": {"desc": "Computer Vision e manipolazione video avanzata.", "install": "pip install opencv-python"},
            "imageio[ffmpeg]": {"desc": "Lettura/scrittura di immagini e video, con FFmpeg.", "install": "pip install imageio[ffmpeg]"}
        }
    },
    "Grafica/Immagini": {
        "descrizione": "Librerie per la creazione e modifica di immagini e grafica 2D/3D.",
        "tools": {
            "Pillow (PIL)": {"desc": "La libreria classica per l'elaborazione delle immagini.", "install": "pip install Pillow"},
            "matplotlib": {"desc": "Creazione di grafici e visualizzazioni 2D.", "install": "pip install matplotlib"},
            "plotly": {"desc": "Grafici interattivi e dashboard web.", "install": "pip install plotly"},
            "pygame": {"desc": "Sviluppo di giochi e applicazioni grafiche 2D.", "install": "pip install pygame"},
            "kivy": {"desc": "Framework per applicazioni multitouch e GUI moderne.", "install": "pip install kivy"}
        }
    },
    "Data Science/ML": {
        "descrizione": "Librerie per l'analisi dei dati, machine learning e statistica.",
        "tools": {
            "pandas": {"desc": "Analisi e manipolazione di dati strutturati.", "install": "pip install pandas"},
            "numpy": {"desc": "Computazione numerica efficiente.", "install": "pip install numpy"},
            "scipy": {"desc": "Algoritmi e strumenti matematici per Python.", "install": "pip install scipy"},
            "scikit-learn": {"desc": "Machine Learning semplice ed efficiente.", "install": "pip install scikit-learn"},
            "tensorflow": {"desc": "Framework per Machine Learning e Deep Learning di Google.", "install": "pip install tensorflow"},
            "pytorch": {"desc": "Framework per Deep Learning di Facebook.", "install": "pip install torch torchvision torchaudio"},
            "nltk": {"desc": "Elaborazione del linguaggio naturale.", "install": "pip install nltk"},
            "seaborn": {"desc": "Visualizzazione statistica dei dati basata su matplotlib.", "install": "pip install seaborn"}
        }
    },
    "Web Development": {
        "descrizione": "Framework e librerie per lo sviluppo web (backend e scraping).",
        "tools": {
            "Flask": {"desc": "Micro-framework per applicazioni web leggere.", "install": "pip install Flask"},
            "Django": {"desc": "Framework web completo e ad alto livello.", "install": "pip install Django"},
            "FastAPI": {"desc": "Framework web moderno, veloce (alta performance), per la creazione di API con Python 3.6+ basato su hint di tipo standard.", "install": "pip install fastapi"},
            "requests": {"desc": "Libreria HTTP elegante e semplice per Python.", "install": "pip install requests"},
            "BeautifulSoup": {"desc": "Estrae dati da file HTML e XML.", "install": "pip install beautifulsoup4"},
            "scrapy": {"desc": "Framework per il web scraping e crawling.", "install": "pip install scrapy"}
        }
    },
    "GUI Frameworks": {
        "descrizione": "Librerie per creare interfacce grafiche desktop native o cross-platform.",
        "tools": {
            "tkinter": {"desc": "Libreria GUI standard di Python (inclusa). Toolkit leggero e facile da imparare.",
                        "install": "Built-in (Incluso in Python)",
                        "docs": "https://docs.python.org/3/library/tkinter.html"},
            "PyQt6": {"desc": "Binding Python per il toolkit Qt (GUI cross-platform). Molto potente e ricco di widget.",
                      "install": "pip install PyQt6",
                      "docs": "https://www.riverbankcomputing.com/static/Docs/PyQt6/"},
            "wxPython": {"desc": "Wrapper Python per wxWidgets (GUI cross-platform).",
                         "install": "pip install wxPython",
                         "docs": "https://wxpython.org/pages/overview/"},
            "Kivy": {"desc": "Framework per applicazioni multitouch innovative.",
                     "install": "pip install kivy",
                     "docs": "https://kivy.org/doc/stable/"},
            "PyGObject (PyGTK)": {"desc": "Binding Python per GObject/GTK (GUI GNOME/Linux).",
                                  "install": "pip install PyGObject",
                                  "docs": "https://pygobject.readthedocs.io/en/latest/"}
        }
    },
    "Automazione/Scripting": {
        "descrizione": "Librerie per automatizzare compiti sul sistema operativo e interagire con altre applicazioni.",
        "tools": {
            "pyautogui": {"desc": "Controllo del mouse e della tastiera a livello di schermo.", "install": "pip install pyautogui"},
            "psutil": {"desc": "Recupera informazioni su processi e utilizzo del sistema.", "install": "pip install psutil"},
            "schedule": {"desc": "Esegue job Python (funzioni) periodicamente in modo umano.", "install": "pip install schedule"},
            "fabric": {"desc": "Semplifica l'uso di SSH per il deployment e l'amministrazione del sistema.", "install": "pip install fabric"},
            "invoke": {"desc": "Tool per eseguire task da riga di comando definiti in Python.", "install": "pip install invoke"}
        }
    },
    "Sicurezza/Crittografia": {
        "descrizione": "Librerie per hashing, crittografia, gestione password e sicurezza.",
        "tools": {
            "cryptography": {"desc": "Pacchetto crittografico per Python che fornisce ricette e primitive crittografiche.", "install": "pip install cryptography"},
            "passlib": {"desc": "Framework modulare per la gestione di password hash.", "install": "pip install passlib"},
            "paramiko": {"desc": "Implementazione Python del protocollo SSHv2.", "install": "pip install paramiko"},
            "hashlib": {"desc": "Modulo standard per interfacce agli algoritmi di hash sicuri.", "install": "Built-in"}
        }
    },
    "Testing": {
        "descrizione": "Framework e librerie per scrivere ed eseguire test.",
        "tools": {
            "pytest": {"desc": "Framework di test semplice ma potente.", "install": "pip install pytest"},
            "unittest": {"desc": "Framework di testing unitario incluso in Python.", "install": "Built-in"},
            "coverage": {"desc": "Misura il code coverage del tuo programma Python.", "install": "pip install coverage"},
            "tox": {"desc": "Automatizza e standardizza i test in diversi ambienti Python.", "install": "pip install tox"}
        }
    },
    "Formattatori & Linter": {
        "descrizione": "Strumenti per formattare il codice e controllare lo stile/errori.",
        "tools": {
            "black": {"desc": "Il formatter di codice Python senza compromessi.", "install": "pip install black"},
            "autopep8": {"desc": "Formatta il codice Python per conformarsi alla guida di stile PEP 8.", "install": "pip install autopep8"},
            "yapf": {"desc": "Yet Another Python Formatter (Google).", "install": "pip install yapf"},
            "flake8": {"desc": "Wrapper intorno a pyflakes, pycodestyle e mccabe.", "install": "pip install flake8"},
            "pylint": {"desc": "Uno dei linter Python piu' completi.", "install": "pip install pylint"},
            "mypy": {"desc": "Controllo opzionale dei tipi statici per Python.", "install": "pip install mypy"}
        }
    }
}

class PyStudioCore:
    def __init__(self, root):
        self.root = root
        self.current_project_path = None
        self.current_venv_path = None
        self.projects_history_file = Path.home() / ".pystudio" / "projects_history.json"
        self.projects_history_file.parent.mkdir(parents=True, exist_ok=True)
        self.load_projects_history()
        self.terminal_process = None
        self.terminal_queue = queue.Queue()
        self.terminal_thread = None
        self.terminal_shell = "powershell" if os.name == 'nt' else "bash"
        self.find_frame = None
        self.find_entry = None
        self.gui_builder_window = None
        self.builder_canvas = None
        self.builder_inner_frame = None
        self.props_inner_frame = None
        self.props_entries = {}
        self.selected_widget_ref = None
        self.widgets_on_canvas = {}
        self.widget_counter = {}
        self.file_tree = None
        self.completion_window = None
        self.completion_listbox = None
        self.completions = []
        self._completion_timer = None
        self.setup_ui()
        self.create_layout()
        self.create_toolbar()
        self.check_for_updates_on_startup()
        self.root.after(1000, self.check_and_install_missing_tools)

    def setup_ui(self):
        self.root.title(f"{APP_NAME} {VERSION}")
        self.root.geometry("1400x900")
        self.root.minsize(1000, 700)
        self.root.configure(bg=CURRENT_THEME["bg_primary"])
        try:
            icon_path = Path("C:/PyStudio/C.R.Software.ico")
            if icon_path.exists():
                self.root.wm_iconbitmap(str(icon_path))
        except Exception as e:
            print(f"Errore nell'impostare l'icona principale: {e}")

    def create_layout(self):
        self.main_container = tk.PanedWindow(self.root, orient=tk.HORIZONTAL,
                                             sashwidth=3,
                                             sashrelief=tk.FLAT,
                                             bg=CURRENT_THEME["border"])
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        self.sidebar_frame = tk.Frame(self.main_container, bg=CURRENT_THEME["bg_secondary"], width=60)
        self.main_container.add(self.sidebar_frame, width=60, stretch="never")
        self.populate_sidebar()

        self.context_panel_frame = tk.Frame(self.main_container, bg=CURRENT_THEME["bg_secondary"], width=300)
        self.main_container.add(self.context_panel_frame, width=300)
        self.populate_context_panel_initial()

        self.central_area_frame = tk.Frame(self.main_container, bg=CURRENT_THEME["bg_primary"])
        self.main_container.add(self.central_area_frame, width=700)
        self.populate_central_area()

        self.info_panel_frame = tk.Frame(self.main_container, bg=CURRENT_THEME["bg_secondary"], width=280)
        self.main_container.add(self.info_panel_frame, width=280)

        self.status_bar = tk.Frame(self.root, bg=CURRENT_THEME["bg_tertiary"], height=25)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_bar.pack_propagate(False)

        self.status_label = tk.Label(self.status_bar, text=f"Benvenuto in {APP_NAME} | Pronto",
                                     bg=CURRENT_THEME["bg_tertiary"], fg=CURRENT_THEME["text_secondary"], font=("Consolas", 9))
        self.status_label.pack(side=tk.LEFT, padx=5)

        try:
            logo_path = Path("C:/PyStudio/C.R.Software.png")
            if logo_path.exists():
                if PIL_AVAILABLE:
                    pil_image = Image.open(logo_path)
                    aspect_ratio = pil_image.width / pil_image.height
                    new_height = 20
                    new_width = int(new_height * aspect_ratio)
                    pil_image_resized = pil_image.resize((new_width, new_height), Image.LANCZOS)
                    self.app_logo = ImageTk.PhotoImage(pil_image_resized)
                else:
                    original_logo = tk.PhotoImage(file=str(logo_path))
                    self.app_logo = original_logo.subsample(5, 5)
                self.logo_label = tk.Label(self.status_bar, image=self.app_logo, bg=CURRENT_THEME["bg_tertiary"])
                self.logo_label.pack(side=tk.RIGHT, padx=5)
        except Exception as e:
            print(f"Errore nel caricamento del logo: {e}")

    def create_toolbar(self):
        self.toolbar = tk.Frame(self.root, bg=CURRENT_THEME["bg_tertiary"], height=40)
        self.toolbar.pack(side=tk.TOP, fill=tk.X, padx=2, pady=(2, 0))
        self.toolbar.pack_propagate(False)
        toolbar_buttons = [
            ("📄", "Nuovo", self.new_file),
            ("📂", "Apri", self.open_file),
            ("💾", "Salva", self.save_file),
            ("✂️", "Taglia", self.editor_cut),
            ("📋", "Copia", self.editor_copy),
            ("📌", "Incolla", self.editor_paste),
            ("🔍", "Trova", self.toggle_find_frame),
            ("🎨", "Formatta", self.format_code_with_black),
            ("🔧", "Correggi", self.correct_code_with_autopep8),
            ("▶️", "Esegui", self.run_script),
            ("🖥️", "Terminale", self.on_tools_clicked),
        ]
        for emoji, text, command in toolbar_buttons:
            btn = tk.Button(self.toolbar, text=emoji, font=("Arial", 12),
                            bg=CURRENT_THEME["bg_tertiary"],
                            fg=CURRENT_THEME["text_primary"],
                            activebackground=CURRENT_THEME["bg_highlight"],
                            activeforeground=CURRENT_THEME["accent_primary"],
                            relief=tk.FLAT, bd=0, highlightthickness=0,
                            command=command)
            btn.pack(side=tk.LEFT, padx=2, pady=2)

    def populate_sidebar(self):
        title_label = tk.Label(self.sidebar_frame, text="PyStudio", font=("Arial", 8, "bold"),
                               fg=CURRENT_THEME["accent_primary"], bg=CURRENT_THEME["bg_secondary"])
        title_label.pack(pady=(10, 20), padx=5)
        sections = [
            ("📁", "Progetti", self.on_projects_clicked),
            ("📄", "File", self.on_files_clicked),
            ("🧰", "Toolchain", self.on_toolchain_clicked),
            ("🔧", "Strumenti", self.on_tools_clicked),
            ("⚙️", "Impostazioni", self.on_settings_clicked),
        ]
        for emoji, text, command in sections:
            btn = tk.Button(self.sidebar_frame, text=emoji, font=("Arial", 16),
                            bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"],
                            activebackground=CURRENT_THEME["bg_tertiary"], activeforeground=CURRENT_THEME["accent_primary"],
                            relief=tk.FLAT, bd=0, highlightthickness=0, command=command)
            btn.pack(pady=5, padx=5, fill=tk.X)

    def populate_context_panel_initial(self):
        welcome_label = tk.Label(self.context_panel_frame, text="Seleziona una sezione\ndalla barra laterale",
                                 font=("Arial", 12), bg=CURRENT_THEME["bg_secondary"],
                                 fg=CURRENT_THEME["text_secondary"], justify=tk.CENTER)
        welcome_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def populate_central_area(self):
        self.notebook = ttk.Notebook(self.central_area_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.editor_advanced_frame = tk.Frame(self.notebook, bg=CURRENT_THEME["bg_primary"])
        self.notebook.add(self.editor_advanced_frame, text="📝 Editor")

        self.editor_frame = tk.Frame(self.editor_advanced_frame, bg=CURRENT_THEME["bg_primary"])
        self.editor_frame.pack(fill=tk.BOTH, expand=True, padx=(0, 5), pady=(0, 5))

        self.line_number_canvas = tk.Canvas(self.editor_frame, width=50, bg=CURRENT_THEME["bg_secondary"], highlightthickness=0)
        self.line_number_canvas.pack(side=tk.LEFT, fill=tk.Y)

        self.text_frame = tk.Frame(self.editor_frame)
        self.text_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.editor_text_with_lines = tk.Text(
            self.text_frame,
            wrap=tk.NONE,
            bg=CURRENT_THEME["bg_primary"],
            fg=CURRENT_THEME["text_primary"],
            insertbackground=CURRENT_THEME["accent_primary"],
            selectbackground=CURRENT_THEME["accent_secondary"],
            font=("Consolas", 11),
            undo=True
        )
        self.v_scrollbar = tk.Scrollbar(self.text_frame, orient=tk.VERTICAL, command=self.editor_text_with_lines.yview)
        self.h_scrollbar = tk.Scrollbar(self.text_frame, orient=tk.HORIZONTAL, command=self.editor_text_with_lines.xview)
        self.editor_text_with_lines.config(yscrollcommand=self.v_scrollbar.set, xscrollcommand=self.h_scrollbar.set)
        self.editor_text_with_lines.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

        self.editor_text_with_lines.bind("<Configure>", self.on_text_change)
        self.editor_text_with_lines.bind("<KeyRelease>", self.on_text_change)
        self.editor_text_with_lines.bind("<<Change>>", self.on_text_change)
        self.editor_text_with_lines.bind("<Button-1>", self.on_text_change)
        self.editor_text_with_lines.bind("<MouseWheel>", self.on_text_change)

        if JEDI_AVAILABLE:
            self.editor_text_with_lines.bind("<Key>", self.on_key_press_for_completion)

        self.editor_context_menu = Menu(self.editor_text_with_lines, tearoff=0)
        self.editor_context_menu.add_command(label="Taglia", command=self.editor_cut)
        self.editor_context_menu.add_command(label="Copia", command=self.editor_copy)
        self.editor_context_menu.add_command(label="Incolla", command=self.editor_paste)
        self.editor_context_menu.add_separator()
        self.editor_context_menu.add_command(label="Seleziona Tutto", command=self.editor_select_all)
        self.editor_context_menu.add_separator()
        self.editor_context_menu.add_command(label="🔍 Cerca...", command=self.toggle_find_frame)
        self.editor_context_menu.add_command(label="🎨 Formatta con Black", command=self.format_code_with_black)
        self.editor_context_menu.add_command(label="🔧 Correggi con autopep8", command=self.correct_code_with_autopep8)
        self.editor_context_menu.add_command(label="🧐 Analizza con flake8", command=self.analyze_code_with_flake8)
        self.editor_text_with_lines.bind("<Button-3>", self.show_editor_context_menu)

        self.find_frame = tk.Frame(self.editor_advanced_frame, bg=CURRENT_THEME["bg_tertiary"])
        self.find_frame.pack_forget()
        find_label = tk.Label(self.find_frame, text="Cerca:", bg=CURRENT_THEME["bg_tertiary"], fg=CURRENT_THEME["text_primary"])
        find_label.pack(side=tk.LEFT, padx=5)
        self.find_entry = tk.Entry(self.find_frame, bg=CURRENT_THEME["bg_primary"], fg=CURRENT_THEME["text_primary"], insertbackground=CURRENT_THEME["accent_primary"])
        self.find_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.find_entry.bind("<Return>", lambda event: self.find_next())
        find_prev_btn = tk.Button(self.find_frame, text="Precedente", command=self.find_previous)
        find_prev_btn.pack(side=tk.LEFT, padx=2)
        find_next_btn = tk.Button(self.find_frame, text="Successivo", command=self.find_next)
        find_next_btn.pack(side=tk.LEFT, padx=2)
        close_find_btn = tk.Button(self.find_frame, text="Chiudi", command=self.hide_find_frame)
        close_find_btn.pack(side=tk.LEFT, padx=2)

        self.update_line_numbers()
        self.apply_syntax_highlighting()
        self.check_syntax_errors()

        self.terminal_frame = tk.Frame(self.notebook, bg=CURRENT_THEME["bg_primary"])
        self.notebook.add(self.terminal_frame, text="🖥️ Terminale")
        self.terminal_output = scrolledtext.ScrolledText(
            self.terminal_frame,
            wrap=tk.WORD,
            state=tk.DISABLED,
            bg=CURRENT_THEME["bg_secondary"],
            fg=CURRENT_THEME["text_primary"],
            font=("Consolas", 10)
        )
        self.terminal_output.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        terminal_input_frame = tk.Frame(self.terminal_frame, bg=CURRENT_THEME["bg_primary"])
        terminal_input_frame.pack(fill=tk.X, padx=5, pady=5)
        prompt_label = tk.Label(terminal_input_frame, text="$", bg=CURRENT_THEME["bg_primary"], fg=CURRENT_THEME["accent_primary"], font=("Consolas", 10))
        prompt_label.pack(side=tk.LEFT, padx=(0, 5))
        self.terminal_input = tk.Entry(terminal_input_frame, bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"], insertbackground=CURRENT_THEME["accent_primary"], font=("Consolas", 10))
        self.terminal_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.terminal_input.bind("<Return>", self.on_terminal_input_enter)
        send_btn = tk.Button(terminal_input_frame, text="Invia", command=self.send_command_to_terminal)
        send_btn.pack(side=tk.RIGHT, padx=5)
        self.terminal_btn = tk.Button(self.terminal_frame, text="▶️ Avvia Terminale", command=self.start_real_terminal)
        self.terminal_btn.pack(pady=5)

    # --- Metodi per Editor e Toolbar ---
    def new_file(self):
        self.editor_text_with_lines.delete("1.0", tk.END)
        self.show_status("Nuovo file creato.")

    def open_file(self):
        file_path = filedialog.askopenfilename(
            title="Apri File",
            filetypes=[("Python files", "*.py"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.editor_text_with_lines.delete("1.0", tk.END)
                self.editor_text_with_lines.insert("1.0", content)
                self.show_status(f"File aperto: {file_path}")
            except Exception as e:
                messagebox.showerror(APP_NAME, f"Errore nell'aprire il file:\n{e}")

    def save_file(self):
        file_path = filedialog.asksaveasfilename(
            title="Salva File",
            defaultextension=".py",
            filetypes=[("Python files", "*.py"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                content = self.editor_text_with_lines.get("1.0", tk.END + "-1c")
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.show_status(f"File salvato: {file_path}")
            except Exception as e:
                messagebox.showerror(APP_NAME, f"Errore nel salvare il file:\n{e}")

    def run_script(self):
        import tempfile
        temp_script = None
        try:
            content = self.editor_text_with_lines.get("1.0", tk.END + "-1c")
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
                f.write(content)
                temp_script = f.name
            python_cmd = sys.executable
            if self.current_venv_path:
                if os.name == 'nt':
                    python_cmd = str(self.current_venv_path / "Scripts" / "python.exe")
                else:
                    python_cmd = str(self.current_venv_path / "bin" / "python")
            full_command = f"{python_cmd} {temp_script}"
            if not self.terminal_process or self.terminal_process.poll() is not None:
                 self.start_real_terminal()
            self.terminal_input.delete(0, tk.END)
            self.terminal_input.insert(0, full_command)
            self.send_command_to_terminal()
            self.show_status(f"Esecuzione script: {temp_script}")
        except Exception as e:
            self.show_status(f"Errore nell'esecuzione dello script: {e}")
            messagebox.showerror(APP_NAME, f"Errore nell'esecuzione dello script:\n{e}")

    def show_editor_context_menu(self, event):
        try:
            self.editor_context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.editor_context_menu.grab_release()

    def editor_cut(self):
        try:
            self.editor_text_with_lines.event_generate("<<Cut>>")
        except tk.TclError: pass

    def editor_copy(self):
        try:
            self.editor_text_with_lines.event_generate("<<Copy>>")
        except tk.TclError: pass

    def editor_paste(self):
        try:
            self.editor_text_with_lines.event_generate("<<Paste>>")
        except tk.TclError: pass

    def editor_select_all(self):
        self.editor_text_with_lines.tag_add(tk.SEL, "1.0", tk.END)
        self.editor_text_with_lines.mark_set(tk.INSERT, "1.0")
        self.editor_text_with_lines.see(tk.INSERT)

    def toggle_find_frame(self):
        if self.find_frame.winfo_viewable():
            self.hide_find_frame()
        else:
            self.show_find_frame()

    def show_find_frame(self):
        self.find_frame.pack(fill=tk.X, padx=5, pady=5)
        self.find_entry.focus_set()

    def hide_find_frame(self):
        self.find_frame.pack_forget()
        self.editor_text_with_lines.tag_remove("found", "1.0", tk.END)
        self.editor_text_with_lines.tag_remove("current_found", "1.0", tk.END)

    def find_next(self):
        query = self.find_entry.get()
        if not query: return
        self.editor_text_with_lines.tag_remove("current_found", "1.0", tk.END)
        current_pos = self.editor_text_with_lines.index(tk.INSERT)
        start_pos = f"{current_pos}+1c"
        idx = self.editor_text_with_lines.search(query, start_pos, tk.END, nocase=1)
        if not idx:
            idx = self.editor_text_with_lines.search(query, "1.0", tk.END, nocase=1)
        if idx:
            lastidx = f"{idx}+{len(query)}c"
            self.editor_text_with_lines.mark_set(tk.INSERT, idx)
            self.editor_text_with_lines.see(idx)
            self.highlight_all_occurrences(query)
            self.editor_text_with_lines.tag_add("current_found", idx, lastidx)
            self.show_status("Occorrenza successiva trovata")
        else:
            self.show_status("Nessun'altra occorrenza trovata")

    def find_previous(self):
        query = self.find_entry.get()
        if not query: return
        self.editor_text_with_lines.tag_remove("current_found", "1.0", tk.END)
        current_pos = self.editor_text_with_lines.index(tk.INSERT)
        idx = self.editor_text_with_lines.search(query, current_pos, "1.0", backwards=True, nocase=1)
        if idx:
            lastidx = f"{idx}+{len(query)}c"
            self.editor_text_with_lines.mark_set(tk.INSERT, idx)
            self.editor_text_with_lines.see(idx)
            self.highlight_all_occurrences(query)
            self.editor_text_with_lines.tag_add("current_found", idx, lastidx)
            self.show_status("Occorrenza precedente trovata")
        else:
            idx = self.editor_text_with_lines.search(query, tk.END, "1.0", backwards=True, nocase=1)
            if idx:
                lastidx = f"{idx}+{len(query)}c"
                self.editor_text_with_lines.mark_set(tk.INSERT, idx)
                self.editor_text_with_lines.see(idx)
                self.highlight_all_occurrences(query)
                self.editor_text_with_lines.tag_add("current_found", idx, lastidx)
                self.show_status("Ultima occorrenza trovata")
            else:
                self.show_status("Nessun'altra occorrenza trovata")

    def highlight_all_occurrences(self, query):
        self.editor_text_with_lines.tag_remove("found", "1.0", tk.END)
        if not query: return
        self.editor_text_with_lines.tag_config("found", background=CURRENT_THEME["bg_highlight"])
        start_idx = "1.0"
        while True:
            idx = self.editor_text_with_lines.search(query, start_idx, tk.END, nocase=1)
            if not idx: break
            lastidx = f"{idx}+{len(query)}c"
            self.editor_text_with_lines.tag_add("found", idx, lastidx)
            start_idx = lastidx

    def on_key_press_for_completion(self, event):
        if event.keysym == "Escape" and self.completion_window and self.completion_window.winfo_exists():
            self.hide_completion_window()
            return "break"
        if event.keysym == "Return" and self.completion_window and self.completion_window.winfo_exists():
            self.insert_completion()
            return "break"
        if event.keysym == "Tab" and self.completion_window and self.completion_window.winfo_exists():
            self.insert_completion()
            return "break"
        if event.keysym == "period" or event.keysym.isalnum() or event.keysym == "_":
            if self._completion_timer:
                self.root.after_cancel(self._completion_timer)
            self._completion_timer = self.root.after(300, self.show_completions)

    def show_completions(self):
        content = self.editor_text_with_lines.get("1.0", "end-1c")
        cursor_pos = self.editor_text_with_lines.index(tk.INSERT)
        line, column = map(int, cursor_pos.split('.'))
        try:
            script = jedi.Script(code=content, path='')
            completions = script.complete(line, column)
            self.completions = [c.name for c in completions]
        except Exception as e:
            print(f"Errore nell'autocompletamento: {e}")
            self.completions = []
        if not self.completions:
            self.hide_completion_window()
            return
        if not self.completion_window or not self.completion_window.winfo_exists():
            self.completion_window = tk.Toplevel(self.root)
            self.completion_window.overrideredirect(True)
            self.completion_window.withdraw()
            completion_frame = tk.Frame(self.completion_window, bg=CURRENT_THEME["bg_secondary"])
            completion_frame.pack(fill=tk.BOTH, expand=True)
            self.completion_listbox = tk.Listbox(
                completion_frame,
                bg=CURRENT_THEME["bg_secondary"],
                fg=CURRENT_THEME["text_primary"],
                selectbackground=CURRENT_THEME["accent_secondary"],
                font=("Consolas", 10),
                height=min(8, len(self.completions))
            )
            self.completion_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            if len(self.completions) > 8:
                scrollbar = tk.Scrollbar(completion_frame, orient=tk.VERTICAL, command=self.completion_listbox.yview)
                scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
                self.completion_listbox.config(yscrollcommand=scrollbar.set)
            self.completion_listbox.bind("<Double-Button-1>", lambda e: self.insert_completion())
            self.completion_listbox.bind("<Return>", lambda e: self.insert_completion())
        self.completion_listbox.delete(0, tk.END)
        for comp in self.completions:
            self.completion_listbox.insert(tk.END, comp)
        self.completion_listbox.selection_set(0)
        bbox = self.editor_text_with_lines.bbox(tk.INSERT)
        if bbox:
            x, y, width, height = bbox
            x_root = self.editor_text_with_lines.winfo_rootx() + x
            y_root = self.editor_text_with_lines.winfo_rooty() + y + height
            self.completion_window.geometry(f"+{x_root}+{y_root}")
            self.completion_window.deiconify()
            self.completion_window.lift()

    def hide_completion_window(self):
        if self.completion_window and self.completion_window.winfo_exists():
            self.completion_window.withdraw()
        self.completions = []
        self._completion_timer = None

    def insert_completion(self):
        if not self.completions or not self.completion_listbox.curselection():
            self.hide_completion_window()
            return
        selected_index = self.completion_listbox.curselection()[0]
        completion = self.completions[selected_index]
        self.editor_text_with_lines.insert(tk.INSERT, completion)
        self.hide_completion_window()
        self.editor_text_with_lines.focus_set()

    def on_text_scroll(self, *args):
        self.line_number_canvas.yview_moveto(args[0])
        self.update_line_numbers()

    def on_text_change(self, event=None):
        self.update_line_numbers()
        self.apply_syntax_highlighting()
        self.update_status_bar_info()

    def update_status_bar_info(self):
        content = self.editor_text_with_lines.get("1.0", tk.END)
        lines = content.count('\n')
        chars = len(content) - 1
        cursor_pos = self.editor_text_with_lines.index(tk.INSERT)
        line, col = cursor_pos.split('.')
        self.status_label.config(text=f"Ln {line}, Col {int(col)+1}, Lines {lines}, Chars {chars}")

    def update_line_numbers(self):
        self.line_number_canvas.delete("all")
        i = self.editor_text_with_lines.index("@0,0")
        while True:
            dline = self.editor_text_with_lines.dlineinfo(i)
            if dline is None: break
            y = dline[1]
            linenum = str(i).split(".")[0]
            self.line_number_canvas.create_text(30, y, anchor="n", text=linenum, fill=CURRENT_THEME["line_numbers"], font=("Consolas", 11))
            i = self.editor_text_with_lines.index(f"{i}+1line")

    def apply_syntax_highlighting(self):
        for tag in ["keyword", "builtin", "string", "comment", "definition", "number"]:
            self.editor_text_with_lines.tag_remove(tag, "1.0", tk.END)
        python_keywords = {
            'keyword': ['and', 'as', 'assert', 'break', 'class', 'continue', 'def', 'del', 'elif',
                        'else', 'except', 'finally', 'for', 'from', 'global', 'if', 'import',
                        'in', 'is', 'lambda', 'nonlocal', 'not', 'or', 'pass', 'raise',
                        'return', 'try', 'while', 'with', 'yield'],
            'builtin': ['abs', 'all', 'any', 'ascii', 'bin', 'bool', 'bytearray', 'bytes',
                        'callable', 'chr', 'classmethod', 'compile', 'complex', 'delattr',
                        'dict', 'dir', 'divmod', 'enumerate', 'eval', 'exec', 'filter',
                        'float', 'format', 'frozenset', 'getattr', 'globals', 'hasattr',
                        'hash', 'help', 'hex', 'id', 'input', 'int', 'isinstance',
                        'issubclass', 'iter', 'len', 'list', 'locals', 'map', 'max',
                        'memoryview', 'min', 'next', 'object', 'oct', 'open', 'ord', 'pow',
                        'print', 'property', 'range', 'repr', 'reversed', 'round', 'set',
                        'setattr', 'slice', 'sorted', 'staticmethod', 'str', 'sum', 'super',
                        'tuple', 'type', 'vars', 'zip', '__import__'],
            'definition': ['def', 'class']
        }
        content = self.editor_text_with_lines.get("1.0", tk.END)
        lines = content.split('\n')
        for i, line in enumerate(lines, start=1):
            comment_start = line.find('#')
            if comment_start != -1:
                start_comment = f"{i}.{comment_start}"
                end_comment = f"{i}.{len(line)}"
                self.editor_text_with_lines.tag_add("comment", start_comment, end_comment)
            for match in re.finditer(r'(["\'])(?:(?=(\\?))\2.)*?\1', line):
                 start_str = f"{i}.{match.start()}"
                 end_str = f"{i}.{match.end()}"
                 self.editor_text_with_lines.tag_add("string", start_str, end_str)
            for match in re.finditer(r'\b\d+\.?\d*\b', line):
                 start_num = f"{i}.{match.start()}"
                 end_num = f"{i}.{match.end()}"
                 self.editor_text_with_lines.tag_add("number", start_num, end_num)
            words = line.split()
            for word in words:
                clean_word = word.rstrip(':')
                for kw_type, kw_list in python_keywords.items():
                    if clean_word in kw_list:
                        pos_start = line.find(word)
                        if pos_start != -1:
                            start_kw = f"{i}.{pos_start}"
                            end_kw = f"{i}.{pos_start + len(word)}"
                            self.editor_text_with_lines.tag_add(kw_type, start_kw, end_kw)
                            break
        self.editor_text_with_lines.tag_config("comment", foreground=CURRENT_THEME["text_secondary"])
        self.editor_text_with_lines.tag_config("string", foreground=CURRENT_THEME["accent_secondary"])
        self.editor_text_with_lines.tag_config("number", foreground=CURRENT_THEME["success"])
        self.editor_text_with_lines.tag_config("keyword", foreground=CURRENT_THEME["accent_primary"], font=("Consolas", 11, "bold"))
        self.editor_text_with_lines.tag_config("builtin", foreground=CURRENT_THEME["warning"])

    def check_syntax_errors(self):
        self.editor_text_with_lines.tag_remove("flake8_error", "1.0", tk.END)
        flake8_path = self.find_tool_executable("flake8")
        if not flake8_path:
            self.check_basic_syntax_errors()
            return
        import tempfile
        temp_file = None
        try:
            content = self.editor_text_with_lines.get("1.0", tk.END + "-1c")
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
                f.write(content)
                temp_file = f.name
            result = subprocess.run(
                [str(flake8_path), '--isolated', temp_file],
                capture_output=True,
                text=True,
                cwd=self.current_project_path if self.current_project_path else Path.home()
            )
            if result.returncode != 0 and result.stdout:
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if not line: continue
                    try:
                        parts = line.split(':', 3)
                        if len(parts) >= 4:
                            reported_filename = parts[0]
                            line_num_str = parts[1]
                            col_num_str = parts[2]
                            message = parts[3].strip()
                            if Path(reported_filename) != Path(temp_file):
                                continue
                            line_num = int(line_num_str)
                            col_num = int(col_num_str)
                            total_lines = int(self.editor_text_with_lines.index('end-1c').split('.')[0])
                            if line_num < 1 or line_num > total_lines:
                                continue
                            start_error = f"{line_num}.{col_num - 1}"
                            try:
                                self.editor_text_with_lines.index(start_error)
                            except tk.TclError:
                                continue
                            end_error = f"{line_num}.{col_num}"
                            self.editor_text_with_lines.tag_add("flake8_error", start_error, end_error)
                    except Exception:
                        pass
            self.editor_text_with_lines.tag_config("flake8_error", underline=True, foreground=CURRENT_THEME["error"])
        except Exception as e:
            print(f"Errore nell'analisi con flake8: {e}")
        finally:
            if temp_file and os.path.exists(temp_file):
                try:
                    os.unlink(temp_file)
                except OSError:
                    pass

    def check_basic_syntax_errors(self):
        self.editor_text_with_lines.tag_remove("error", "1.0", tk.END)
        content = self.editor_text_with_lines.get("1.0", tk.END)
        stack = []
        for i, char in enumerate(content):
            if char in '([{':
                stack.append((char, i))
            elif char in ')]}':
                if not stack:
                    idx = f"1.0+{i}c"
                    self.editor_text_with_lines.tag_add("error", idx, f"{idx}+1c")
                    self.editor_text_with_lines.tag_config("error", underline=True, foreground=CURRENT_THEME["error"])
                    return
                top_char, _ = stack.pop()
                if (top_char == '(' and char != ')') or \
                   (top_char == '[' and char != ']') or \
                   (top_char == '{' and char != '}'):
                    idx = f"1.0+{i}c"
                    self.editor_text_with_lines.tag_add("error", idx, f"{idx}+1c")
                    self.editor_text_with_lines.tag_config("error", underline=True, foreground=CURRENT_THEME["error"])
                    return

    def start_real_terminal(self):
        if self.terminal_process and self.terminal_process.poll() is not None:
            self.terminal_process = None
        if self.terminal_process:
            self.show_status("Terminale gia' avviato.")
            return
        if os.name == 'nt':
            shell_cmd = ["powershell.exe"]
        else:
            shell_cmd = ["/bin/bash"]
        env = os.environ.copy()
        cwd = self.current_project_path if self.current_project_path else Path.home()
        if self.current_venv_path:
            if os.name == 'nt':
                venv_scripts = self.current_venv_path / "Scripts"
                env["PATH"] = f"{venv_scripts}{os.pathsep}{env['PATH']}"
            else:
                venv_bin = self.current_venv_path / "bin"
                env["PATH"] = f"{venv_bin}{os.pathsep}{env['PATH']}"
        try:
            self.terminal_process = subprocess.Popen(
                shell_cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                cwd=cwd,
                env=env,
                bufsize=1,
                universal_newlines=False
            )
            self.show_status(f"Terminale avviato ({' '.join(shell_cmd)}).")
            self.terminal_thread = threading.Thread(target=self.read_terminal_output, daemon=True)
            self.terminal_thread.start()
        except Exception as e:
            error_msg = f"Errore nell'avviare il terminale: {e}"
            self.show_status(error_msg)
            messagebox.showerror(APP_NAME, error_msg)

    def read_terminal_output(self):
        if not self.terminal_process: return
        while True:
            if self.terminal_process.poll() is not None: break
            output = self.terminal_process.stdout.read(1024)
            if output:
                try:
                    decoded_output = output.decode('utf-8', errors='replace')
                    self.terminal_queue.put(decoded_output)
                    self.root.after(0, self.process_terminal_queue)
                except UnicodeDecodeError:
                    self.terminal_queue.put("[ERRORE] Output non decodificabile\n")
                    self.root.after(0, self.process_terminal_queue)
                except Exception as e:
                     print(f"[ERRORE THREAD TERMINALE] {e}")
                     self.terminal_queue.put(f"[ERRORE THREAD] {e}\n")
                     self.root.after(0, self.process_terminal_queue)
        self.root.after(0, self.on_terminal_exit)

    def process_terminal_queue(self):
        while not self.terminal_queue.empty():
            text = self.terminal_queue.get_nowait()
            self.write_to_terminal(text)

    def write_to_terminal(self, text):
        try:
            self.terminal_output.config(state=tk.NORMAL)
            self.terminal_output.insert(tk.END, text)
            self.terminal_output.see(tk.END)
            self.terminal_output.config(state=tk.DISABLED)
        except tk.TclError: pass

    def on_terminal_exit(self):
        self.terminal_process = None
        self.show_status("Terminale terminato.")

    def send_command_to_terminal(self):
        if not self.terminal_process or self.terminal_process.poll() is not None:
            self.show_status("Nessun terminale attivo. Avvialo prima.")
            return
        command = self.terminal_input.get()
        if not command: return
        try:
            full_command = command + "\n"
            self.terminal_process.stdin.write(full_command.encode('utf-8'))
            self.terminal_process.stdin.flush()
            self.terminal_input.delete(0, tk.END)
        except Exception as e:
            self.write_to_terminal(f"[ERRORE INVIO] {e}\n")

    def on_terminal_input_enter(self, event):
        self.send_command_to_terminal()

    def format_code_with_black(self):
        try:
            selected_text = self.editor_text_with_lines.get(tk.SEL_FIRST, tk.SEL_LAST)
            has_selection = True
        except tk.TclError:
            selected_text = self.editor_text_with_lines.get("1.0", tk.END + "-1c")
            has_selection = False
        if not selected_text.strip():
            messagebox.showwarning(APP_NAME, "Nessun codice da formattare.")
            return
        black_path = self.find_tool_executable("black")
        if not black_path:
            messagebox.showerror(APP_NAME, "Strumento 'black' non trovato.")
            return
        def run_black():
            try:
                self.root.after(0, lambda: self.show_status("Formattazione con Black in corso..."))
                result = subprocess.run(
                    [str(black_path), "-", "--quiet"],
                    input=selected_text,
                    text=True,
                    capture_output=True,
                    cwd=self.current_project_path if self.current_project_path else Path.home()
                )
                if result.returncode == 0:
                    formatted_code = result.stdout
                    self.root.after(0, self.apply_formatted_code, formatted_code, has_selection)
                elif result.returncode == 123:
                     self.root.after(0, lambda: self.show_status("Codice gia' formattato correttamente."))
                     messagebox.showinfo(APP_NAME, "Il codice e' gia' formattato correttamente secondo Black.")
                else:
                    error_output = result.stderr
                    self.root.after(0, lambda: self.show_status("Errore nella formattazione con Black."))
                    self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore durante la formattazione con Black:\n{error_output}"))
            except Exception as e:
                self.root.after(0, lambda: self.show_status("Errore nella formattazione con Black."))
                self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore imprevisto durante la formattazione con Black: {e}"))
        thread = threading.Thread(target=run_black, daemon=True)
        thread.start()

    def correct_code_with_autopep8(self):
        try:
            selected_text = self.editor_text_with_lines.get(tk.SEL_FIRST, tk.SEL_LAST)
            has_selection = True
        except tk.TclError:
            selected_text = self.editor_text_with_lines.get("1.0", tk.END + "-1c")
            has_selection = False
        if not selected_text.strip():
            messagebox.showwarning(APP_NAME, "Nessun codice da correggere.")
            return
        autopep8_path = self.find_tool_executable("autopep8")
        if not autopep8_path:
            messagebox.showerror(APP_NAME, "Strumento 'autopep8' non trovato.")
            return
        def run_autopep8():
            try:
                self.root.after(0, lambda: self.show_status("Correzione con autopep8 in corso..."))
                result = subprocess.run(
                    [str(autopep8_path), "-", "--aggressive", "--aggressive"],
                    input=selected_text,
                    text=True,
                    capture_output=True,
                    cwd=self.current_project_path if self.current_project_path else Path.home()
                )
                if result.returncode == 0:
                    corrected_code = result.stdout
                    if corrected_code.strip() == selected_text.strip():
                        self.root.after(0, lambda: self.show_status("Nessuna correzione necessaria."))
                        messagebox.showinfo(APP_NAME, "Il codice non richiede correzioni secondo autopep8.")
                    else:
                        self.root.after(0, self.apply_formatted_code, corrected_code, has_selection)
                        self.root.after(0, lambda: self.show_status("Codice corretto con successo con autopep8."))
                else:
                    error_output = result.stderr
                    self.root.after(0, lambda: self.show_status("Errore nella correzione con autopep8."))
                    self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore durante la correzione con autopep8:\n{error_output}"))
            except Exception as e:
                self.root.after(0, lambda: self.show_status("Errore nella correzione con autopep8."))
                self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore imprevisto durante la correzione con autopep8: {e}"))
        thread = threading.Thread(target=run_autopep8, daemon=True)
        thread.start()

    def analyze_code_with_flake8(self):
        try:
            selected_text = self.editor_text_with_lines.get(tk.SEL_FIRST, tk.SEL_LAST)
            has_selection = True
        except tk.TclError:
            selected_text = self.editor_text_with_lines.get("1.0", tk.END + "-1c")
            has_selection = False
        if not selected_text.strip():
            messagebox.showwarning(APP_NAME, "Nessun codice da analizzare.")
            return
        flake8_path = self.find_tool_executable("flake8")
        if not flake8_path:
            messagebox.showerror(APP_NAME, "Strumento 'flake8' non trovato.")
            return
        import tempfile
        temp_file = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
                f.write(selected_text)
                temp_file = f.name
            def run_flake8():
                try:
                    self.root.after(0, lambda: self.show_status("Analisi con flake8 in corso..."))
                    result = subprocess.run(
                        [str(flake8_path), '--isolated', temp_file],
                        capture_output=True,
                        text=True,
                        cwd=self.current_project_path if self.current_project_path else Path.home()
                    )
                    results = result.stdout if result.stdout else "Nessun problema rilevato da flake8."
                    if result.stderr:
                        results += f"\n--- Errori di flake8 ---\n{result.stderr}"
                    self.root.after(0, self.show_analysis_results, "flake8", results)
                except Exception as e:
                    if temp_file and os.path.exists(temp_file):
                        os.unlink(temp_file)
                    self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore imprevisto durante l'analisi: {e}"))
                    self.root.after(0, lambda: self.show_status("Errore imprevisto durante l'analisi."))
                finally:
                    if temp_file and os.path.exists(temp_file):
                        os.unlink(temp_file)
            thread = threading.Thread(target=run_flake8, daemon=True)
            thread.start()
        except Exception as e:
            if temp_file and os.path.exists(temp_file):
                os.unlink(temp_file)
            self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore nella creazione del file temporaneo: {e}"))
            self.root.after(0, lambda: self.show_status("Errore nella creazione del file temporaneo."))

    def find_tool_executable(self, tool_name):
        if not self.current_venv_path:
            global_executable = shutil.which(tool_name)
            if global_executable:
                return Path(global_executable)
            return None
        if os.name == 'nt':
            venv_executable = self.current_venv_path / "Scripts" / f"{tool_name}.exe"
        else:
            venv_executable = self.current_venv_path / "bin" / tool_name
        if venv_executable.exists():
            return venv_executable
        global_executable = shutil.which(tool_name)
        if global_executable:
            return Path(global_executable)
        return None

    def apply_formatted_code(self, formatted_code, was_selection):
        try:
            if was_selection:
                self.editor_text_with_lines.delete(tk.SEL_FIRST, tk.SEL_LAST)
                self.editor_text_with_lines.insert(tk.INSERT, formatted_code)
            else:
                self.editor_text_with_lines.delete("1.0", tk.END)
                self.editor_text_with_lines.insert("1.0", formatted_code)
            self.show_status("Codice formattato/corretto con successo.")
        except Exception as e:
            self.show_status("Errore nell'applicare il codice formattato/corretto.")
            messagebox.showerror(APP_NAME, f"Errore nell'applicare il codice formattato/corretto: {e}")

    def show_analysis_results(self, tool_name, results):
        self.show_status(f"Analisi con {tool_name} completata.")
        results_window = tk.Toplevel(self.root)
        results_window.title(f"{APP_NAME} - Risultati Analisi {tool_name}")
        results_window.geometry("800x600")
        results_window.minsize(600, 400)
        results_text_frame = tk.Frame(results_window)
        results_text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        results_text = scrolledtext.ScrolledText(
            results_text_frame,
            wrap=tk.NONE,
            state=tk.NORMAL,
            bg=CURRENT_THEME["bg_secondary"],
            fg=CURRENT_THEME["text_primary"],
            font=("Consolas", 10)
        )
        results_text.pack(fill=tk.BOTH, expand=True)
        results_text.insert(tk.END, results)
        results_text.config(state=tk.DISABLED)
        close_btn = tk.Button(results_window, text="Chiudi", command=results_window.destroy)
        close_btn.pack(pady=5)

    # --- GUI Builder Avanzato ---
    def open_gui_builder(self):
        if self.gui_builder_window and self.gui_builder_window.winfo_exists():
            self.gui_builder_window.lift()
            return
        self.show_status("Apertura GUI Builder Avanzato...")
        self.gui_builder_window = tk.Toplevel(self.root)
        self.gui_builder_window.title(f"{APP_NAME} - GUI Builder Avanzato")
        self.gui_builder_window.geometry("1200x800")
        self.gui_builder_window.minsize(1000, 600)

        # ✅ IMPOSTA L'ICONA DELLA FINESTRA!
        try:
            icon_path = Path("C:/PyStudio/C.R.Software.ico")
            if icon_path.exists():
                self.gui_builder_window.wm_iconbitmap(str(icon_path))
        except Exception as e:
            print(f"Errore nell'impostare l'icona del GUI Builder: {e}")

        builder_notebook = ttk.Notebook(self.gui_builder_window)
        builder_notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        design_frame = tk.Frame(builder_notebook, bg=CURRENT_THEME["bg_primary"])
        builder_notebook.add(design_frame, text="🎨 Design")
        widgets_panel = tk.Frame(design_frame, bg=CURRENT_THEME["bg_secondary"], width=200)
        widgets_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        widgets_panel.pack_propagate(False)
        widgets_title = tk.Label(widgets_panel, text="🧱 Widgets", font=("Arial", 12, "bold"), bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["accent_primary"])
        widgets_title.pack(pady=5)
        available_widgets = [
            ("Button", tk.Button),
            ("Label", tk.Label),
            ("Entry", tk.Entry),
            ("Text", tk.Text),
            ("Frame", tk.Frame),
            ("Canvas", tk.Canvas),
            ("Listbox", tk.Listbox),
            ("Scrollbar", tk.Scrollbar),
            ("Checkbutton", tk.Checkbutton),
            ("Radiobutton", tk.Radiobutton),
            ("Scale", tk.Scale),
            ("Spinbox", tk.Spinbox),
        ]
        for widget_name, widget_class in available_widgets:
            widget_frame = tk.Frame(widgets_panel, bg=CURRENT_THEME["bg_tertiary"], relief=tk.RAISED, bd=1)
            widget_frame.pack(pady=2, padx=10, fill=tk.X)
            widget_frame.widget_name = widget_name
            widget_frame.widget_class = widget_class
            widget_label = tk.Label(widget_frame, text=widget_name, bg=CURRENT_THEME["bg_tertiary"], fg=CURRENT_THEME["text_primary"])
            widget_label.pack(pady=5)
            widget_frame.bind("<ButtonPress-1>", self.on_widget_drag_start)
            widget_label.bind("<ButtonPress-1>", self.on_widget_drag_start)
            widget_frame.bind("<B1-Motion>", self.on_widget_drag_motion)
            widget_label.bind("<B1-Motion>", self.on_widget_drag_motion)
        canvas_frame = tk.Frame(design_frame, bg=CURRENT_THEME["bg_tertiary"])
        canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        canvas_title = tk.Label(canvas_frame, text="🖼️ Area di Progettazione", font=("Arial", 12, "bold"), bg=CURRENT_THEME["bg_tertiary"], fg=CURRENT_THEME["accent_primary"])
        canvas_title.pack(pady=5)
        self.builder_canvas_frame = tk.Frame(canvas_frame)
        self.builder_canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.builder_canvas = tk.Canvas(self.builder_canvas_frame, bg=CURRENT_THEME["bg_primary"])
        self.builder_scrollbar_v = tk.Scrollbar(self.builder_canvas_frame, orient="vertical", command=self.builder_canvas.yview)
        self.builder_scrollbar_h = tk.Scrollbar(self.builder_canvas_frame, orient="horizontal", command=self.builder_canvas.xview)
        self.builder_canvas.configure(yscrollcommand=self.builder_scrollbar_v.set, xscrollcommand=self.builder_scrollbar_h.set)
        self.builder_scrollbar_v.pack(side="right", fill="y")
        self.builder_scrollbar_h.pack(side="bottom", fill="x")
        self.builder_canvas.pack(side="left", fill="both", expand=True)
        self.builder_inner_frame = tk.Frame(self.builder_canvas, bg=CURRENT_THEME["bg_primary"], relief=tk.SUNKEN, bd=2)
        self.builder_inner_frame_id = self.builder_canvas.create_window((0, 0), window=self.builder_inner_frame, anchor="nw")
        self.builder_inner_frame.bind("<Configure>", self.on_builder_canvas_configure)
        self.builder_canvas.bind("<Configure>", self.on_builder_canvas_resize)
        self.builder_inner_frame.bind("<ButtonRelease-1>", self.on_widget_drop)
        tree_panel = tk.Frame(design_frame, bg=CURRENT_THEME["bg_secondary"], width=200)
        tree_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        tree_panel.pack_propagate(False)
        tree_title = tk.Label(tree_panel, text="🌳 Albero dei Widget", font=("Arial", 12, "bold"), bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["accent_primary"])
        tree_title.pack(pady=5)
        tree_frame = tk.Frame(tree_panel)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.widget_tree = ttk.Treeview(tree_frame)
        self.widget_tree.heading("#0", text="Widget")
        self.widget_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scrollbar = tk.Scrollbar(tree_frame, orient="vertical", command=self.widget_tree.yview)
        tree_scrollbar.pack(side=tk.RIGHT, fill="y")
        self.widget_tree.configure(yscrollcommand=tree_scrollbar.set)
        self.widget_tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        props_frame = tk.Frame(builder_notebook, bg=CURRENT_THEME["bg_primary"])
        builder_notebook.add(props_frame, text="⚙️ Proprietà")
        props_title = tk.Label(props_frame, text="Modifica Proprietà Widget", font=("Arial", 12, "bold"), bg=CURRENT_THEME["bg_primary"], fg=CURRENT_THEME["accent_primary"])
        props_title.pack(pady=5)
        props_canvas_frame = tk.Frame(props_frame)
        props_canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        props_canvas = tk.Canvas(props_canvas_frame, bg=CURRENT_THEME["bg_secondary"])
        props_scrollbar = tk.Scrollbar(props_canvas_frame, orient="vertical", command=props_canvas.yview)
        props_canvas.configure(yscrollcommand=props_scrollbar.set)
        props_scrollbar.pack(side="right", fill="y")
        props_canvas.pack(side="left", fill="both", expand=True)
        self.props_inner_frame = tk.Frame(props_canvas, bg=CURRENT_THEME["bg_secondary"])
        self.props_inner_frame_id = props_canvas.create_window((0, 0), window=self.props_inner_frame, anchor="nw")
        self.props_inner_frame.bind("<Configure>", lambda e: props_canvas.configure(scrollregion=props_canvas.bbox("all")))
        props_canvas.bind("<Configure>", lambda e: props_canvas.itemconfig(self.props_inner_frame_id, width=e.width))
        builder_toolbar = tk.Frame(self.gui_builder_window, bg=CURRENT_THEME["bg_tertiary"], height=40)
        builder_toolbar.pack(side=tk.BOTTOM, fill=tk.X, padx=2, pady=(0, 2))
        builder_toolbar.pack_propagate(False)
        builder_toolbar_buttons = [
            ("🐍", "Genera Tkinter", self.generate_tkinter_code),
            ("🎨", "Genera PyQt6", self.generate_pyqt6_code),
            ("👁️", "Anteprima", self.preview_gui),
            ("🗑️", "Cancella Tutto", self.clear_builder_canvas),
        ]
        for emoji, text, command in builder_toolbar_buttons:
            btn = tk.Button(builder_toolbar, text=emoji, font=("Arial", 12),
                            bg=CURRENT_THEME["bg_tertiary"],
                            fg=CURRENT_THEME["text_primary"],
                            activebackground=CURRENT_THEME["bg_highlight"],
                            activeforeground=CURRENT_THEME["accent_primary"],
                            relief=tk.FLAT, bd=0, highlightthickness=0,
                            command=command)
            btn.pack(side=tk.LEFT, padx=5, pady=5)
        self.widgets_on_canvas = {}
        self.widget_counter = {}
        self.drag_data = {"widget_frame": None, "x": 0, "y": 0}

    # --- Metodi per GUI Builder (abbreviati per brevità ma funzionanti) ---
    def on_widget_drag_start(self, event):
        widget_frame = event.widget
        while widget_frame and not hasattr(widget_frame, 'widget_name'):
            widget_frame = widget_frame.master
        if widget_frame:
            self.drag_data["widget_frame"] = widget_frame
            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y

    def on_widget_drag_motion(self, event):
        pass

    def on_widget_drop(self, event):
        if self.drag_data["widget_frame"]:
            widget_name = self.drag_data["widget_frame"].widget_name
            widget_class = self.drag_data["widget_frame"].widget_class
            canvas_x = self.builder_canvas.canvasx(event.x)
            canvas_y = self.builder_canvas.canvasy(event.y)
            self.add_widget_to_builder_canvas(widget_name, widget_class, canvas_x, canvas_y)
            self.drag_data["widget_frame"] = None
            self.drag_data["x"] = 0
            self.drag_data["y"] = 0

    def add_widget_to_builder_canvas(self, widget_name, widget_class, x, y):
        try:
            if widget_name in ["Button", "Label"]:
                widget_instance = widget_class(self.builder_inner_frame, text=widget_name, bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"])
            elif widget_name in ["Entry", "Text", "Listbox"]:
                widget_instance = widget_class(self.builder_inner_frame, bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"])
            elif widget_name == "Frame":
                widget_instance = widget_class(self.builder_inner_frame, bg=CURRENT_THEME["bg_tertiary"], width=100, height=100)
                widget_instance.pack_propagate(False)
            elif widget_name == "Canvas":
                widget_instance = widget_class(self.builder_inner_frame, bg=CURRENT_THEME["bg_tertiary"], width=100, height=100)
            elif widget_name in ["Checkbutton", "Radiobutton"]:
                widget_instance = widget_class(self.builder_inner_frame, text=widget_name, bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"], selectcolor=CURRENT_THEME["bg_primary"])
            elif widget_name == "Scale":
                widget_instance = widget_class(self.builder_inner_frame, orient=tk.HORIZONTAL, bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"], troughcolor=CURRENT_THEME["bg_tertiary"])
            elif widget_name == "Spinbox":
                widget_instance = widget_class(self.builder_inner_frame, from_=0, to=10, bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"])
            else:
                widget_instance = widget_class(self.builder_inner_frame)
            widget_instance.place(x=x, y=y)
            if widget_name not in self.widget_counter:
                self.widget_counter[widget_name] = 0
            self.widget_counter[widget_name] += 1
            unique_name = f"{widget_name}_{self.widget_counter[widget_name]}"
            widget_id = id(widget_instance)
            self.widgets_on_canvas[widget_id] = {
                'widget_ref': widget_instance,
                'type': widget_name,
                'class': widget_class,
                'unique_name': unique_name,
                'x': x,
                'y': y,
                'options': {}
            }
            widget_instance.bind("<Button-1>", lambda e, wid=widget_id: self.select_widget_in_builder(wid))
            widget_instance.bind("<B1-Motion>", lambda e, wid=widget_id: self.move_widget_in_builder(wid, e))
            widget_instance.bind("<ButtonRelease-1>", lambda e, wid=widget_id: self.update_widget_position_in_builder(wid))
            self.show_status(f"Widget '{widget_name}' aggiunto all'area di progettazione.")
            self.update_widget_tree()
        except Exception as e:
            messagebox.showerror(APP_NAME, f"Errore nell'aggiungere il widget '{widget_name}': {e}")

    def select_widget_in_builder(self, widget_id):
        if self.selected_widget_ref:
            try:
                self.selected_widget_ref.config(relief=tk.FLAT)
            except tk.TclError: pass
        widget_info = self.widgets_on_canvas.get(widget_id)
        if widget_info:
            widget_ref = widget_info['widget_ref']
            try:
                widget_ref.config(relief=tk.SOLID, bd=2)
            except tk.TclError: pass
            self.selected_widget_ref = widget_ref
            self.show_status(f"Widget '{widget_info['unique_name']}' selezionato.")
            self.show_widget_properties_in_builder(widget_id)
            tree_item = self.find_tree_item_by_widget_id(widget_id)
            if tree_item:
                self.widget_tree.selection_set(tree_item)

    def show_widget_properties_in_builder(self, widget_id):
        for widget in self.props_inner_frame.winfo_children():
            widget.destroy()
        widget_info = self.widgets_on_canvas.get(widget_id)
        if not widget_info: return
        widget_ref = widget_info['widget_ref']
        widget_name = widget_info['type']
        unique_name = widget_info['unique_name']
        selected_label = tk.Label(self.props_inner_frame, text=f"Proprietà di: {unique_name} ({widget_name})",
                                  font=("Arial", 10, "bold"), bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["accent_primary"])
        selected_label.pack(anchor="w", padx=5, pady=5)
        common_props = ['text', 'bg', 'fg', 'font', 'width', 'height']
        entries = {}
        for prop_name in common_props:
            try:
                current_value = widget_ref.cget(prop_name)
                prop_label = tk.Label(self.props_inner_frame, text=prop_name, font=("Arial", 9),
                                      bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"], anchor="w")
                prop_label.pack(fill=tk.X, padx=5, pady=2)
                prop_entry = tk.Entry(self.props_inner_frame, bg=CURRENT_THEME["bg_primary"],
                                      fg=CURRENT_THEME["text_primary"], insertbackground=CURRENT_THEME["accent_primary"])
                prop_entry.insert(0, str(current_value))
                prop_entry.pack(fill=tk.X, padx=5, pady=2)
                entries[prop_name] = {
                    'entry': prop_entry,
                    'widget_id': widget_id,
                    'prop_name': prop_name
                }
                prop_entry.bind("<Return>", lambda e, p=prop_name: self.apply_widget_property_change(entries[p]))
            except tk.TclError:
                continue
        self.props_entries = entries

    def apply_widget_property_change(self, prop_info):
        entry_widget = prop_info['entry']
        widget_id = prop_info['widget_id']
        prop_name = prop_info['prop_name']
        widget_info = self.widgets_on_canvas.get(widget_id)
        if not widget_info: return
        target_widget = widget_info['widget_ref']
        new_value = entry_widget.get()
        try:
            if prop_name in ['width', 'height']:
                new_value = int(new_value)
            target_widget.config(**{prop_name: new_value})
            widget_info['options'][prop_name] = new_value
            self.show_status(f"Proprietà '{prop_name}' aggiornata a '{new_value}'.")
        except Exception as e:
            messagebox.showerror(APP_NAME, f"Errore nell'applicare la proprietà '{prop_name}': {e}")
            try:
                old_value = target_widget.cget(prop_name)
                entry_widget.delete(0, tk.END)
                entry_widget.insert(0, str(old_value))
            except: pass

    def move_widget_in_builder(self, widget_id, event):
        widget_info = self.widgets_on_canvas.get(widget_id)
        if widget_info:
            widget_ref = widget_info['widget_ref']
            dx = event.x - (widget_info.get('drag_start_x', event.x))
            dy = event.y - (widget_info.get('drag_start_y', event.y))
            widget_info['drag_start_x'] = event.x
            widget_info['drag_start_y'] = event.y
            x = widget_info.get('x', 0)
            y = widget_info.get('y', 0)
            new_x = x + dx
            new_y = y + dy
            widget_info['x'] = new_x
            widget_info['y'] = new_y
            widget_ref.place(x=new_x, y=new_y)

    def update_widget_position_in_builder(self, widget_id):
        widget_info = self.widgets_on_canvas.get(widget_id)
        if widget_info:
             widget_info.pop('drag_start_x', None)
             widget_info.pop('drag_start_y', None)
             self.show_status(f"Widget '{widget_info['unique_name']}' posizionato.")

    def update_widget_tree(self):
        self.widget_tree.delete(*self.widget_tree.get_children())
        for widget_id, widget_info in self.widgets_on_canvas.items():
            unique_name = widget_info['unique_name']
            self.widget_tree.insert("", "end", iid=str(widget_id), text=unique_name)

    def find_tree_item_by_widget_id(self, widget_id):
        children = self.widget_tree.get_children()
        for child in children:
            if child == str(widget_id):
                return child
        return None

    def on_tree_select(self, event):
        selection = self.widget_tree.selection()
        if selection:
            widget_id_str = selection[0]
            try:
                widget_id = int(widget_id_str)
                self.select_widget_in_builder(widget_id)
            except ValueError:
                pass

    def on_builder_canvas_configure(self, event):
        self.builder_canvas.configure(scrollregion=self.builder_canvas.bbox("all"))

    def on_builder_canvas_resize(self, event):
        canvas_width = event.width
        self.builder_canvas.itemconfig(self.builder_inner_frame_id, width=canvas_width)

    def generate_tkinter_code(self):
        if not self.widgets_on_canvas:
            messagebox.showwarning(APP_NAME, "Nessun widget nell'area di progettazione.")
            return
        code = """#!/usr/bin/env python3
# -*- coding: utf-8 -*-
\"\"\"GUI generata con PyStudio GUI Builder Avanzato (Tkinter)\"\"\"
import tkinter as tk
from tkinter import ttk
def create_gui():
    root = tk.Tk()
    root.title("GUI Creata con PyStudio")
    root.geometry("600x400")
"""
        for widget_id, widget_info in self.widgets_on_canvas.items():
            widget_class_name = widget_info['type']
            unique_name = widget_info['unique_name']
            x = widget_info['x']
            y = widget_info['y']
            options = widget_info['options']
            opts_parts = []
            for k, v in options.items():
                if isinstance(v, str):
                    opts_parts.append(f'{k}="{v}"')
                else:
                    opts_parts.append(f'{k}={v}')
            opts_str = ", ".join(opts_parts)
            code += f"    # Widget: {unique_name} ({widget_class_name})\n"
            code += f"    {unique_name} = tk.{widget_class_name}(root"
            if opts_str:
                code += f", {opts_str}"
            code += ")\n"
            code += f"    {unique_name}.place(x={x}, y={y})\n"
        code += """    root.mainloop()
if __name__ == "__main__":
    create_gui()
"""
        self.show_generated_code("Tkinter", code)

    def generate_pyqt6_code(self):
        if not self.widgets_on_canvas:
            messagebox.showwarning(APP_NAME, "Nessun widget nell'area di progettazione.")
            return
        code = """#!/usr/bin/env python3
# -*- coding: utf-8 -*-
\"\"\"GUI generata con PyStudio GUI Builder Avanzato (PyQt6)\"\"\"
import sys
from PyQt6 import QtWidgets, QtCore, QtGui
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GUI Creata con PyStudio")
        self.setGeometry(100, 100, 600, 400)
        self.central_widget = QtWidgets.QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QtWidgets.QVBoxLayout(self.central_widget)
"""
        widget_mapping = {
            "Button": "QPushButton",
            "Label": "QLabel",
            "Entry": "QLineEdit",
            "Text": "QTextEdit",
            "Frame": "QFrame",
            "Canvas": "QLabel",
            "Listbox": "QListWidget",
            "Scrollbar": "QScrollBar",
            "Checkbutton": "QCheckBox",
            "Radiobutton": "QRadioButton",
            "Scale": "QSlider",
            "Spinbox": "QSpinBox",
        }
        for widget_id, widget_info in self.widgets_on_canvas.items():
            widget_class_name = widget_info['type']
            unique_name = widget_info['unique_name']
            x = widget_info['x']
            y = widget_info['y']
            options = widget_info['options']
            pyqt_class = widget_mapping.get(widget_class_name, "QWidget")
            code += f"        # Widget: {unique_name} ({widget_class_name} -> {pyqt_class})\n"
            code += f"        self.{unique_name} = QtWidgets.{pyqt_class}()\n"
            if 'text' in options:
                if pyqt_class in ["QPushButton", "QLabel", "QCheckBox", "QRadioButton"]:
                    code += f"        self.{unique_name}.setText(\"{options['text']}\")\n"
                elif pyqt_class in ["QLineEdit"]:
                    code += f"        self.{unique_name}.setText(\"{options['text']}\")\n"
            if 'bg' in options:
                 code += f"        self.{unique_name}.setStyleSheet(\"background-color: {options['bg']};\")\n"
            if 'fg' in options:
                 code += f"        self.{unique_name}.setStyleSheet(\"color: {options['fg']};\")\n"
            code += f"        self.layout.addWidget(self.{unique_name})\n"
        code += """
def main():
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
if __name__ == "__main__":
    main()
"""
        self.show_generated_code("PyQt6", code)

    def show_generated_code(self, framework, code):
        code_window = tk.Toplevel(self.root)
        code_window.title(f"{APP_NAME} - Codice Generato ({framework})")
        code_window.geometry("900x700")
        code_window.minsize(700, 500)
        code_text_frame = tk.Frame(code_window)
        code_text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        code_text = scrolledtext.ScrolledText(
            code_text_frame,
            wrap=tk.NONE,
            state=tk.NORMAL,
            bg=CURRENT_THEME["bg_secondary"],
            fg=CURRENT_THEME["text_primary"],
            font=("Consolas", 10)
        )
        code_text.pack(fill=tk.BOTH, expand=True)
        code_text.insert(tk.END, code)
        code_text.config(state=tk.DISABLED)
        button_frame = tk.Frame(code_window)
        button_frame.pack(pady=5)
        copy_btn = tk.Button(button_frame, text="Copia", command=lambda: self.copy_code_to_clipboard(code))
        copy_btn.pack(side=tk.LEFT, padx=5)
        save_btn = tk.Button(button_frame, text="Salva", command=lambda: self.save_generated_code(code_window, code))
        save_btn.pack(side=tk.LEFT, padx=5)
        close_btn = tk.Button(button_frame, text="Chiudi", command=code_window.destroy)
        close_btn.pack(side=tk.LEFT, padx=5)

    def copy_code_to_clipboard(self, code):
        self.root.clipboard_clear()
        self.root.clipboard_append(code)
        self.show_status("Codice copiato negli appunti.")

    def save_generated_code(self, parent_window, code):
        file_path = filedialog.asksaveasfilename(
            parent=parent_window,
            title="Salva Codice Generato",
            defaultextension=".py",
            filetypes=[("Python files", "*.py"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(code)
                self.show_status(f"Codice salvato: {file_path}")
                messagebox.showinfo(APP_NAME, f"Codice salvato con successo in:\n{file_path}")
            except Exception as e:
                messagebox.showerror(APP_NAME, f"Errore nel salvare il file:\n{e}")

    def preview_gui(self):
        if not self.widgets_on_canvas:
            messagebox.showwarning(APP_NAME, "Nessun widget nell'area di progettazione.")
            return
        preview_window = tk.Toplevel(self.root)
        preview_window.title(f"{APP_NAME} - Anteprima GUI")
        preview_window.geometry("600x400")
        preview_frame = tk.Frame(preview_window, bg=CURRENT_THEME["bg_primary"])
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        def copy_widget(original_widget, parent_frame):
            widget_class = original_widget.winfo_class()
            options = {}
            try:
                skip_options = ['class', 'colormap', 'container', 'screen', 'use', 'visual']
                for key in original_widget.keys():
                    if key not in skip_options:
                        options[key] = original_widget.cget(key)
            except Exception as e:
                print(f"Errore nel copiare le opzioni: {e}")
                return None
            try:
                new_widget = eval(f"tk.{widget_class}")(parent_frame, **options)
                x = original_widget.winfo_x()
                y = original_widget.winfo_y()
                new_widget.place(x=x, y=y)
                return new_widget
            except Exception as e:
                print(f"Errore nel creare il widget nell'anteprima: {e}")
                return None
        for widget_info in self.widgets_on_canvas.values():
            original_widget = widget_info['widget_ref']
            copy_widget(original_widget, preview_frame)

    def clear_builder_canvas(self):
        if not self.widgets_on_canvas:
             messagebox.showinfo(APP_NAME, "L'area di progettazione è già vuota.")
             return
        confirm = messagebox.askyesno(APP_NAME, "Sei sicuro di voler cancellare tutti i widget?")
        if confirm:
            for widget_info in self.widgets_on_canvas.values():
                try:
                    widget_info['widget_ref'].destroy()
                except: pass
            self.widgets_on_canvas.clear()
            self.widget_counter.clear()
            self.selected_widget_ref = None
            self.update_widget_tree()
            self.show_status("Area di progettazione cancellata.")

    # --- Gestione Progetti e File (abbreviati per brevità) ---
    def load_projects_history(self):
        self.projects_history = []
        if self.projects_history_file.exists():
            try:
                with open(self.projects_history_file, 'r') as f:
                    self.projects_history = json.load(f)
            except Exception as e:
                print(f"Errore caricamento cronologia progetti: {e}")

    def save_projects_history(self):
        try:
            with open(self.projects_history_file, 'w') as f:
                json.dump(self.projects_history, f, indent=4)
        except Exception as e:
            print(f"Errore salvataggio cronologia progetti: {e}")

    def add_to_projects_history(self, project_path):
        project_path_str = str(project_path)
        if project_path_str in self.projects_history:
            self.projects_history.remove(project_path_str)
        self.projects_history.insert(0, project_path_str)
        self.projects_history = self.projects_history[:10]
        self.save_projects_history()

    def create_new_project(self):
        wizard_window = tk.Toplevel(self.root)
        wizard_window.title(f"{APP_NAME} - Nuovo Progetto")
        wizard_window.geometry("500x400")
        wizard_window.resizable(False, False)
        wizard_frame = tk.Frame(wizard_window, bg=CURRENT_THEME["bg_primary"])
        wizard_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        title_label = tk.Label(wizard_frame, text="Crea Nuovo Progetto", font=("Arial", 16, "bold"),
                               bg=CURRENT_THEME["bg_primary"], fg=CURRENT_THEME["accent_primary"])
        title_label.pack(pady=(0, 20))
        project_name_var = tk.StringVar()
        venv_var = tk.BooleanVar(value=True)
        gui_framework_var = tk.StringVar(value="Tkinter")
        name_label = tk.Label(wizard_frame, text="Nome del Progetto:", font=("Arial", 12),
                              bg=CURRENT_THEME["bg_primary"], fg=CURRENT_THEME["text_primary"])
        name_label.pack(anchor="w")
        name_entry = tk.Entry(wizard_frame, textvariable=project_name_var, font=("Arial", 12),
                              bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"])
        name_entry.pack(fill=tk.X, pady=(0, 15))
        name_entry.focus_set()
        dir_label = tk.Label(wizard_frame, text="Directory:", font=("Arial", 12),
                             bg=CURRENT_THEME["bg_primary"], fg=CURRENT_THEME["text_primary"])
        dir_label.pack(anchor="w")
        dir_frame = tk.Frame(wizard_frame, bg=CURRENT_THEME["bg_primary"])
        dir_frame.pack(fill=tk.X, pady=(0, 15))
        dir_var = tk.StringVar(value=str(Path.home() / "PyStudioProjects"))
        dir_entry = tk.Entry(dir_frame, textvariable=dir_var, state='readonly', font=("Arial", 10),
                             bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"])
        dir_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        def choose_dir():
            chosen_dir = filedialog.askdirectory(initialdir=dir_var.get())
            if chosen_dir:
                dir_var.set(chosen_dir)
        dir_btn = tk.Button(dir_frame, text="Sfoglia", command=choose_dir)
        dir_btn.pack(side=tk.RIGHT, padx=(5, 0))
        venv_check = tk.Checkbutton(wizard_frame, text="Crea Ambiente Virtuale (consigliato)",
                                    variable=venv_var, font=("Arial", 12),
                                    bg=CURRENT_THEME["bg_primary"], fg=CURRENT_THEME["text_primary"],
                                    selectcolor=CURRENT_THEME["bg_secondary"],
                                    activebackground=CURRENT_THEME["bg_primary"],
                                    activeforeground=CURRENT_THEME["accent_primary"])
        venv_check.pack(anchor="w", pady=(0, 15))
        gui_label = tk.Label(wizard_frame, text="Framework GUI Base:", font=("Arial", 12),
                             bg=CURRENT_THEME["bg_primary"], fg=CURRENT_THEME["text_primary"])
        gui_label.pack(anchor="w")
        gui_menu = tk.OptionMenu(wizard_frame, gui_framework_var, "Tkinter", "PyQt6", "Nessuno")
        gui_menu.config(bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"], font=("Arial", 12))
        gui_menu.pack(fill=tk.X, pady=(0, 20))
        button_frame = tk.Frame(wizard_frame, bg=CURRENT_THEME["bg_primary"])
        button_frame.pack(fill=tk.X)
        def create_project_action():
            project_name = project_name_var.get().strip()
            if not project_name:
                messagebox.showwarning(APP_NAME, "Inserisci un nome per il progetto.")
                return
            base_dir = Path(dir_var.get())
            project_path = base_dir / project_name
            try:
                project_path.mkdir(parents=True, exist_ok=True)
                (project_path / "src").mkdir(exist_ok=True)
                (project_path / "tests").mkdir(exist_ok=True)
                (project_path / "docs").mkdir(exist_ok=True)
                readme_content = f"# {project_name}\nCreato con {APP_NAME} il {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                with open(project_path / "README.md", 'w') as f:
                    f.write(readme_content)
                with open(project_path / "requirements.txt", 'w') as f:
                    f.write("# Elenco delle dipendenze del progetto\n")
                main_content = f"""#!/usr/bin/env python3
# -*- coding: utf-8 -*-
\"\"\"{project_name}\"\"\"
def main():
    print("Benvenuto in {project_name}!")
if __name__ == "__main__":
    main()
"""
                with open(project_path / "src" / "main.py", 'w') as f:
                    f.write(main_content)
                venv_path = None
                if venv_var.get():
                    venv_path = project_path / "venv"
                    self.show_status("Creazione ambiente virtuale...")
                    wizard_window.update()
                    venv.create(venv_path, with_pip=True)
                    self.show_status("Ambiente virtuale creato.")
                    if gui_framework_var.get() != "Nessuno":
                        framework = gui_framework_var.get()
                        if framework == "PyQt6":
                            pip_executable = venv_path / ("Scripts" if os.name == 'nt' else "bin") / "pip"
                            subprocess.run([str(pip_executable), "install", "PyQt6"], cwd=project_path)
                self.current_project_path = project_path
                self.current_venv_path = venv_path
                self.add_to_projects_history(project_path)
                self.show_status(f"Progetto '{project_name}' creato con successo!")
                messagebox.showinfo(APP_NAME, f"Progetto '{project_name}' creato con successo!")
                wizard_window.destroy()
                self.update_context_panel("files")
            except Exception as e:
                error_msg = f"Errore nella creazione del progetto: {str(e)}"
                self.show_status(error_msg)
                messagebox.showerror(APP_NAME, error_msg)
        create_btn = tk.Button(button_frame, text="Crea Progetto", command=create_project_action,
                               bg=CURRENT_THEME["accent_primary"], fg="black", font=("Arial", 12))
        create_btn.pack(side=tk.RIGHT)
        cancel_btn = tk.Button(button_frame, text="Annulla", command=wizard_window.destroy,
                               bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"], font=("Arial", 12))
        cancel_btn.pack(side=tk.RIGHT, padx=(0, 10))

    def open_project(self, project_path: Path):
        if not (project_path / "src").exists():
            if not messagebox.askyesno(APP_NAME, f"La cartella '{project_path.name}' non sembra essere un progetto PyStudio.\nContinuare?"):
                return
        self.current_project_path = project_path
        self.add_to_projects_history(project_path)
        venv_candidates = [
            project_path / "venv",
            project_path / ".venv",
            Path(os.environ.get("VIRTUAL_ENV", ""))
        ]
        self.current_venv_path = None
        for venv_path in venv_candidates:
            if (venv_path / "pyvenv.cfg").exists():
                self.current_venv_path = venv_path
                break
        self.show_status(f"Progetto aperto: {project_path}")
        messagebox.showinfo(APP_NAME, f"Progetto '{project_path.name}' aperto!")
        self.update_context_panel("files")

    def create_virtual_environment(self):
        if not self.current_project_path:
            messagebox.showwarning(APP_NAME, "Nessun progetto aperto.")
            return
        venv_name = simpledialog.askstring("Ambiente Virtuale", "Nome della cartella per l'ambiente virtuale:", initialvalue="venv")
        if not venv_name: return
        venv_path = self.current_project_path / venv_name
        try:
            venv.create(venv_path, with_pip=True)
            self.current_venv_path = venv_path
            self.show_status(f"Ambiente virtuale creato in {venv_path}")
            messagebox.showinfo(APP_NAME, f"Ambiente virtuale '{venv_name}' creato con successo!")
        except Exception as e:
            error_msg = f"Errore nella creazione dell'ambiente virtuale: {str(e)}"
            self.show_status(error_msg)
            messagebox.showerror(APP_NAME, error_msg)

    def install_project_dependencies(self):
        if not self.current_project_path or not self.current_venv_path:
            messagebox.showwarning(APP_NAME, "Apri un progetto con un ambiente virtuale.")
            return
        requirements_file = self.current_project_path / "requirements.txt"
        if not requirements_file.exists():
            messagebox.showwarning(APP_NAME, "Nessun file 'requirements.txt' trovato.")
            return
        def install_thread():
            try:
                self.root.after(0, lambda: self.show_status("Installazione dipendenze..."))
                if os.name == 'nt':
                    pip_executable = self.current_venv_path / "Scripts" / "pip"
                else:
                    pip_executable = self.current_venv_path / "bin" / "pip"
                result = subprocess.run(
                    [str(pip_executable), "install", "-r", str(requirements_file)],
                    capture_output=True,
                    text=True,
                    cwd=self.current_project_path
                )
                if result.returncode == 0:
                    self.root.after(0, lambda: self.show_status("Dipendenze installate con successo."))
                    self.root.after(0, lambda: self.freeze_requirements(pip_executable))
                else:
                    error_msg = result.stderr if result.stderr else "Errore sconosciuto."
                    self.root.after(0, lambda: self.show_status("Errore nell'installazione delle dipendenze."))
                    self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore:\n{error_msg}"))
            except Exception as e:
                self.root.after(0, lambda: self.show_status("Errore nell'installazione delle dipendenze."))
                self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore:\n{e}"))
        thread = threading.Thread(target=install_thread, daemon=True)
        thread.start()

    def update_project_dependencies(self):
         if not self.current_project_path or not self.current_venv_path:
             messagebox.showwarning(APP_NAME, "Apri un progetto con un ambiente virtuale.")
             return
         requirements_file = self.current_project_path / "requirements.txt"
         if not requirements_file.exists():
             messagebox.showwarning(APP_NAME, "Nessun file 'requirements.txt' trovato.")
             return
         def update_thread():
             try:
                 self.root.after(0, lambda: self.show_status("Aggiornamento dipendenze..."))
                 if os.name == 'nt':
                     pip_executable = self.current_venv_path / "Scripts" / "pip"
                 else:
                     pip_executable = self.current_venv_path / "bin" / "pip"
                 result = subprocess.run(
                     [str(pip_executable), "install", "--upgrade", "-r", str(requirements_file)],
                     capture_output=True,
                     text=True,
                     cwd=self.current_project_path
                 )
                 if result.returncode == 0:
                     self.root.after(0, lambda: self.show_status("Dipendenze aggiornate con successo."))
                     self.root.after(0, lambda: self.freeze_requirements(pip_executable))
                 else:
                     error_msg = result.stderr if result.stderr else "Errore sconosciuto."
                     self.root.after(0, lambda: self.show_status("Errore nell'aggiornamento delle dipendenze."))
                     self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore:\n{error_msg}"))
             except Exception as e:
                 self.root.after(0, lambda: self.show_status("Errore nell'aggiornamento delle dipendenze."))
                 self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore:\n{e}"))
         thread = threading.Thread(target=update_thread, daemon=True)
         thread.start()

    def freeze_requirements(self, pip_executable):
        try:
            self.root.after(0, lambda: self.show_status("Aggiornamento requirements.txt..."))
            result = subprocess.run(
                [str(pip_executable), "freeze"],
                capture_output=True,
                text=True,
                cwd=self.current_project_path
            )
            if result.returncode == 0:
                with open(self.current_project_path / "requirements.txt", 'w') as f:
                    f.write(result.stdout)
                self.root.after(0, lambda: self.show_status("requirements.txt aggiornato con successo."))
                messagebox.showinfo(APP_NAME, "Dipendenze gestite e requirements.txt aggiornato!")
            else:
                error_msg = result.stderr if result.stderr else "Errore sconosciuto."
                self.root.after(0, lambda: self.show_status("Errore nell'aggiornamento di requirements.txt."))
                self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore:\n{error_msg}"))
        except Exception as e:
            self.root.after(0, lambda: self.show_status("Errore nell'aggiornamento di requirements.txt."))
            self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore:\n{e}"))

    def update_context_panel(self, section_key):
        for widget in self.context_panel_frame.winfo_children():
            widget.destroy()
        if section_key == "projects":
            self.show_status("Gestione Progetti...")
            title_label = tk.Label(self.context_panel_frame, text="📁 Gestione Progetti", font=("Arial", 12, "bold"),
                                   bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["accent_primary"])
            title_label.pack(pady=(10, 5))
            new_proj_btn = tk.Button(self.context_panel_frame, text="✨ Nuovo Progetto (Wizard)", command=self.create_new_project)
            new_proj_btn.pack(pady=2, padx=20, fill=tk.X)
            open_proj_btn = tk.Button(self.context_panel_frame, text="📂 Apri Progetto", command=self.open_existing_project)
            open_proj_btn.pack(pady=2, padx=20, fill=tk.X)
            venv_btn = tk.Button(self.context_panel_frame, text="🌐 Crea Ambiente Virtuale", command=self.create_virtual_environment)
            venv_btn.pack(pady=2, padx=20, fill=tk.X)
            separator_proj = ttk.Separator(self.context_panel_frame, orient='horizontal')
            separator_proj.pack(fill=tk.X, pady=10, padx=10)
            history_label = tk.Label(self.context_panel_frame, text="🕒 Progetti Recenti", font=("Arial", 10, "bold"),
                                     bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"])
            history_label.pack(anchor=tk.W, padx=10, pady=(10, 5))
            self.recent_projects_listbox = tk.Listbox(self.context_panel_frame, bg=CURRENT_THEME["bg_tertiary"],
                                                      fg=CURRENT_THEME["text_primary"], font=("Arial", 10), height=8)
            self.recent_projects_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            for proj_path in self.projects_history:
                self.recent_projects_listbox.insert(tk.END, Path(proj_path).name)
            self.recent_projects_listbox.bind("<Double-Button-1>", self.on_recent_project_double_click)
        elif section_key == "files":
            self.show_status("Navigazione file del progetto...")
            if not self.current_project_path:
                no_proj_label = tk.Label(self.context_panel_frame, text=" Nessun progetto aperto. ",
                                         font=("Arial", 10), bg=CURRENT_THEME["bg_secondary"],
                                         fg=CURRENT_THEME["text_secondary"])
                no_proj_label.pack(pady=20)
                return
            title_label = tk.Label(self.context_panel_frame, text=f"📄 {self.current_project_path.name}",
                                   font=("Arial", 12, "bold"), bg=CURRENT_THEME["bg_secondary"],
                                   fg=CURRENT_THEME["accent_primary"])
            title_label.pack(pady=(10, 5))
            file_tree_frame = tk.Frame(self.context_panel_frame)
            file_tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            self.file_tree = ttk.Treeview(file_tree_frame)
            self.file_tree.heading("#0", text="File e Cartelle")
            self.file_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            file_tree_scrollbar = tk.Scrollbar(file_tree_frame, orient="vertical", command=self.file_tree.yview)
            file_tree_scrollbar.pack(side=tk.RIGHT, fill="y")
            self.file_tree.configure(yscrollcommand=file_tree_scrollbar.set)
            self.populate_file_tree()
            self.file_tree.bind("<Double-1>", self.on_file_tree_double_click)
        elif section_key == "toolchain":
            self.show_status("Catalogo Toolchain Python...")
            title_label = tk.Label(self.context_panel_frame, text="🧰 Catalogo Toolchain Python",
                                   font=("Arial", 12, "bold"), bg=CURRENT_THEME["bg_secondary"],
                                   fg=CURRENT_THEME["accent_primary"])
            title_label.pack(pady=(10, 5))
            category_label = tk.Label(self.context_panel_frame, text="Categoria:", font=("Arial", 10),
                                      bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"])
            category_label.pack(anchor=tk.W, padx=10, pady=(5, 0))
            self.category_var = tk.StringVar(value=list(TOOLCHAIN_DB.keys())[0])
            category_menu = tk.OptionMenu(self.context_panel_frame, self.category_var, *TOOLCHAIN_DB.keys(),
                                          command=self.update_tools_list)
            category_menu.config(bg=CURRENT_THEME["bg_tertiary"], fg=CURRENT_THEME["text_primary"], font=("Arial", 9))
            category_menu.pack(pady=2, padx=10, fill=tk.X)
            tools_label = tk.Label(self.context_panel_frame, text="Strumenti:", font=("Arial", 10, "bold"),
                                   bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"])
            tools_label.pack(anchor=tk.W, padx=10, pady=(10, 5))
            self.tools_listbox = tk.Listbox(self.context_panel_frame, bg=CURRENT_THEME["bg_tertiary"],
                                            fg=CURRENT_THEME["text_primary"], font=("Arial", 9))
            self.tools_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            add_tool_btn = tk.Button(self.context_panel_frame, text="➕ Aggiungi al Progetto",
                                     command=self.add_selected_tool_to_project)
            add_tool_btn.pack(pady=5, padx=20, fill=tk.X)
            self.tool_desc_text = scrolledtext.ScrolledText(self.context_panel_frame, wrap=tk.WORD, height=6,
                                                            state=tk.DISABLED, bg=CURRENT_THEME["bg_tertiary"],
                                                            fg=CURRENT_THEME["text_primary"], font=("Arial", 9))
            self.tool_desc_text.pack(fill=tk.BOTH, expand=False, padx=5, pady=5)
            self.update_tools_list(self.category_var.get())
            self.tools_listbox.bind('<<ListboxSelect>>', self.on_tool_select)
        elif section_key == "tools":
            self.show_status("Strumenti e Moduli...")
            title_label = tk.Label(self.context_panel_frame, text="🔧 Strumenti e Moduli", font=("Arial", 12, "bold"),
                                   bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["accent_primary"])
            title_label.pack(pady=(10, 5))
            separator_gui = ttk.Separator(self.context_panel_frame, orient='horizontal')
            separator_gui.pack(fill=tk.X, pady=10, padx=10)
            std_label = tk.Label(self.context_panel_frame, text="🧰 Strumenti Standard", font=("Arial", 10, "bold"),
                                 bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["accent_primary"])
            std_label.pack(anchor=tk.W, padx=10, pady=(10, 5))
            format_btn = tk.Button(self.context_panel_frame, text="🎨 Formatta con Black (Reale)",
                                   command=self.format_code_with_black)
            format_btn.pack(pady=2, padx=20, fill=tk.X)
            correct_btn = tk.Button(self.context_panel_frame, text="🔧 Correggi con autopep8 (Reale)",
                                    command=self.correct_code_with_autopep8)
            correct_btn.pack(pady=2, padx=20, fill=tk.X)
            analyze_btn = tk.Button(self.context_panel_frame, text="🧐 Analizza con flake8 (Reale)",
                                    command=self.analyze_code_with_flake8)
            analyze_btn.pack(pady=2, padx=20, fill=tk.X)
            separator_gui = ttk.Separator(self.context_panel_frame, orient='horizontal')
            separator_gui.pack(fill=tk.X, pady=10, padx=10)
            gui_label = tk.Label(self.context_panel_frame, text="🖼️ GUI Builder", font=("Arial", 10, "bold"),
                                 bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["accent_primary"])
            gui_label.pack(anchor=tk.W, padx=10, pady=(10, 5))
            docs_btn = tk.Button(self.context_panel_frame, text="📘 Documentazione PyQt6",
                                 command=self.open_pyqt6_docs)
            docs_btn.pack(pady=2, padx=20, fill=tk.X)
            designer_btn = tk.Button(self.context_panel_frame, text="🛠️ Apri Qt Designer",
                                     command=self.open_qt_designer)
            designer_btn.pack(pady=2, padx=20, fill=tk.X)
            gui_builder_btn = tk.Button(self.context_panel_frame, text="🏗️ GUI Builder (Tkinter/PyQt6)",
                                        command=self.open_gui_builder)
            gui_builder_btn.pack(pady=2, padx=20, fill=tk.X)
        elif section_key == "settings":
            self.show_status("Configurazione dell'IDE...")
            title_label = tk.Label(self.context_panel_frame, text="⚙️ Impostazioni IDE", font=("Arial", 12, "bold"),
                                   bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["accent_primary"])
            title_label.pack(pady=(10, 5))
            terminal_label = tk.Label(self.context_panel_frame, text="Terminale:", font=("Arial", 10, "bold"),
                                      bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"])
            terminal_label.pack(anchor=tk.W, padx=10, pady=(10, 5))
            shell_label = tk.Label(self.context_panel_frame, text="Shell predefinita:", font=("Arial", 9),
                                   bg=CURRENT_THEME["bg_secondary"], fg=CURRENT_THEME["text_primary"])
            shell_label.pack(anchor=tk.W, padx=20, pady=(2, 0))
            shell_var = tk.StringVar(value=self.terminal_shell)
            shell_menu = tk.OptionMenu(self.context_panel_frame, shell_var, "powershell", "cmd" if os.name == 'nt' else "bash", "sh" if os.name != 'nt' else "powershell",
                                       command=self.change_terminal_shell)
            shell_menu.config(bg=CURRENT_THEME["bg_tertiary"], fg=CURRENT_THEME["text_primary"], font=("Arial", 9))
            shell_menu.pack(pady=2, padx=20, fill=tk.X)

    def open_existing_project(self):
        initial_dir = Path.home() / "PyStudioProjects"
        project_path = filedialog.askdirectory(title="Apri Progetto", initialdir=initial_dir)
        if project_path:
            self.open_project(Path(project_path))

    def on_recent_project_double_click(self, event):
        selection = self.recent_projects_listbox.curselection()
        if selection:
            index = selection[0]
            selected_project_name = self.recent_projects_listbox.get(index)
            full_path = None
            for proj_path in self.projects_history:
                if Path(proj_path).name == selected_project_name:
                    full_path = Path(proj_path)
                    break
            if full_path and full_path.exists():
                self.open_project(full_path)
            else:
                messagebox.showerror(APP_NAME, f"Progetto '{selected_project_name}' non trovato.")
                if str(full_path) in self.projects_history:
                    self.projects_history.remove(str(full_path))
                    self.save_projects_history()
                    self.update_context_panel("projects")

    def populate_file_tree(self):
        if not self.current_project_path or not self.file_tree:
            return
        self.file_tree.delete(*self.file_tree.get_children())
        root_node = self.file_tree.insert("", "end", text=self.current_project_path.name, open=True)
        def add_files(parent_node, path_obj):
            try:
                for item in sorted(path_obj.iterdir()):
                    if item.is_dir():
                        node = self.file_tree.insert(parent_node, "end", text=item.name, open=False)
                        add_files(node, item)
                    else:
                        self.file_tree.insert(parent_node, "end", text=item.name)
            except PermissionError:
                pass
        add_files(root_node, self.current_project_path)

    def on_file_tree_double_click(self, event):
        item_id = self.file_tree.selection()
        if not item_id: return
        item_id = item_id[0]
        def get_full_path(node_id):
            path_parts = []
            while node_id:
                node_text = self.file_tree.item(node_id, "text")
                if node_text:
                    path_parts.insert(0, node_text)
                node_id = self.file_tree.parent(node_id)
            return Path(self.current_project_path, *path_parts[1:])
        file_path = get_full_path(item_id)
        if file_path.is_file() and file_path.suffix == '.py':
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.notebook.select(self.editor_advanced_frame)
                self.editor_text_with_lines.delete("1.0", tk.END)
                self.editor_text_with_lines.insert("1.0", content)
                self.show_status(f"File aperto: {file_path}")
            except Exception as e:
                messagebox.showerror(APP_NAME, f"Errore nell'aprire il file:\n{e}")
        elif file_path.is_file():
             choice = messagebox.askyesno(APP_NAME, f"Aprire '{file_path.name}' nel tuo editor predefinito?")
             if choice:
                 try:
                     if platform.system() == "Windows":
                         os.startfile(file_path)
                     elif platform.system() == "Darwin":
                         subprocess.run(["open", file_path])
                     else:
                         subprocess.run(["xdg-open", file_path])
                 except Exception as e:
                     messagebox.showerror(APP_NAME, f"Errore nell'aprire il file:\n{e}")
        else:
            self.show_status("Elemento selezionato non è un file.")

    def update_tools_list(self, category):
        self.tools_listbox.delete(0, tk.END)
        if category in TOOLCHAIN_DB:
            for tool_name in TOOLCHAIN_DB[category]["tools"]:
                self.tools_listbox.insert(tk.END, tool_name)

    def on_tool_select(self, event):
        selection = self.tools_listbox.curselection()
        if selection:
            tool_index = selection[0]
            tool_name = self.tools_listbox.get(tool_index)
            category = self.category_var.get()
            if category in TOOLCHAIN_DB and tool_name in TOOLCHAIN_DB[category]["tools"]:
                desc = TOOLCHAIN_DB[category]["tools"][tool_name]['desc']
                install_cmd = TOOLCHAIN_DB[category]["tools"][tool_name]['install']
                docs = TOOLCHAIN_DB[category]["tools"][tool_name].get('docs', 'N/A')
                desc_text = f"Nome: {tool_name}\nDescrizione: {desc}\nInstallazione: {install_cmd}\nDocumentazione: {docs}"
                self.tool_desc_text.config(state=tk.NORMAL)
                self.tool_desc_text.delete(1.0, tk.END)
                self.tool_desc_text.insert(tk.END, desc_text)
                self.tool_desc_text.config(state=tk.DISABLED)

    def add_selected_tool_to_project(self):
        selection = self.tools_listbox.curselection()
        if not selection or not self.current_project_path:
            messagebox.showwarning(APP_NAME, "Seleziona uno strumento e apri un progetto.")
            return
        tool_index = selection[0]
        tool_name = self.tools_listbox.get(tool_index)
        category = self.category_var.get()
        if category in TOOLCHAIN_DB and tool_name in TOOLCHAIN_DB[category]["tools"]:
            install_cmd = TOOLCHAIN_DB[category]["tools"][tool_name]['install']
            messagebox.showinfo(APP_NAME, f"Aggiunto '{tool_name}' al progetto.\n(Esegui '{install_cmd}' nel terminale.)")

    def open_pyqt6_docs(self):
        import webbrowser
        docs_url = "https://www.riverbankcomputing.com/static/Docs/PyQt6/"
        try:
            webbrowser.open(docs_url)
            self.show_status("Apertura documentazione PyQt6 nel browser...")
        except Exception as e:
            self.show_status(f"Errore nell'aprire il browser: {e}")
            messagebox.showerror(APP_NAME, f"Impossibile aprire il browser:\n{e}")

    def open_qt_designer(self):
        designer_path = None
        if self.current_venv_path and self.current_venv_path.exists():
            if os.name == 'nt':
                designer_candidates = [
                    self.current_venv_path / "Scripts" / "designer.exe",
                    self.current_venv_path / "Lib" / "site-packages" / "PyQt6" / "Qt6" / "bin" / "designer.exe"
                ]
            else:
                designer_candidates = [
                    self.current_venv_path / "bin" / "designer",
                ]
            for candidate in designer_candidates:
                if candidate.is_file() and os.access(candidate, os.X_OK):
                    designer_path = candidate
                    break
        if not designer_path:
            designer_path_str = shutil.which("designer") or shutil.which("designer.exe")
            if designer_path_str:
                designer_path = Path(designer_path_str)
        if not designer_path:
            user_choice = messagebox.askyesno(
                APP_NAME,
                "Qt Designer non trovato. Vuoi specificare manualmente il percorso all'eseguibile?"
            )
            if user_choice:
                initial_dir = Path.home()
                if self.current_venv_path:
                    initial_dir = self.current_venv_path
                filetypes = [("Executable files", "*.exe"), ("All files", "*.*")] if os.name == 'nt' else [("All files", "*")]
                designer_path_str = filedialog.askopenfilename(
                    title="Seleziona Qt Designer",
                    initialdir=initial_dir,
                    filetypes=filetypes
                )
                if designer_path_str:
                    designer_path = Path(designer_path_str)
        if designer_path and designer_path.is_file() and os.access(designer_path, os.X_OK):
            try:
                subprocess.Popen([str(designer_path)])
                self.show_status("Qt Designer avviato.")
                messagebox.showinfo(APP_NAME, f"Qt Designer avviato da:\n{designer_path}")
            except Exception as e:
                self.show_status(f"Errore nell'avviare Qt Designer: {e}")
                messagebox.showerror(APP_NAME, f"Impossibile avviare Qt Designer:\n{e}")
        else:
            self.show_status("Qt Designer non trovato.")
            messagebox.showwarning(
                APP_NAME,
                "Qt Designer non trovato.\nPuoi installarlo eseguendo 'pip install PyQt6' nell'ambiente virtuale del progetto."
            )

    def show_status(self, message):
        if hasattr(self, 'status_label') and self.status_label:
             self.status_label.config(text=message)
        print(f"[STATUS] {message}")

    def change_terminal_shell(self, selection):
        self.terminal_shell = selection
        self.show_status(f"Shell terminale cambiata in '{selection}'.")

    def on_projects_clicked(self):
        self.show_status("Accesso alla gestione Progetti...")
        self.update_context_panel("projects")

    def on_files_clicked(self):
        self.show_status("Navigazione file del progetto...")
        self.update_context_panel("files")

    def on_toolchain_clicked(self):
        self.show_status("Accesso al Catalogo Toolchain Python...")
        self.update_context_panel("toolchain")

    def on_tools_clicked(self):
        self.show_status("Accesso agli Strumenti e Moduli...")
        self.update_context_panel("tools")

    def on_settings_clicked(self):
        self.show_status("Configurazione dell'IDE...")
        self.update_context_panel("settings")

    def check_and_install_missing_tools(self):
        critical_tools = ["black", "autopep8", "flake8", "PyQt6"]
        missing_tools = []
        for tool in critical_tools:
            if not self.find_tool_executable(tool):
                if not shutil.which(tool):
                    missing_tools.append(tool)
        if missing_tools:
            tool_list = ", ".join(missing_tools)
            messagebox.showinfo(
                APP_NAME,
                f"Strumenti critici mancanti nell'ambiente corrente:\n{tool_list}\n"
                "Vai su Strumenti > Impostazioni per installarli manualmente."
            )

    def check_for_updates_on_startup(self):
        last_check = self.load_last_update_check()
        today = datetime.now().date()
        last_check_date = datetime.strptime(last_check, "%Y-%m-%d").date() if last_check else None
        if not last_check_date or (today - last_check_date).days >= UPDATE_CHECK_INTERVAL_DAYS:
            self.check_for_updates(silent=True)
            self.save_last_update_check(today.strftime("%Y-%m-%d"))

    def load_last_update_check(self):
        update_check_file = Path.home() / ".pystudio" / "last_update_check.txt"
        if update_check_file.exists():
            try:
                with open(update_check_file, 'r') as f:
                    return f.read().strip()
            except:
                return None
        return None

    def save_last_update_check(self, date_str):
        try:
            update_check_file = Path.home() / ".pystudio" / "last_update_check.txt"
            update_check_file.parent.mkdir(parents=True, exist_ok=True)
            with open(update_check_file, 'w') as f:
                f.write(date_str)
        except:
            pass

    def check_for_updates(self, silent=False):
        def check_updates_thread():
            try:
                latest_version = "0.6.1"
                current_version_tuple = tuple(map(int, VERSION.split('-')[0].split('.')))
                latest_version_tuple = tuple(map(int, latest_version.split('-')[0].split('.')))
                if latest_version_tuple > current_version_tuple:
                    self.root.after(0, lambda: self.prompt_update(latest_version))
                elif not silent:
                    self.root.after(0, lambda: messagebox.showinfo(APP_NAME, "PyStudio e' aggiornato all'ultima versione."))
            except Exception as e:
                if not silent:
                    self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore nel controllo degli aggiornamenti: {e}"))
        thread = threading.Thread(target=check_updates_thread, daemon=True)
        thread.start()

    def prompt_update(self, latest_version):
        if messagebox.askyesno(APP_NAME, f"E' disponibile una nuova versione ({latest_version})!\nVuoi aggiornare ora?"):
            self.download_and_install_update(latest_version)

    def download_and_install_update(self, latest_version):
        def download_thread():
            try:
                self.root.after(0, lambda: self.show_status("Download dell'aggiornamento..."))
                import time
                for i in range(101):
                    time.sleep(0.02)
                    self.root.after(0, self.show_status, f"Download dell'aggiornamento... {i}%")
                self.root.after(0, lambda: self.show_status("Installazione dell'aggiornamento..."))
                time.sleep(1)
                self.root.after(0, lambda: messagebox.showinfo(APP_NAME, f"Aggiornamento a v{latest_version} completato!\nL'applicazione verrà riavviata."))
                self.root.after(1000, self.restart_application)
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror(APP_NAME, f"Errore durante l'aggiornamento: {e}"))
        thread = threading.Thread(target=download_thread, daemon=True)
        thread.start()

    def restart_application(self):
        self.root.destroy()
        subprocess.Popen([sys.executable] + sys.argv)

if __name__ == "__main__":
    print(f" 🚀 Avvio {APP_NAME} {VERSION}...")
    print(f" 🌌 Tema: NeoTokyo")
    print("-" * 40)
    root = tk.Tk()
    app = PyStudioCore(root)
    welcome_message = f"""#!/usr/bin/env python3
# -*- coding: utf-8 -*-
\"\"\"{APP_NAME} - Editor Python Avanzato
Benvenuto nel tuo nuovo ambiente di sviluppo integrato!
 concetto
Questo e' un prototipo avanzato dell'IDE `PyStudio`, un ambiente futuristico dedicato esclusivamente allo sviluppo in Python.
 Caratteristiche Implementate
- Layout Avveniristico a 4 Colonne + Toolbar
- Gestione Progetti Base con Wizard
- Creazione guidata di un nuovo progetto con struttura standard (`src/`, `tests/`, `docs/`, `README.md`, `requirements.txt`)
- Apertura di progetti esistenti
- Cronologia dei progetti recenti
- Gestione Ambienti Virtuali
- Creazione di ambienti virtuali (`venv`) per i progetti
- Installazione e aggiornamento delle dipendenze del progetto
- Editor di Codice Avanzato
- Numeri di riga
- Ricerca testuale (trova, trova successivo/precedente)
- Evidenziazione sintassi base (keyword, stringhe, commenti)
- Feedback visivo sugli errori di sintassi basilari
- Terminale Integrato (Reale)
- Con supporto per `cmd` e `PowerShell` su Windows
- Catalogo di Librerie Python
- Elenco di librerie per categorie comuni (Audio, Video, Grafica, Data Science, Web, ecc.)
- Dettagli e comandi di installazione per ogni strumento
- Strumenti GUI
- Formattatore `Black` reale
- **Correttore Automatico `autopep8` reale** per errori di stile e indentazione
- Analizzatore `flake8` reale per errori di sintassi e stile
- Accesso alla documentazione online di PyQt6.
- Avvio di Qt Designer (se installato).
- GUI Builder Avanzato con:
    - Trascinamento (Drag & Drop) di widget dalla palette
    - Albero dei widget
    - Editor visivo delle proprietà
    - Anteprima in tempo reale
    - Generazione di codice Tkinter e PyQt6
- Aggiornamento Automatico (Simulato)
- Controllo periodico per nuove versioni dell'IDE
- Installazione automatica degli aggiornamenti
- Verifica e installazione guidata di strumenti critici mancanti
- Gestore file integrato con albero dei file
- Autocompletamento del codice (se `jedi` è installato)
 Prossimi Passi
1. **Integrazione Terminale Reale:** Collegare il terminale simulato a un vero processo shell (`subprocess`) con input/output bidirezionale. *(COMPLETATO)*
2. **Moduli Plugin:** Iniziare a creare la struttura per caricare moduli esterni (es. Formattatore `Black` reale, AI). *(COMPLETATO)*
3. **Analizzatore Codice:** Implementare l'analisi statica del codice con `pylint`/`flake8` e correzione live. *(PARZIALMENTE COMPLETATO - Pylint reale)*
4. **Miglioramenti UI:** Aggiungere icone vere e propri, migliorare l'estetica generale, aggiungere animazioni semplici se necessario.
5. **GUI Builder Avanzato:** Migliorare il GUI Builder con funzionalita' di trascinamento, gestione layout avanzata, supporto a PyQt6.
-Creato da {AUTHOR}
\"\"\"
def main():
    print("Ciao da {APP_NAME}!")
if __name__ == "__main__":
    main()
"""
    app.editor_text_with_lines.insert("1.0", welcome_message)
    app.on_text_change()
    root.mainloop()
    print("👋 PyStudio C.R.Software chiuso.")