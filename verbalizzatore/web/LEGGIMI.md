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

## Durata e dimensione

- **MP3 e WAV: nessun limite.** Il file viene letto 5 minuti alla volta e la memoria usata non cresce con la durata (provato con un MP3 di 4 ore, 227 MB: ≈165 MB di memoria).
- **Altri formati (M4A, OGG, FLAC):** il file viene decodificato tutto in una volta, quindi registrazioni di molte ore possono esaurire la memoria del browser. Per riunioni lunghe usa MP3 o WAV.
- **Ripresa:** il lavoro viene salvato nel browser ogni 20 secondi circa. Se la pagina si chiude, il PC si spegne o premi «Interrompi», riapri la pagina, premi «Ripristina», riseleziona **lo stesso file** e premi «Riprendi trascrizione».
- **Riunioni lunghe:** durante l'elaborazione tieni la scheda in primo piano (la pagina impedisce lo spegnimento dello schermo). Le schede in secondo piano possono essere sospese dal browser.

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
4. **Conclusioni:** premi «Copia richiesta per Claude», incolla su claude.ai, poi incolla la risposta nel riquadro. Per riunioni molto lunghe usa «Scarica richiesta» e allega il file su claude.ai.
5. **Esporta:** scarica Word, stampa in PDF o salva il progetto per riprenderlo in seguito.

Il lavoro viene salvato automaticamente nel browser: se chiudi la pagina, alla riapertura compare «Ripristina».

## Tempi indicativi

| Qualità | PC senza scheda grafica adatta | Con WebGPU (la pagina lo indica) |
|---|---|---|
| Veloce | ≈ 2–4× più veloce del tempo reale | molto rapida |
| Bilanciata (consigliata) | ≈ 1–2× più veloce del tempo reale | rapida |
| Precisa | più lenta del tempo reale | consigliata solo con WebGPU |

Esempio: 3 ore di riunione con qualità «Bilanciata» su un PC senza WebGPU richiedono indicativamente 1,5–3 ore; si possono fare in più sessioni grazie alla ripresa.

## Limiti

- Il salvataggio automatico vale solo per quel browser su quel PC. Per continuare altrove usa «Salva progetto» e poi «Apri progetto salvato…».
- Il riconoscimento degli interlocutori lavora per frase: se due persone parlano nella stessa frase, la riga va corretta a mano.
- Voci sovrapposte, microfono lontano o rumore peggiorano trascrizione e attribuzione.
- Il verbale è una **bozza** da rileggere e far approvare.
