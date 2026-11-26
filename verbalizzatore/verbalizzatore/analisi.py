"""Identificazione interlocutori e capitolo "Conclusioni" tramite Claude (API Anthropic).

Viene inviato SOLO il testo della trascrizione, mai l'audio.
"""
from __future__ import annotations

import json

from .modelli import Trascrizione, hms

MODELLO_CLAUDE = "claude-opus-5-5"

ISTRUZIONI = """Sei il segretario verbalizzante di una riunione aziendale (trasporto pubblico, \
sicurezza ferroviaria). Ricevi la trascrizione automatica, con interlocutori etichettati \
automaticamente ("Interlocutore 1", "Interlocutore 2", ...). La trascrizione può contenere \
errori di riconoscimento vocale e di attribuzione degli interlocutori.

Compiti:
1. Per ogni etichetta, deduci nome e ruolo SOLO da indizi presenti nel testo (es. qualcuno \
viene chiamato per nome, si presenta, viene salutato). Se non ci sono indizi, lascia nome e \
ruolo vuoti e certezza "bassa". Riporta l'indizio usato in "motivazione". Non inventare.
2. Elenca gli argomenti trattati, in ordine di discussione, con una sintesi fedele.
3. Elenca le decisioni effettivamente prese (non le semplici proposte o opinioni).
4. Elenca le azioni assegnate con responsabile e scadenza se dichiarati, altrimenti "n.d.".
5. Elenca i punti rimasti aperti o rinviati.

Scrivi in italiano, registro formale da verbale, senza aggiungere informazioni non presenti \
nella trascrizione. Per riferirti alle persone usa il nome dedotto se la certezza è alta o \
media, altrimenti l'etichetta."""

_STR = {"type": "string"}
SCHEMA = {
    "type": "object",
    "properties": {
        "titolo": _STR,
        "sintesi_generale": _STR,
        "interlocutori": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "etichetta": _STR,
                    "nome": _STR,
                    "ruolo": _STR,
                    "certezza": {"type": "string", "enum": ["alta", "media", "bassa"]},
                    "motivazione": _STR,
                },
                "required": ["etichetta", "nome", "ruolo", "certezza", "motivazione"],
                "additionalProperties": False,
            },
        },
        "argomenti": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"titolo": _STR, "sintesi": _STR},
                "required": ["titolo", "sintesi"],
                "additionalProperties": False,
            },
        },
        "decisioni": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"descrizione": _STR, "riferimento_temporale": _STR},
                "required": ["descrizione", "riferimento_temporale"],
                "additionalProperties": False,
            },
        },
        "azioni": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"descrizione": _STR, "responsabile": _STR, "scadenza": _STR},
                "required": ["descrizione", "responsabile", "scadenza"],
                "additionalProperties": False,
            },
        },
        "punti_aperti": {"type": "array", "items": _STR},
    },
    "required": [
        "titolo", "sintesi_generale", "interlocutori",
        "argomenti", "decisioni", "azioni", "punti_aperti",
    ],
    "additionalProperties": False,
}


def testo_per_analisi(t: Trascrizione) -> str:
    return "\n".join(f"[{hms(i.inizio)}] {i.interlocutore}: {i.testo}" for i in t.interventi)


def analizza(t: Trascrizione, partecipanti: str = "", contesto: str = "") -> dict:
    import anthropic

    richiesta = []
    if contesto:
        richiesta.append(f"Contesto della riunione: {contesto}")
    if partecipanti:
        richiesta.append(f"Partecipanti attesi (da usare per l'identificazione): {partecipanti}")
    richiesta.append(f"<trascrizione>\n{testo_per_analisi(t)}\n</trascrizione>")

    client = anthropic.Anthropic()  # legge ANTHROPIC_API_KEY dall'ambiente
    with client.beta.messages.stream(
        model=MODELLO_CLAUDE,
        max_tokens=32000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        thinking={"type": "adaptive"},
        output_config={
            "effort": "high",
            "format": {"type": "json_schema", "schema": SCHEMA},
        },
        system=ISTRUZIONI,
        messages=[{"role": "user", "content": "\n\n".join(richiesta)}],
    ) as stream:
        risposta = stream.get_final_message()

    if risposta.stop_reason == "refusal":
        raise RuntimeError("Claude ha rifiutato la richiesta di analisi.")
    if risposta.stop_reason == "max_tokens":
        raise RuntimeError("Risposta di Claude troncata (max_tokens).")
    testo = next(b.text for b in risposta.content if b.type == "text")
    return json.loads(testo)


def mappa_nomi(analisi: dict) -> dict[str, str]:
    """Etichetta -> nome visualizzato, solo per identificazioni con certezza alta/media."""
    mappa = {}
    for i in analisi.get("interlocutori", []):
        if i["nome"].strip() and i["certezza"] in ("alta", "media"):
            nome = i["nome"].strip()
            mappa[i["etichetta"]] = nome + (" (?)" if i["certezza"] == "media" else "")
    return mappa
