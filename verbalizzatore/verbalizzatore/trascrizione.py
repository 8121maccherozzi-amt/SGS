"""Trascrizione locale con faster-whisper (l'audio non lascia il PC)."""
from __future__ import annotations

from pathlib import Path
from typing import Callable

import numpy as np

from .modelli import Parola, Segmento

FREQ_CAMPIONAMENTO = 16000


def carica_audio(percorso: str | Path) -> np.ndarray:
    """Decodifica MP3/WAV/M4A/... in mono 16 kHz float32 (via PyAV, senza ffmpeg esterno).

    Implementazione propria: decode_audio di faster-whisper non è compatibile con PyAV >= 15.
    """
    import av

    blocchi = []
    ricampionatore = av.AudioResampler(format="s16", layout="mono", rate=FREQ_CAMPIONAMENTO)
    with av.open(str(percorso)) as contenitore:
        flusso = contenitore.streams.audio[0]
        for frame in contenitore.decode(flusso):
            for f in ricampionatore.resample(frame):
                blocchi.append(f.to_ndarray().reshape(-1))
        for f in ricampionatore.resample(None):  # svuota il buffer
            blocchi.append(f.to_ndarray().reshape(-1))
    if not blocchi:
        raise ValueError(f"Nessun audio decodificabile in {percorso}")
    return np.concatenate(blocchi).astype(np.float32) / 32768.0


def _scegli_dispositivo(dispositivo: str) -> tuple[str, str]:
    if dispositivo == "auto":
        try:
            import ctranslate2

            dispositivo = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
        except Exception:
            dispositivo = "cpu"
    return dispositivo, ("float16" if dispositivo == "cuda" else "int8")


def trascrivi(
    audio: np.ndarray,
    modello: str = "large-v3-turbo",
    lingua: str = "it",
    dispositivo: str = "auto",
    prompt_iniziale: str | None = None,
    progresso: Callable[[float], None] | None = None,
) -> list[Segmento]:
    from faster_whisper import WhisperModel

    device, compute_type = _scegli_dispositivo(dispositivo)
    whisper = WhisperModel(modello, device=device, compute_type=compute_type)
    segmenti, info = whisper.transcribe(
        audio,
        language=lingua,
        beam_size=5,
        word_timestamps=True,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 500},
        initial_prompt=prompt_iniziale or None,
    )
    durata = info.duration or 1.0
    risultato: list[Segmento] = []
    for s in segmenti:  # generatore: la trascrizione avviene qui
        parole = [Parola(w.start, w.end, w.word) for w in (s.words or [])]
        risultato.append(Segmento(s.start, s.end, s.text.strip(), parole))
        if progresso:
            progresso(min(s.end / durata, 1.0))
    return risultato
