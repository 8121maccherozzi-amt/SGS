"""Interfaccia a riga di comando."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .pipeline import Opzioni, elabora


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="verbalizzatore",
        description="Trascrive una registrazione di riunione e produce il verbale (DOCX/MD).",
    )
    ap.add_argument("audio", nargs="*", help="file audio (mp3, wav, m4a, ...); senza argomenti apre la finestra")
    ap.add_argument("-o", "--output", type=Path, help="cartella di destinazione (default: quella dell'audio)")
    ap.add_argument("-m", "--modello", default="large-v3-turbo",
                    help="modello Whisper: tiny, base, small, medium, large-v3, large-v3-turbo (default)")
    ap.add_argument("--lingua", default="it")
    ap.add_argument("--dispositivo", default="auto", choices=["auto", "cpu", "cuda"])
    ap.add_argument("-n", "--interlocutori", type=int, help="numero esatto di interlocutori, se noto")
    ap.add_argument("--min-interlocutori", type=int)
    ap.add_argument("--max-interlocutori", type=int)
    ap.add_argument("--senza-interlocutori", action="store_true", help="salta il riconoscimento interlocutori")
    ap.add_argument("--senza-conclusioni", action="store_true",
                    help="non invia il testo a Claude: niente nomi né capitolo Conclusioni")
    ap.add_argument("-p", "--partecipanti", default="", help='es. "Ing. Rossi (RSGS), Dott.ssa Bianchi"')
    ap.add_argument("-c", "--contesto", default="", help='es. "Riesame SGS Metropolitana"')
    ap.add_argument("--ritrascrivi", action="store_true", help="ignora la trascrizione già salvata")
    ap.add_argument("--formati", default="docx,md", help="docx,md")
    a = ap.parse_args(argv)

    if not a.audio:
        from .gui import avvia

        avvia()
        return 0

    opz = Opzioni(
        modello_whisper=a.modello, lingua=a.lingua, dispositivo=a.dispositivo,
        diarizzazione=not a.senza_interlocutori, num_interlocutori=a.interlocutori,
        min_interlocutori=a.min_interlocutori, max_interlocutori=a.max_interlocutori,
        conclusioni=not a.senza_conclusioni, partecipanti=a.partecipanti, contesto=a.contesto,
        cartella_output=a.output, riusa_trascrizione=not a.ritrascrivi,
        formati=tuple(f.strip() for f in a.formati.split(",")),
    )
    esito = 0
    for f in a.audio:
        try:
            elabora(f, opz)
        except Exception as e:  # noqa: BLE001 - errore leggibile per l'utente
            print(f"ERRORE su {f}: {e}", file=sys.stderr)
            esito = 1
    return esito
