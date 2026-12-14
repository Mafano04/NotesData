# Appunti Riguardanti Ipotesi di Test Effettivi  

## Impostazione dei test

### Pipeline: 
Idealmente verrà utilizzata quella di Geremy, per quanto riguarda la parte di lancio questa è da valutare test per test:

| Test | Lancio manuale |
| :--- | :--- |
| MutualExclusion | No (lancio via script) |
| LadderNav | Sì |
| UnitySc | No (lancio via script; prime run esplorative opzionali a mano) |
| JaCaMoSc | Sì |
| bdiCommunicationLimit | No (lancio via script) |
| StartupCost | No (lancio via script) |
| NarrowPassage | Sì |
| AnimationContext | Sì |
| UserEval | Sì |
 
### Meccanismi e struttura
Prendi spunto dal materiale di Tosato

>Vedi files precedenti per più informazioni, qui è presente solo un riassunto

## Informazioni Preliminari

### Testing Bilaterale: Dicotomia Unity-JaCaMo

Entrambi gli aspetti devono essere valutati (in alcuni casi in maniera separata)

- **JaCaMo**: scalabile sulla complessità dell'agente
- **Unity**: scalabile sulla quantità di agents e artifacts

### Test visivi

I test di tipo `Visual` non si basano su soglie numeriche ma sull'osservazione (video e traiettorie) con una checklist, oppure sul giudizio di un utente dentro il sistema.

- **`NarrowPassage`:** passaggi fisici particolari: per ora le porte; possono esserci altri tipi di passaggi precari. Le scale sono già in `LadderNav`.
- **`AnimationContext`:** valutazione dell'animazione in contesti specifici (curve strette, fermate e ripartenze, scale, interazione con un artefatto, attesa in coda), anche come confronto Capsula vs Animation.
- **`UserEval`:** valutazione dell'utente all'interno del sistema (VR o prima persona), con questionario.
- **Materiali:** video e traiettorie si possono preparare con lo stesso script della pipeline, ma la valutazione è manuale.

### Elementi comuni a tutti i test

- **Ripetizioni:** ogni combinazione del design viene ripetuta più volte (nella tesi di Geremy 3 ripetizioni si sono rivelate insufficienti); il numero si sceglie con una run pilota, in base alla variabilità misurata.
- **Seed:** registrato per ogni run, così la run si può riprodurre.
- **Chiave:** `RunId` compare in tutti i file di un test, per poterli unire.
- **Tipo di agente:** `AgtType` identifica il tipo di agente (ML vs NavMesh; Capsula vs Animation; Social vs notSocial) e compare nei log per agente.
- **Misura delle prestazioni:** su build (non nell'editor), scartando i primi secondi di riscaldamento, con hardware fisso e documentato. Il logging va fatto con buffer, perché una scrittura su disco a ogni riga altera la misura. Il frame time si riporta in percentili (p50, p95, p99), non in media. CPU e RAM di Unity e della JVM di JaCaMo vengono campionate da un processo esterno (l'orchestratore).

### Esito della simulazione: `EndCause`

`EndCause` è un esito, non un fattore del design: assume **un solo valore per run**. `EndT` è l'istante di fine della run.

| Valore | Significato |
| :--- | :--- |
| `completed` | Tutti i task terminati. |
| `timeout` | Limite di tempo interno raggiunto, con Unity che risponde ancora. |
| `stuck` | Nessun progresso per T secondi con task incompleti (blocco o deadlock). |
| `hang` | Il processo non risponde: lo rileva l'orchestratore con un timeout esterno. |
| `crash` | Processo terminato con errore (eccezione, memoria esaurita). |
| `aborted` | Run fermata dall'utente o dall'orchestratore: va esclusa dall'analisi. |

- **Registrazione:** in Unity la causa viene passata a `SimulationManager` (da `Finished()`), che la scrive in un solo punto. Se Unity non scrive nulla, la decide l'orchestratore dal codice di uscita e dal timeout esterno: un file mancante vale `crash` o `hang`.
- **Per run, non per riga:** va scritto nel riepilogo di run (oppure ripetuto su ogni riga).
- **Non scartare i fallimenti:** nella scalabilità sono il risultato (capacità = massimo n con tasso di completamento ≥ X%). Si escludono solo le run `aborted`.
- **Soglia del timeout:** da motivare (ad esempio un multiplo del tempo con n=1), altrimenti ad alto n i `timeout` misurano la soglia e non il sistema.

## Test Ipotizzati e HowTo

