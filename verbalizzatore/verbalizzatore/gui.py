"""Finestra minima (Tkinter, incluso in Python) per chi non usa la riga di comando."""
from __future__ import annotations

import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .pipeline import Opzioni, elabora

MODELLI = ["large-v3-turbo", "large-v3", "medium", "small", "base"]


class Finestra(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Verbalizzatore riunioni")
        self.geometry("760x560")
        self.code: queue.Queue[str] = queue.Queue()
        self.ultimo_output: Path | None = None

        f = ttk.Frame(self, padding=10)
        f.pack(fill="both", expand=True)
        f.columnconfigure(1, weight=1)

        self.file = tk.StringVar()
        self.modello = tk.StringVar(value=MODELLI[0])
        self.num = tk.StringVar(value="")
        self.partecipanti = tk.StringVar()
        self.contesto = tk.StringVar()
        self.diar = tk.BooleanVar(value=True)
        self.concl = tk.BooleanVar(value=True)

        r = 0
        ttk.Label(f, text="File audio").grid(row=r, column=0, sticky="w")
        ttk.Entry(f, textvariable=self.file).grid(row=r, column=1, sticky="ew", padx=5)
        ttk.Button(f, text="Sfoglia…", command=self.scegli).grid(row=r, column=2)
        r += 1
        ttk.Label(f, text="Modello").grid(row=r, column=0, sticky="w")
        ttk.Combobox(f, textvariable=self.modello, values=MODELLI, state="readonly").grid(
            row=r, column=1, sticky="w", padx=5)
        r += 1
        ttk.Label(f, text="N. interlocutori (vuoto = auto)").grid(row=r, column=0, sticky="w")
        ttk.Entry(f, textvariable=self.num, width=6).grid(row=r, column=1, sticky="w", padx=5)
        r += 1
        ttk.Label(f, text="Partecipanti attesi").grid(row=r, column=0, sticky="w")
        ttk.Entry(f, textvariable=self.partecipanti).grid(row=r, column=1, columnspan=2, sticky="ew", padx=5)
        r += 1
        ttk.Label(f, text="Contesto riunione").grid(row=r, column=0, sticky="w")
        ttk.Entry(f, textvariable=self.contesto).grid(row=r, column=1, columnspan=2, sticky="ew", padx=5)
        r += 1
        ttk.Checkbutton(f, text="Riconosci interlocutori (richiede HF_TOKEN)", variable=self.diar).grid(
            row=r, column=0, columnspan=3, sticky="w")
        r += 1
        ttk.Checkbutton(f, text="Genera nomi e Conclusioni con Claude (invia solo il testo)",
                        variable=self.concl).grid(row=r, column=0, columnspan=3, sticky="w")
        r += 1
        bar = ttk.Frame(f)
        bar.grid(row=r, column=0, columnspan=3, sticky="w", pady=8)
        self.btn = ttk.Button(bar, text="Avvia", command=self.avvia)
        self.btn.pack(side="left")
        ttk.Button(bar, text="Apri cartella", command=self.apri).pack(side="left", padx=5)
        r += 1
        self.log = tk.Text(f, height=18, state="disabled")
        self.log.grid(row=r, column=0, columnspan=3, sticky="nsew")
        f.rowconfigure(r, weight=1)
        self.after(200, self.svuota_coda)

    def scegli(self) -> None:
        p = filedialog.askopenfilename(filetypes=[("Audio", "*.mp3 *.wav *.m4a *.ogg *.flac"), ("Tutti", "*.*")])
        if p:
            self.file.set(p)

    def scrivi(self, msg: str) -> None:
        self.code.put(msg)

    def svuota_coda(self) -> None:
        while not self.code.empty():
            self.log.configure(state="normal")
            self.log.insert("end", self.code.get() + "\n")
            self.log.see("end")
            self.log.configure(state="disabled")
        self.after(200, self.svuota_coda)

    def avvia(self) -> None:
        audio = self.file.get().strip()
        if not Path(audio).is_file():
            messagebox.showerror("Errore", "Selezionare un file audio valido.")
            return
        if self.diar.get() and not os.environ.get("HF_TOKEN"):
            messagebox.showwarning("HF_TOKEN mancante", "Variabile HF_TOKEN non impostata: "
                                   "il riconoscimento interlocutori fallirà. Vedi README.")
        if self.concl.get() and not os.environ.get("ANTHROPIC_API_KEY"):
            messagebox.showwarning("ANTHROPIC_API_KEY mancante", "Variabile ANTHROPIC_API_KEY non "
                                   "impostata: le conclusioni non potranno essere generate.")
        opz = Opzioni(
            modello_whisper=self.modello.get(),
            diarizzazione=self.diar.get(),
            num_interlocutori=int(self.num.get()) if self.num.get().strip().isdigit() else None,
            conclusioni=self.concl.get(),
            partecipanti=self.partecipanti.get(),
            contesto=self.contesto.get(),
        )
        self.ultimo_output = Path(audio).parent
        self.btn.configure(state="disabled")
        threading.Thread(target=self._lavora, args=(audio, opz), daemon=True).start()

    def _lavora(self, audio: str, opz: Opzioni) -> None:
        try:
            elabora(audio, opz, log=self.scrivi)
            self.scrivi("Completato.")
        except Exception as e:  # noqa: BLE001
            self.scrivi(f"ERRORE: {e}")
        finally:
            self.btn.after(0, lambda: self.btn.configure(state="normal"))

    def apri(self) -> None:
        if not self.ultimo_output:
            return
        if sys.platform.startswith("win"):
            os.startfile(self.ultimo_output)  # type: ignore[attr-defined]
        else:
            subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(self.ultimo_output)])


def avvia() -> None:
    Finestra().mainloop()
