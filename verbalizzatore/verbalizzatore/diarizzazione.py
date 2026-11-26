"""Riconoscimento interlocutori ("chi parla quando") con pyannote.audio, in locale."""
from __future__ import annotations

import numpy as np

from .modelli import Turno
from .trascrizione import FREQ_CAMPIONAMENTO

MODELLO_PREDEFINITO = "pyannote/speaker-diarization-community-1"


def diarizza(
    audio: np.ndarray,
    token_hf: str | None,
    num_interlocutori: int | None = None,
    min_interlocutori: int | None = None,
    max_interlocutori: int | None = None,
    modello: str = MODELLO_PREDEFINITO,
) -> list[Turno]:
    import torch
    from pyannote.audio import Pipeline

    pipeline = Pipeline.from_pretrained(modello, token=token_hf)
    if pipeline is None:
        raise RuntimeError(
            f"Impossibile scaricare '{modello}'. Verificare il token Hugging Face (HF_TOKEN) "
            "e di aver accettato le condizioni d'uso del modello su huggingface.co."
        )
    if torch.cuda.is_available():
        pipeline.to(torch.device("cuda"))

    parametri = {
        "num_speakers": num_interlocutori,
        "min_speakers": min_interlocutori,
        "max_speakers": max_interlocutori,
    }
    parametri = {k: v for k, v in parametri.items() if v}
    forma_onda = torch.from_numpy(np.ascontiguousarray(audio)).unsqueeze(0)
    output = pipeline({"waveform": forma_onda, "sample_rate": FREQ_CAMPIONAMENTO}, **parametri)

    # pyannote >= 4: versione "esclusiva" (senza sovrapposizioni), adatta alla trascrizione
    annotazione = getattr(output, "exclusive_speaker_diarization", None)
    if annotazione is None:
        annotazione = getattr(output, "speaker_diarization", output)

    return [
        Turno(t.start, t.end, str(spk))
        for t, _, spk in annotazione.itertracks(yield_label=True)
    ]
