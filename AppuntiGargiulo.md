# Appunti Gargiulo

## Strumenti utilizzati: PedPy + pandas

### PedPy

Libreria Python open source progettata per l'analisi dei dati di traiettorie pedonali. Fornisce una serie di metodi per calcolare metriche chiave come velocità, flusso, densità e caratteristiche del percorso a partire da dataset di traiettorie.

### pandas

Libreria Python open source progettata per la manipolazione e l'analisi dei dati. Fornisce strutture dati flessibili ed efficienti, come `Series` e `DataFrame`, e un ampio insieme di metodi per leggere, pulire, trasformare, aggregare e visualizzare dataset tabulari e serie temporali.

### Flusso di lavoro

pandas aggrega i dati di PedPy, il quale, tramite un file (log dello scenario Unity), ricostruisce le traiettorie degli agenti.

In particolare, il file di PedPy presenta i propri dati in questo formato:

| id | frame | x (transform) | y (transform) |
|----|-------|---------------|---------------|
| ...| ...   | ...           | ...           |

---

## Criteri di valutazione degli esperimenti

Gli esperimenti vengono valutati in base a tre criteri:

- **Traiettorie**: analisi dei percorsi seguiti. Gli agenti NavMesh dovrebbero seguire percorsi ottimali e per lo più diretti, mentre gli ML-Agents dovrebbero mostrare traiettorie più realistiche ma meno ottimali.
- **Durata**: tempo dell'esperimento in secondi, che dovrebbe essere inferiore per gli agenti NavMesh.
- **Distanza**: distanza totale percorsa in metri, anch'essa attesa inferiore per gli agenti NavMesh.
