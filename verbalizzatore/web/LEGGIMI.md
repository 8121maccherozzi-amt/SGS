# Verbalizzatore – versione browser

Un solo file, `verbalizzatore.html`: non si installa nulla e non serve nessun .exe.
Si apre con doppio clic in **Edge** o **Chrome**.

## Cosa fa

| Fase | Dove | Note |
|---|---|---|
| Trascrizione (Whisper) | nel browser | l'audio non lascia il PC |
| Riconoscimento interlocutori (impronta vocale + raggruppamento) | nel browser | correggibile a mano |
| Conclusioni | claude.ai, con copia e incolla | viene inviato solo il **testo** |
| Esportazione | nel browser | Word (.doc), PDF (stampa), .txt, progetto .json |

## Primo utilizzo

1. Apri `verbalizzatore.html`.
2. Seleziona il file audio e scegli la qualità «Veloce» per una prima prova breve (2–3 minuti di audio).
3. Al primo avvio la pagina scarica i modelli (≈130–250 MB); le volte successive li riusa.
4. Se compare «Failed to fetch», la rete aziendale blocca uno dei server da cui si scaricano i modelli. Gli indirizzi da far abilitare a IT sono:
   - `huggingface.co`
   - `cdn.jsdelivr.net`
   - `us.aws.cdn.hf.co`, `eu.aws.cdn.hf.co`, `cas-bridge.xethub.hf.co`

## Uso

1. **Registrazione:** scegli il file, la qualità e, se lo conosci, il **numero di interlocutori** (migliora molto il risultato). Premi «Avvia».
2. **Interlocutori:** clicca sull'orario di una riga per ascoltare, poi scrivi il nome nella tabella. Per spostare una riga a un'altra persona usa il menu a tendina. «Ricalcola interlocutori» rifà il raggruppamento in pochi secondi con un numero diverso.
3. **Trascrizione:** il testo si corregge direttamente cliccandoci sopra.
4. **Conclusioni:** premi «Copia richiesta per Claude», incolla su claude.ai, poi incolla la risposta nel riquadro.
5. **Esporta:** scarica Word, stampa in PDF o salva il progetto per riprenderlo in seguito.

Il lavoro viene salvato automaticamente nel browser: se chiudi la pagina, alla riapertura compare «Ripristina».

## Tempi indicativi

| Qualità | PC senza scheda grafica adatta | Con WebGPU (la pagina lo indica) |
|---|---|---|
| Veloce | ≈ 3–5× più veloce del tempo reale | molto rapida |
| Bilanciata (consigliata) | ≈ tempo reale – 2× | rapida |
| Precisa | più lenta del tempo reale | consigliata solo con WebGPU |

Su riunioni lunghe tieni la pagina aperta e il PC acceso. Con «Interrompi» si conserva la parte già trascritta.

## Limiti

- Il riconoscimento degli interlocutori lavora per frase: se due persone parlano nella stessa frase, la riga va corretta a mano.
- Voci sovrapposte, microfono lontano o rumore peggiorano trascrizione e attribuzione.
- Il verbale è una **bozza** da rileggere e far approvare.
