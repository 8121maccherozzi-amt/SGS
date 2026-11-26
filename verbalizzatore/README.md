# Verbalizzatore riunioni

Da un file audio (MP3, WAV, M4A, …) produce il **verbale** in Word e Markdown:
intestazione, tabella interlocutori, **trascrizione integrale** con orari e interlocutore,
capitolo **Conclusioni** (sintesi, argomenti trattati, decisioni, azioni, punti aperti).

> **PC aziendale senza permessi di installazione?** Usa la versione browser: `web/verbalizzatore.html` (istruzioni in `web/LEGGIMI.md`).

## Come funziona

| Fase | Strumento | Dove gira | Dati in uscita dal PC |
|---|---|---|---|
| Trascrizione | Whisper (`faster-whisper`, modello `large-v3-turbo`) | locale | nessuno |
| Chi parla quando | `pyannote.audio` (`speaker-diarization-community-1`) | locale | nessuno (solo download modello) |
| Nomi interlocutori + Conclusioni | Claude (API Anthropic) | cloud | **solo il testo** della trascrizione |

- La trascrizione **non viene riscritta** dall'IA: è l'uscita di Whisper. Claude produce solo nomi e Conclusioni.
- I nomi sono dedotti da indizi nel testo ("grazie ing. Rossi"); se incerti resta l'etichetta `Interlocutore N`.
- Con `--senza-conclusioni` nulla esce dal PC (niente nomi, niente Conclusioni).

## Installazione (Windows, una tantum)

1. Installare Python 3.11+ da python.org (spuntare "Add to PATH").
2. Nella cartella `verbalizzatore`:
   ```bat
   python -m venv .venv
   .venv\Scripts\pip install -r requirements.txt
   ```
3. Token Hugging Face (per il riconoscimento interlocutori):
   - creare un account su huggingface.co → Settings → Access Tokens → token "Read";
   - accettare le condizioni d'uso su `huggingface.co/pyannote/speaker-diarization-community-1`.
4. Chiave API Anthropic (per le Conclusioni): console.anthropic.com → API Keys.
5. Impostare le variabili (una volta, poi riaprire il terminale):
   ```bat
   setx HF_TOKEN "hf_..."
   setx ANTHROPIC_API_KEY "sk-ant-..."
   ```

GPU NVIDIA facoltativa: viene usata automaticamente se presente (CUDA).

## Uso

**Finestra:** doppio clic su `avvia.bat`.

**Riga di comando:**
```bat
.venv\Scripts\python -m verbalizzatore riunione.mp3 -n 4 -p "Ing. Rossi (RSGS), Dott. Bianchi" -c "Riesame SGS Metropolitana"
```

| Opzione | Effetto |
|---|---|
| `-n 4` | numero di interlocutori, se noto (migliora molto la separazione) |
| `-p "..."` | partecipanti attesi: aiuta ad attribuire i nomi |
| `-c "..."` | contesto della riunione |
| `-m medium` | modello più leggero (più veloce, meno preciso) |
| `--senza-interlocutori` | salta pyannote |
| `--senza-conclusioni` | non usa Claude: tutto resta in locale |
| `--ritrascrivi` | ignora la trascrizione già salvata |
| `-o cartella` | cartella di destinazione |

Prodotti, accanto al file audio:
- `<nome>_verbale.docx`, `<nome>_verbale.md`
- `<nome>.trascrizione.json` (riusata alle esecuzioni successive: si possono rigenerare le Conclusioni senza ritrascrivere)
- `<nome>.analisi.json`

`glossario.txt`: termini tecnici (sigle, nomi di impianti) suggeriti a Whisper; modificabile.

## Tempi indicativi (1 h di audio)

| Hardware | Trascrizione | Interlocutori |
|---|---|---|
| PC ufficio, solo CPU | 30–60 min | 20–60 min |
| GPU NVIDIA | 3–6 min | 1–3 min |

## Limiti noti

- Voci sovrapposte, microfono lontano, rumore: errori di trascrizione e di attribuzione.
- Interlocutori con voce simile possono essere fusi; specificare `-n` riduce il problema.
- Il verbale è una **bozza**: va riletto e approvato dai partecipanti.

## Test

```bat
.venv\Scripts\pip install pytest
.venv\Scripts\python -m pytest tests
```
