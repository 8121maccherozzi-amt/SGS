"""Assegna le parole trascritte agli interlocutori e costruisce gli interventi."""
from __future__ import annotations

from bisect import bisect_right

from .modelli import Intervento, Parola, Segmento, Turno

NON_IDENTIFICATO = "Interlocutore"


def _interlocutore_parola(p: Parola, turni: list[Turno], inizi: list[float]) -> str | None:
    """Turno con la massima sovrapposizione; altrimenti il più vicino entro 1 s."""
    i = bisect_right(inizi, p.fine)
    migliore, sovrapp_max = None, 0.0
    for t in turni[max(0, i - 8):i]:
        sovrapp = min(p.fine, t.fine) - max(p.inizio, t.inizio)
        if sovrapp > sovrapp_max:
            migliore, sovrapp_max = t.interlocutore, sovrapp
    if migliore:
        return migliore
    centro = (p.inizio + p.fine) / 2
    vicini = turni[max(0, i - 2):i + 1]
    if not vicini:
        return None
    t = min(vicini, key=lambda t: min(abs(centro - t.inizio), abs(centro - t.fine)))
    return t.interlocutore if min(abs(centro - t.inizio), abs(centro - t.fine)) <= 1.0 else None


def _rinomina(interventi: list[Intervento]) -> None:
    """SPEAKER_00 -> 'Interlocutore 1', in ordine di prima apparizione."""
    mappa: dict[str, str] = {}
    for it in interventi:
        if it.interlocutore not in mappa:
            mappa[it.interlocutore] = f"Interlocutore {len(mappa) + 1}"
        it.interlocutore = mappa[it.interlocutore]


def _unisci_consecutivi(interventi: list[Intervento], pausa_max: float) -> list[Intervento]:
    out: list[Intervento] = []
    for it in interventi:
        if out and out[-1].interlocutore == it.interlocutore and it.inizio - out[-1].fine <= pausa_max:
            out[-1].testo = f"{out[-1].testo} {it.testo}".strip()
            out[-1].fine = it.fine
        else:
            out.append(it)
    return out


def _assorbi_frammenti(interventi: list[Intervento], max_parole: int = 2) -> list[Intervento]:
    """Un frammento brevissimo tra due interventi dello stesso interlocutore è quasi sempre
    un errore di diarizzazione: viene riassegnato a quell'interlocutore."""
    for i in range(1, len(interventi) - 1):
        prec, cur, succ = interventi[i - 1], interventi[i], interventi[i + 1]
        if (
            prec.interlocutore == succ.interlocutore != cur.interlocutore
            and len(cur.testo.split()) <= max_parole
            and cur.fine - cur.inizio < 1.0
        ):
            cur.interlocutore = prec.interlocutore
    return interventi


def costruisci_interventi(
    segmenti: list[Segmento], turni: list[Turno] | None, pausa_max: float = 2.0
) -> list[Intervento]:
    if not turni:
        grezzi = [Intervento(NON_IDENTIFICATO, s.inizio, s.fine, s.testo) for s in segmenti]
        return _unisci_consecutivi(grezzi, pausa_max)

    turni = sorted(turni, key=lambda t: t.inizio)
    inizi = [t.inizio for t in turni]
    grezzi: list[Intervento] = []
    ultimo: str | None = None
    for s in segmenti:
        parole = s.parole or [Parola(s.inizio, s.fine, " " + s.testo)]
        for p in parole:
            spk = _interlocutore_parola(p, turni, inizi) or ultimo or turni[0].interlocutore
            ultimo = spk
            grezzi.append(Intervento(spk, p.inizio, p.fine, p.testo.strip()))

    interventi = _unisci_consecutivi(grezzi, pausa_max=float("inf"))
    interventi = _unisci_consecutivi(_assorbi_frammenti(interventi), pausa_max=float("inf"))
    _rinomina(interventi)
    return interventi
