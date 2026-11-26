"""Pipeline completa con modelli simulati (nessun download, nessuna chiamata API)."""
import json
import wave

import numpy as np

from verbalizzatore import analisi, diarizzazione, trascrizione
from verbalizzatore.modelli import Parola, Segmento, Turno
from verbalizzatore.pipeline import Opzioni, elabora


def _wav(p, secondi=3):
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(44100)
        w.writeframes((np.sin(np.arange(44100 * secondi * 2) / 20) * 3000).astype("<i2").tobytes())


def test_carica_audio_ricampiona_a_16k_mono(tmp_path):
    _wav(tmp_path / "a.wav", 3)
    audio = trascrizione.carica_audio(tmp_path / "a.wav")
    assert audio.dtype == np.float32 and abs(len(audio) - 48000) < 400


def test_elabora_end_to_end(tmp_path, monkeypatch):
    _wav(tmp_path / "riunione.wav")
    parole = [Parola(0, .5, " Buongiorno,"), Parola(.5, 1, " sono"), Parola(1, 1.4, " Rossi."),
              Parola(1.6, 2, " Approviamo."), Parola(2, 2.5, " Bene.")]
    monkeypatch.setattr(trascrizione, "trascrivi",
                        lambda *a, **k: [Segmento(0, 2.5, "…", parole)])
    monkeypatch.setattr(diarizzazione, "diarizza",
                        lambda *a, **k: [Turno(0, 1.5, "SPEAKER_00"), Turno(1.5, 3, "SPEAKER_01")])
    finta = {"titolo": "Prova", "sintesi_generale": "S", "argomenti": [], "decisioni": [],
             "azioni": [], "punti_aperti": [], "interlocutori": [
                 {"etichetta": "Interlocutore 1", "nome": "Rossi", "ruolo": "",
                  "certezza": "alta", "motivazione": "si presenta"}]}
    monkeypatch.setattr(analisi, "analizza", lambda *a, **k: finta)

    prodotti = elabora(tmp_path / "riunione.wav", Opzioni(), log=lambda m: None)
    md = (tmp_path / "riunione_verbale.md").read_text(encoding="utf-8")
    assert len(prodotti) == 2
    assert "Rossi [Interlocutore 1]:** Buongiorno, sono Rossi." in md
    assert "Interlocutore 2:** Approviamo. Bene." in md
    cache = json.loads((tmp_path / "riunione.trascrizione.json").read_text(encoding="utf-8"))
    assert cache["diarizzazione"] is True

    # seconda esecuzione: riusa la trascrizione salvata senza ritrascrivere
    monkeypatch.setattr(trascrizione, "trascrivi", lambda *a, **k: 1 / 0)
    elabora(tmp_path / "riunione.wav", Opzioni(conclusioni=False), log=lambda m: None)
