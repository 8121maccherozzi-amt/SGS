from verbalizzatore.allineamento import costruisci_interventi
from verbalizzatore.modelli import Parola, Segmento, Turno


def seg(parole):
    ps = [Parola(a, b, " " + w) for a, b, w in parole]
    return Segmento(ps[0].inizio, ps[-1].fine, " ".join(w for *_, w in parole), ps)


def test_due_interlocutori_nello_stesso_segmento():
    s = [seg([(0, .5, "Buongiorno"), (.5, 1, "a tutti."), (1.2, 1.6, "Grazie,"), (1.6, 2, "ingegnere.")])]
    turni = [Turno(0, 1.1, "SPEAKER_01"), Turno(1.1, 2.1, "SPEAKER_00")]
    out = costruisci_interventi(s, turni)
    assert [(i.interlocutore, i.testo) for i in out] == [
        ("Interlocutore 1", "Buongiorno a tutti."),
        ("Interlocutore 2", "Grazie, ingegnere."),
    ]


def test_frammento_spurio_riassorbito():
    s = [seg([(0, 1, "Allora"), (1, 1.3, "come"), (1.3, 2, "dicevo")])]
    turni = [Turno(0, 1, "A"), Turno(1, 1.3, "B"), Turno(1.3, 2, "A")]
    out = costruisci_interventi(s, turni)
    assert len(out) == 1 and out[0].testo == "Allora come dicevo"


def test_parola_fuori_dai_turni_assegnata_al_piu_vicino():
    s = [seg([(0, .5, "Sì."), (5.0, 5.4, "Bene.")])]
    turni = [Turno(0, .6, "A"), Turno(5.6, 7, "B")]
    out = costruisci_interventi(s, turni)
    assert [i.interlocutore for i in out] == ["Interlocutore 1", "Interlocutore 2"]


def test_senza_diarizzazione():
    s = [seg([(0, 1, "Uno")]), seg([(1.5, 2, "due")]), seg([(10, 11, "tre")])]
    out = costruisci_interventi(s, None)
    assert [i.testo for i in out] == ["Uno due", "tre"]