| TestName | TestField | TestExpl | HowTo |
|----------|-----------|----------|-------|
| MutualExclusion | AgtArtCohesion | Più agenti dello stesso tipo devono appropriarsi dello stesso artefatto, uno alla volta. Si verifica che nessuno lo usi insieme a un altro, che tutti vengano serviti e quanto costa l'attesa al crescere di n. | I dati verranno scritti nel file AcquisitionRelease.CSV e presi dall'artifact, le metriche (TimeStamps sincronizzate ed action [`tryAcquire`, `Acquire`, `Release`]) verranno lette e poi verrà valutata un eventuale sovrapposizione con semplici operazioni matematiche. |
| LadderNav | EnvComps | Più agenti, in differenti configurazioni, devono percorrere le scale, verificarne il comportamento è importante sotto il punto di vista del realismo dello scenario e della navigabilità di questo. | I dati sono dei semplici transform e rotation e visualizzati tramite immagini PedPy |
| UnitySc | Scalability | Semplicemente viene lanciato uno scenario realistico, ma con un numero variabile di agenti e artefatti | I dati vengono raccolti sia lato agente (completamento dei task) sia lato Unity (tempi di frame, scarti temporali e saturazione dei passi fisici/logici), poi aggregati per analizzare l'andamento al crescere di n e m. Per individuare le funzioni pesanti si inseriscono `ProfilerMarker` sui candidati (sensori a raggi e osservazioni, scrittura dei log, animazioni, funzioni che scorrono tutti gli agenti) e si riporta la quota di frame di ciascuno, con e senza rendering. Si registrano anche il numero di socket aperti (struttura 1:1 agente/artefatto) e la latenza di un messaggio di prova Unity↔JaCaMo. |
| JaCaMoSc | Scalability | Viene eseguito uno scenario aumentando progressivamente la complessità cognitiva e interattiva degli agenti (dimensione della belief base, numero di piani/regole, frequenza di messaggi e azioni sugli artefatti) per verificare la tenuta del ciclo deliberativo BDI. | I dati vengono raccolti lato JaCaMo tramite architettura custom dell'agente (AgArch) e logging sincronizzato sull'artefatto, poi aggregati per valutare latenze, code e throughput al crescere della complessità k. CPU e heap della JVM (con le pause del garbage collection) sono campionati dall'orchestratore. |
| bdiCommunicationLimit | AgtArtCohesion | Più agenti coesistono e comunicano nello stesso ambiente, si stressa questo aspetto generando alta complessità comunicativa. Il test non sarà lato JaCaMo ma lato Unity, nella sua rappresentazione: nessuna strumentazione lato JaCaMo. | Rampa del carico: cresce la frequenza di messaggi per agente (r msg/s) e cambia la topologia (coppie, tutti-a-tutti). Tutte le misure sono prese in Unity, nel punto in cui avatar e artefatti ricevono e inviano messaggi (WebSocket di avatar e artefatti, conversazioni tra avatar): ogni messaggio ha un timestamp di invio e uno di ricezione (orologio monotono di Unity). Gli agenti JaCaMo usano un piano minimo che risponde subito (echo), così la latenza andata e ritorno si misura interamente in Unity; si osservano anche messaggi accodati o persi e l'effetto sul frame time. Si ferma quando i messaggi si accumulano. |
| StartupCost | Scalability | Quanto costa mettere in piedi lo scenario prima del primo step al crescere di agenti e artefatti: caricamento della scena, inizializzazione degli agenti, apertura dei socket e avvio di JaCaMo. | Timestamp con `Time.realtimeSinceStartup` in punti fissi (fine caricamento scena, fine `Awake`/`Start` degli agenti, socket pronti, primo step); il tempo di JaCaMo lo misura l'orchestratore (avvio del processo → pronto). Misura su build, non nell'editor; serie fredda e serie calda separate, almeno 10 ripetizioni, si riporta la mediana. |
| NarrowPassage | Visual | Più agenti devono attraversare passaggi fisici particolari: nel test le porte; possono esserci altri tipi di passaggi precari. Si valuta se navigazione, collisioni e comportamento tra agenti sono credibili e se compaiono blocchi o compenetrazioni, con 1 o n agenti. | Le configurazioni vengono eseguite in sequenza e registrate (video dall'alto e traiettorie, immagini PedPy). Un valutatore compila una checklist per ogni passaggio: collisioni con muri e tra agenti, blocchi o deadlock, compenetrazioni, deviazioni e rallentamenti anomali. Confronto tra tipi di agente (ML vs NavMesh). Le scale restano in LadderNav. |
| AnimationContext | Visual | Valutazione dell'animazione in contesti specifici: curve strette, fermate e ripartenze, scale, interazione con un artefatto, attesa in coda. Si confronta anche l'avatar con animazione contro la semplice capsula. | Per ogni contesto una scena breve e ripetibile, registrata da una vista ravvicinata e da una laterale (non solo dall'alto, dove le rotazioni si leggono male). Checklist del valutatore: piedi che scivolano (foot sliding), transizioni brusche tra camminata, attesa e rotazione, compenetrazioni, coerenza tra animazione e velocità reale. |
| UserEval | Visual | Un utente valuta gli agenti dall'interno del sistema (VR o prima persona), mentre condivide lo spazio con loro. Si valutano naturalezza, credibilità e comfort. | L'utente attraversa scenari fissati (porta, coda, scale) con agenti di tipo diverso. Posizione e rotazione dell'utente vengono registrate (`UserStats.txt` di `StatsWriter`) insieme alle traiettorie degli agenti, per ricavare le distanze interpersonali. Dopo ogni scenario compila un questionario con scala Likert a 5 punti, come nello studio di Geremy. Partecipanti: almeno 20, da confermare. |

## Setup dei Test

| TestName | Setup |
| :--- | :--- |
| **MutualExclusion** | **`n Agt × 1 Art`** |
| **LadderNav** | **`n Agt × j Spot`** |
| **UnitySc** | **`n Agt × m Art`** |
| **JaCaMoSc** | **`n Agt (complessità k)`** |
| **bdiCommunicationLimit** | **`n Agt × r (msg/s) × topologia`** |
| **StartupCost** | **`n Agt × m Art`** |
| **NarrowPassage** | **`n Agt × tipo di passaggio (porta)`** |
| **AnimationContext** | **`contesto × tipo di corpo (Capsula/Animation) × n Agt`** |
| **UserEval** | **`scenario × n Agt × tipo di agente`** |

>I test (soprattutto quelli sulla Scalability) sono da valutare su diversi agenti (ML vs navMesh; Capsula vs Animation; Social vs notSocial). Fa eccezione `MutualExclusion`: nel codice visto solo gli agenti ML usano la prenotazione degli artefatti, quindi gli agenti NavMesh servono al massimo come confronto.
