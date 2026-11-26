from docx import Document

from verbalizzatore.esportazione import esporta_docx, esporta_markdown
from verbalizzatore.modelli import Intervento, Trascrizione

T = Trascrizione("riunione.mp3", 125, "it", "tiny", True, [
    Intervento("Interlocutore 1", 0, 5, "Buongiorno, sono Rossi."),
    Intervento("Interlocutore 2", 6, 9, "Approviamo la procedura."),
])
A = {
    "titolo": "Riunione di prova", "sintesi_generale": "Sintesi.",
    "interlocutori": [
        {"etichetta": "Interlocutore 1", "nome": "Rossi", "ruolo": "", "certezza": "alta", "motivazione": "si presenta"},
        {"etichetta": "Interlocutore 2", "nome": "", "ruolo": "", "certezza": "bassa", "motivazione": "nessun indizio"},
    ],
    "argomenti": [{"titolo": "Procedura", "sintesi": "Discussa."}],
    "decisioni": [{"descrizione": "Procedura approvata", "riferimento_temporale": "00:00:06"}],
    "azioni": [{"descrizione": "Diffondere", "responsabile": "Rossi", "scadenza": "n.d."}],
    "punti_aperti": [],
}


def test_markdown(tmp_path):
    md = esporta_markdown(T, A, tmp_path / "v.md").read_text(encoding="utf-8")
    assert "Rossi [Interlocutore 1]:" in md
    assert "**[00:00:06] Interlocutore 2:**" in md
    assert "## Conclusioni" in md and "Procedura approvata" in md


def test_docx(tmp_path):
    p = esporta_docx(T, A, tmp_path / "v.docx")
    testo = "\n".join(par.text for par in Document(p).paragraphs)
    assert "Conclusioni" in testo and "Rossi [Interlocutore 1]: Buongiorno" in testo


def test_docx_senza_analisi(tmp_path):
    p = esporta_docx(T, None, tmp_path / "v.docx")
    assert "Conclusioni" not in "\n".join(par.text for par in Document(p).paragraphs)
