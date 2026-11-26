"""Strutture dati condivise."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class Parola:
    inizio: float
    fine: float
    testo: str  # include lo spazio iniziale prodotto da Whisper


@dataclass
class Segmento:
    inizio: float
    fine: float
    testo: str
    parole: list[Parola] = field(default_factory=list)


@dataclass
class Turno:
    """Intervallo in cui parla un interlocutore (output della diarizzazione)."""

    inizio: float
    fine: float
    interlocutore: str


@dataclass
class Intervento:
    interlocutore: str
    inizio: float
    fine: float
    testo: str


@dataclass
class Trascrizione:
    file_audio: str
    durata: float
    lingua: str
    modello: str
    diarizzazione: bool
    interventi: list[Intervento]

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Trascrizione":
        d = dict(d)
        d["interventi"] = [Intervento(**i) for i in d["interventi"]]
        return cls(**d)


def hms(secondi: float) -> str:
    s = int(round(secondi))
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"
