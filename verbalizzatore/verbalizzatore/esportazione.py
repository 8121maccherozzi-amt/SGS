"""Esportazione del verbale in Word (.docx) e Markdown (.md)."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from .analisi import mappa_nomi
from .modelli import Trascrizione, hms

AVVERTENZA = (
    "Documento generato automaticamente da registrazione audio. Trascrizione, attribuzione "
    "degli interventi e conclusioni possono contenere errori: il verbale va verificato e "
    "approvato dai partecipanti prima dell'uso."
)


def _nome(etichetta: str, nomi: dict[str, str]) -> str:
    return f"{nomi[etichetta]} [{etichetta}]" if etichetta in nomi else etichetta


def _intestazione(t: Trascrizione) -> list[tuple[str, str]]:
    return [
        ("File audio", Path(t.file_audio).name),
        ("Durata", hms(t.durata)),
        ("Data elaborazione", datetime.now().strftime("%d/%m/%Y %H:%M")),
        ("Modello di trascrizione", t.modello),
        ("Riconoscimento interlocutori", "sì" if t.diarizzazione else "no"),
    ]


def esporta_markdown(t: Trascrizione, analisi: dict | None, percorso: Path) -> Path:
    nomi = mappa_nomi(analisi) if analisi else {}
    titolo = (analisi or {}).get("titolo") or "Verbale di riunione"
    r = [f"# {titolo}", "", f"> {AVVERTENZA}", ""]
    r += [f"- **{k}:** {v}" for k, v in _intestazione(t)] + [""]

    if analisi and analisi.get("interlocutori"):
        r += ["## Interlocutori", "", "| Etichetta | Nome | Ruolo | Certezza | Indizio |",
              "|---|---|---|---|---|"]
        r += [f"| {i['etichetta']} | {i['nome'] or '—'} | {i['ruolo'] or '—'} | "
              f"{i['certezza']} | {i['motivazione']} |" for i in analisi["interlocutori"]]
        r.append("")

    r += ["## Trascrizione", ""]
    for i in t.interventi:
        r += [f"**[{hms(i.inizio)}] {_nome(i.interlocutore, nomi)}:** {i.testo}", ""]

    if analisi:
        r += ["## Conclusioni", "", "### Sintesi", "", analisi["sintesi_generale"], "",
              "### Argomenti trattati", ""]
        r += [f"{n}. **{a['titolo']}** — {a['sintesi']}" for n, a in enumerate(analisi["argomenti"], 1)]
        r += ["", "### Decisioni prese", ""]
        r += [f"{n}. {d['descrizione']}" + (f" _({d['riferimento_temporale']})_" if d["riferimento_temporale"] else "")
              for n, d in enumerate(analisi["decisioni"], 1)] or ["Nessuna decisione formalizzata."]
        r += ["", "### Azioni", ""]
        if analisi["azioni"]:
            r += ["| # | Azione | Responsabile | Scadenza |", "|---|---|---|---|"]
            r += [f"| {n} | {a['descrizione']} | {a['responsabile']} | {a['scadenza']} |"
                  for n, a in enumerate(analisi["azioni"], 1)]
        else:
            r.append("Nessuna azione assegnata.")
        r += ["", "### Punti aperti", ""]
        r += [f"- {p}" for p in analisi["punti_aperti"]] or ["Nessuno."]
        r.append("")

    percorso.write_text("\n".join(r), encoding="utf-8")
    return percorso


def esporta_docx(t: Trascrizione, analisi: dict | None, percorso: Path) -> Path:
    from docx import Document
    from docx.shared import Pt, RGBColor

    nomi = mappa_nomi(analisi) if analisi else {}
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    doc.add_heading((analisi or {}).get("titolo") or "Verbale di riunione", 0)
    avv = doc.add_paragraph().add_run(AVVERTENZA)
    avv.italic, avv.font.size, avv.font.color.rgb = True, Pt(9), RGBColor(0x80, 0x80, 0x80)

    tab = doc.add_table(rows=0, cols=2, style="Light Grid Accent 1")
    for k, v in _intestazione(t):
        c = tab.add_row().cells
        c[0].text, c[1].text = k, v

    if analisi and analisi.get("interlocutori"):
        doc.add_heading("Interlocutori", 1)
        tab = doc.add_table(rows=1, cols=5, style="Light Grid Accent 1")
        for c, h in zip(tab.rows[0].cells, ["Etichetta", "Nome", "Ruolo", "Certezza", "Indizio"]):
            c.text = h
        for i in analisi["interlocutori"]:
            c = tab.add_row().cells
            for cella, v in zip(c, [i["etichetta"], i["nome"] or "—", i["ruolo"] or "—",
                                    i["certezza"], i["motivazione"]]):
                cella.text = v

    doc.add_heading("Trascrizione", 1)
    for i in t.interventi:
        p = doc.add_paragraph()
        ts = p.add_run(f"[{hms(i.inizio)}] ")
        ts.font.size, ts.font.color.rgb = Pt(9), RGBColor(0x80, 0x80, 0x80)
        p.add_run(f"{_nome(i.interlocutore, nomi)}: ").bold = True
        p.add_run(i.testo)

    if analisi:
        doc.add_heading("Conclusioni", 1)
        doc.add_heading("Sintesi", 2)
        doc.add_paragraph(analisi["sintesi_generale"])
        doc.add_heading("Argomenti trattati", 2)
        for a in analisi["argomenti"]:
            p = doc.add_paragraph(style="List Number")
            p.add_run(a["titolo"] + ": ").bold = True
            p.add_run(a["sintesi"])
        doc.add_heading("Decisioni prese", 2)
        for d in analisi["decisioni"]:
            testo = d["descrizione"] + (f" ({d['riferimento_temporale']})" if d["riferimento_temporale"] else "")
            doc.add_paragraph(testo, style="List Number")
        if not analisi["decisioni"]:
            doc.add_paragraph("Nessuna decisione formalizzata.")
        doc.add_heading("Azioni", 2)
        if analisi["azioni"]:
            tab = doc.add_table(rows=1, cols=4, style="Light Grid Accent 1")
            for c, h in zip(tab.rows[0].cells, ["#", "Azione", "Responsabile", "Scadenza"]):
                c.text = h
            for n, a in enumerate(analisi["azioni"], 1):
                c = tab.add_row().cells
                c[0].text, c[1].text, c[2].text, c[3].text = str(n), a["descrizione"], a["responsabile"], a["scadenza"]
        else:
            doc.add_paragraph("Nessuna azione assegnata.")
        doc.add_heading("Punti aperti", 2)
        for x in analisi["punti_aperti"]:
            doc.add_paragraph(x, style="List Bullet")
        if not analisi["punti_aperti"]:
            doc.add_paragraph("Nessuno.")

    doc.save(percorso)
    return percorso
