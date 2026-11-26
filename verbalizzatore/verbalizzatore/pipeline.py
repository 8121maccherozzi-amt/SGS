"""Orchestrazione: audio -> trascrizione -> interlocutori -> conclusioni -> verbale."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from .allineamento import costruisci_interventi
from .modelli import Trascrizione

GLOSSARIO = Path(__file__).resolve().parent.parent / "glossario.txt"


@dataclass
class Opzioni:
    modello_whisper: str = "large-v3-turbo"
    lingua: str = "it"
    dispositivo: str = "auto"
    diarizzazione: bool = True
    num_interlocutori: int | None = None
    min_interlocutori: int | None = None
    max_interlocutori: int | None = None
    conclusioni: bool = True
    partecipanti: str = ""
    contesto: str = ""
    cartella_output: Path | None = None
    riusa_trascrizione: bool = True
    formati: tuple[str, ...] = field(default=("docx", "md"))


def _glossario() -> str | None:
    if GLOSSARIO.exists():
        termini = [r.strip() for r in GLOSSARIO.read_text(encoding="utf-8").splitlines()
                   if r.strip() and not r.startswith("#")]
        return ", ".join(termini) + "." if termini else None
    return None


def elabora(file_audio: str | Path, opz: Opzioni, log: Callable[[str], None] = print) -> list[Path]:
    file_audio = Path(file_audio)
    cartella = Path(opz.cartella_output or file_audio.parent)
    cartella.mkdir(parents=True, exist_ok=True)
    cache = cartella / f"{file_audio.stem}.trascrizione.json"

    if opz.riusa_trascrizione and cache.exists():
        log(f"Riuso trascrizione esistente: {cache.name}")
        t = Trascrizione.from_dict(json.loads(cache.read_text(encoding="utf-8")))
    else:
        from .trascrizione import carica_audio, trascrivi

        log(f"Caricamento audio: {file_audio.name}")
        audio = carica_audio(file_audio)
        durata = len(audio) / 16000
        log(f"Durata: {durata / 60:.1f} min. Trascrizione con '{opz.modello_whisper}'...")
        ultimo = [-1]

        def avanzamento(f: float) -> None:
            if int(f * 10) > ultimo[0]:
                ultimo[0] = int(f * 10)
                log(f"  trascrizione {int(f * 100)}%")

        segmenti = trascrivi(audio, opz.modello_whisper, opz.lingua, opz.dispositivo,
                             _glossario(), avanzamento)
        turni = None
        if opz.diarizzazione:
            log("Riconoscimento interlocutori (pyannote)...")
            from .diarizzazione import diarizza

            turni = diarizza(audio, os.environ.get("HF_TOKEN"), opz.num_interlocutori,
                             opz.min_interlocutori, opz.max_interlocutori)
            log(f"  interlocutori rilevati: {len({x.interlocutore for x in turni})}")
        t = Trascrizione(str(file_audio), durata, opz.lingua, opz.modello_whisper,
                         bool(turni), costruisci_interventi(segmenti, turni))
        cache.write_text(json.dumps(t.to_dict(), ensure_ascii=False, indent=1), encoding="utf-8")
        log(f"Trascrizione salvata: {cache.name}")

    analisi = None
    if opz.conclusioni:
        log("Identificazione nomi e redazione conclusioni (Claude)...")
        from .analisi import analizza

        analisi = analizza(t, opz.partecipanti, opz.contesto)
        (cartella / f"{file_audio.stem}.analisi.json").write_text(
            json.dumps(analisi, ensure_ascii=False, indent=1), encoding="utf-8")

    from .esportazione import esporta_docx, esporta_markdown

    prodotti = []
    if "docx" in opz.formati:
        prodotti.append(esporta_docx(t, analisi, cartella / f"{file_audio.stem}_verbale.docx"))
    if "md" in opz.formati:
        prodotti.append(esporta_markdown(t, analisi, cartella / f"{file_audio.stem}_verbale.md"))
    for p in prodotti:
        log(f"Creato: {p}")
    return prodotti
