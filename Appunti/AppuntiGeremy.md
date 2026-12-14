# Appunti Tesi: Geremy

## 1. Contesto: Tipologie di Movimento
La tesi si basa sull'analisi e l'integrazione di due differenti approcci per il movimento degli NPC:

* **ML-Agents:** Permette agli NPC di apprendere comportamenti di navigazione tramite *Reinforcement Learning*. Il movimento risultante è relativamente naturale e variabile, ma presenta un costo computazionale elevato.
* **NavMesh:** Calcola percorsi efficienti e consente di raggiungere punti precisi nello spazio, producendo tuttavia movimenti più regolari, meccanici e meno realistici.

## 2. Finalità dell'Elaborato
Gli obiettivi principali del lavoro sono:
1. Progettare un meccanismo che renda più graduale e realistico l'avvicinamento degli NPC agli artefatti.
2. Individuare i parametri ottimali di questo nuovo meccanismo attraverso una valutazione sperimentale di tipo quantitativo.

---

## 3. Strategia di Raccolta Dati e Testing

### Design dei Test
* **Approccio:** *Fully Crossed Factorial Design* (ogni test corrisponde a una combinazione fattoriale di una serie di impostazioni).
* **Repliche:** Ogni configurazione viene ripetuta **3 volte** per ottenere una stima statisticamente più affidabile, compensando la componente stocastica (casualità) intrinseca negli ML-Agents.

## Metodologie di Valutazione: Approccio Quantitativo vs Qualitativo

Per validare l'efficacia del nuovo meccanismo di avvicinamento agli artefatti, la strategia di analisi si articola su due livelli complementari che separano i dati oggettivi dalla percezione umana:

* **Valutazione Quantitativa (Oggettiva):** Si basa sull'analisi numerica delle metriche estratte automaticamente durante le simulazioni. Tramite la libreria **PedPy** vengono analizzate le traiettorie degli NPC per misurare parametri fisici e spaziali (come velocità, densità, fluidità del percorso e assenza di collisioni o blocchi), mentre **pandas** viene impiegato per aggregare i log, filtrare le anomalie (come i timeout) e confrontare statisticamente le diverse configurazioni della griglia fattoriale.
* **Valutazione Qualitativa (Soggettiva):** Affianca i dati numerici attraverso sondaggi e questionari sottoposti a partecipanti umani. Questo passaggio è fondamentale per valutare aspetti non catturabili dalle sole metriche matematiche, come la naturalezza percepita del movimento, la credibilità del comportamento degli NPC e l'efficacia visiva della transizione verso gli artefatti.

### Dati Estratti e Analisi
* **Filtraggio:** Su un totale di **1296 simulazioni** eseguite, circa il **21%** è stato scartato a causa di problemi legati a *timeout* o per la presenza di dati fuorvianti derivanti da comportamenti inaspettati degli agenti.
* **Elaborazione:** I dati delle simulazioni valide sono stati analizzati ed elaborati tramite la libreria Python **Pandas**.
* **Utilizzo di PedPy:** La libreria *PedPy* è stata impiegata per verificare la qualità della navigazione. Il suo utilizzo è stato tuttavia limitato alla visualizzazione di eventuali problematicità. Le immagini generate sono state utilizzate in un sondaggio rivolto a valutatori umani (da cui sono poi state ricavate statistiche rilevanti).

---


## 4. Pipeline Sperimentale

L'architettura di test si basa su una netta separazione tra l'orchestrazione in Python e l'ambiente di simulazione in Unity, comunicando tramite file di stato:

1. **Preparazione della Simulazione (`set_config.py`)**
   * Estrae i parametri da una riga della griglia delle configurazioni sperimentali e genera il file `config.json`, rendendo i dati accessibili a Unity.
2. **Avvio della Simulazione (`master_run.py`)**
   * Genera il file segnale `start_play.txt`. In Unity, l'`AutoPlayManager` monitora costantemente la presenza di questo file: non appena lo rileva, lo elimina e avvia la simulazione.
3. **Caricamento della Configurazione (`config.json`)**
   * Il componente `ConfigLoader` in Unity legge il file `config.json`, lo valida e lo utilizza per impostare correttamente i parametri della scena.
4. **Esecuzione e Raccolta Dati (`logs/...`)**
   * Durante l'esecuzione, l'agente compila dei file di log nel progetto (tramite semplici istruzioni di stampa) per tracciare le metriche fondamentali allo studio.
5. **Terminazione della Simulazione**
   * Al termine della simulazione (indipendentemente dalla causa di arresto), il `SimulationManager` genera il file segnale `sim_done.txt`.
6. **Elaborazione e Iterazione (`master_run.py`)**
   * Lo script Python controlla ogni **500 ms** l'esistenza di `sim_done.txt`. Quando il file viene rilevato, avvia gli script di post-processing per generare le rappresentazioni dei dati (in questo caso esportazione su fogli Excel o generazione di grafici/immagini tramite *PedPy*). 
   * Successivamente, avvia la simulazione seguente, assicurandosi di assegnare nomi univoci ai file delle statistiche per evitare sovrascritture.
7. **Creazione del Notebook**
   * Sebbene non sia vincolato a un formato specifico, l'uso di **Pandas** permette di schematizzare i dati estratti all'interno di un notebook (es. Jupyter), rendendo l'analisi finale pulita, riproducibile e chiara.
