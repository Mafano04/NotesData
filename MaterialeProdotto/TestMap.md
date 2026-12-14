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
| TimeScale | Sì |
| StartupCost | No (lancio via script) |
| QueueRealism | No (lancio via script) |
 
### Meccanismi e struttura
Prendi spunto dal materiale di Tosato

>Vedi files precedenti per più informazioni, qui è presente solo un riassunto

## Informazioni Preliminari

### Testing Bilaterale: Dicotomia Unity-JaCaMo

Entrambi gli aspetti devono essere valutati (in alcuni casi in maniera separata)

- **JaCaMo**: scalabile sulla complessità dell'agente
- **Unity**: scalabile sulla quantità di agents e artifacts

### Elementi comuni a tutti i test

- **Ripetizioni:** ogni combinazione del design viene ripetuta più volte (nella tesi di Geremy 3 ripetizioni si sono rivelate insufficienti); il numero si sceglie con una run pilota, in base alla variabilità misurata.
- **Seed:** registrato per ogni run, così la run si può riprodurre.
- **Chiave:** `RunId` compare in tutti i file di un test, per poterli unire.
- **Tipo di agente:** `AgtType` identifica il tipo di agente (ML vs NavMesh; Capsula vs Animation; Social vs notSocial) e compare nei log per agente.
- **Misura delle prestazioni:** su build (non nell'editor), scartando i primi secondi di riscaldamento, con hardware fisso e documentato. Il logging va fatto con buffer, perché una scrittura su disco a ogni riga altera la misura. Il frame time si riporta in percentili (p50, p95, p99), non in media. CPU e RAM di Unity e della JVM di JaCaMo vengono campionate da un processo esterno (l'orchestratore).

### Soglie di servizio (SLO)

- **`SloMet`:** vero se il p95 del frame time resta ≤ 11,1 ms (90 Hz, riferimento per la VR). Soglia da confermare in base al dispositivo target.
- **Capacità:** massimo n per cui `SloMet` è vero e il tasso di completamento è ≥ X%.

### Esito della simulazione: `EndCause`

`EndCause` è un esito, non un fattore del design: sta tra le metriche dei test (soprattutto quelli sulla Scalability) e assume **un solo valore per run**. `EndT` è l'istante di fine della run.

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
- **Prestazioni inaccettabili:** non sono una causa di fine (una run `completed` può avere un frame time troppo alto): si tengono in una metrica separata, `SloMet` (vedi sopra).

## Test Ipotizzati e HowTo

| TestName | TestField | TestExpl | HowTo |
|----------|-----------|----------|-------|
| MutualExclusion | AgtArtCohesion | Più agenti dello stesso tipo devono appropriarsi dello stesso artefatto, uno alla volta. Si verifica che nessuno lo usi insieme a un altro, che tutti vengano serviti e quanto costa l'attesa al crescere di n. | I dati verranno scritti nel file AcquisitionRelease.CSV e presi dall'artifact, le metriche (TimeStamps sincronizzate ed action [`tryAcquire`, `Acquire`, `Release`]) verranno lette e poi verrà valutata un eventuale sovrapposizione con semplici operazioni matematiche. |
| LadderNav | EnvComps | Più agenti, in differenti configurazioni, devono percorrere le scale, verificarne il comportamento è importante sotto il punto di vista del realismo dello scenario e della navigabilità di questo. | I dati sono dei semplici transform e rotation e visualizzati tramite immagini PedPy |
| UnitySc | Scalability | Semplicemente viene lanciato uno scenario realistico, ma con un numero variabile di agenti e artefatti | I dati vengono raccolti sia lato agente (completamento dei task) sia lato Unity (tempi di frame, scarti temporali e saturazione dei passi fisici/logici), poi aggregati per analizzare l'andamento al crescere di n e m. Per individuare le funzioni pesanti si inseriscono `ProfilerMarker` sui candidati (sensori a raggi e osservazioni, scrittura dei log, animazioni, funzioni che scorrono tutti gli agenti) e si riporta la quota di frame di ciascuno, con e senza rendering. Si registrano anche il numero di socket aperti (struttura 1:1 agente/artefatto) e la latenza di un messaggio di prova Unity↔JaCaMo. |
| JaCaMoSc | Scalability | Viene eseguito uno scenario aumentando progressivamente la complessità cognitiva e interattiva degli agenti (dimensione della belief base, numero di piani/regole, frequenza di messaggi e azioni sugli artefatti) per verificare la tenuta del ciclo deliberativo BDI. | I dati vengono raccolti lato JaCaMo tramite architettura custom dell'agente (AgArch) e logging sincronizzato sull'artefatto, poi aggregati per valutare latenze, code e throughput al crescere della complessità k. CPU e heap della JVM (con le pause del garbage collection) sono campionati dall'orchestratore. |
| bdiCommunicationLimit | AgtArtCohesion | Più agenti coesistono e comunicano nello stesso ambiente, si stressa questo aspetto generando alta complessità comunicativa | Rampa del carico: cresce la frequenza di messaggi per agente (r msg/s) e cambia la topologia (coppie, tutti-a-tutti). Ogni messaggio porta il timestamp di invio (orologio monotono). Il ricevente scrive latenza e dimensione della mailbox dai hook di AgArch. Si ferma quando i messaggi si accumulano. |
| TimeScale | Reliability | Si indica fino a che velocità i dati sono accurati (somiglianza rispetto a timeScale=1). La variabile `DiffVsBaseline` si scompone in due componenti: differenza tra posizione media e differenza sulle task completate rispetto alla baseline (`timeScale = 1`). | Scenario ripetuto a velocità diverse scrive in diversi files `<TS>EnvData.CSV`, questi verranno comparati in un secondo momento. Prima si misura la variabilità naturale tra run ripetute a `timeScale = 1`, usata come soglia per attribuire le differenze alla velocità e non al caso. |
| StartupCost | Scalability | Quanto costa mettere in piedi lo scenario prima del primo step al crescere di agenti e artefatti: caricamento della scena, inizializzazione degli agenti, apertura dei socket e avvio di JaCaMo. | Timestamp con `Time.realtimeSinceStartup` in punti fissi (fine caricamento scena, fine `Awake`/`Start` degli agenti, socket pronti, primo step); il tempo di JaCaMo lo misura l'orchestratore (avvio del processo → pronto). Misura su build, non nell'editor; serie fredda e serie calda separate, almeno 10 ripetizioni, si riporta la mediana. |
| QueueRealism | AgtArtCohesion | Con n agenti (da 2 a 8) e 2 artefatti (in serie o in parallelo, da fissare) si sviluppa una coda. Si valuta se è realistica: ordine di servizio, posizione e distanze degli agenti in attesa e loro comportamento mentre aspettano. | Eventi (`arrive`, `wait_start`, `acquire`, `use_start`, `use_end`, `release`) scritti nello stesso CSV di MutualExclusion e posizioni prese dalla traiettoria, unite con lo stesso identificativo dell'agente. Posizioni di partenza equidistanti, seed registrato e durata del servizio S variata (valore del codice e uno più realistico). Elaborazione con PedPy (densità, velocità, flusso) e con metriche di posizione: distanza dall'artefatto per rango di arrivo, distanza tra agenti consecutivi, allineamento, aderenza FIFO, movimento durante l'attesa, ritardo di reazione. |

## Setup e Metriche dei Test

| TestName | Setup | Metrics |
| :--- | :--- | :--- |
| **MutualExclusion** | **`n Agt × 1 Art`** | `RunId`; `AgtId`; `AgtType`; `ArtId`; `Action`; `Timestamp`; `EndCause`; `EndT`; |
| **LadderNav** | **`n Agt × j Spot`** | `RunId`; `AgtId`; `AgtType`; `transform`; `rotation`; `Timestamp`; |
| **UnitySc** | **`n Agt × m Art`** | `RunId`; `AgtId`; `AgtType`; `CountTaskDone`; `Timestamp`; `FrameTimeMs` (p50/p95/p99); `DeltaTimeMs`; `FixedStepClamps`; `CpuPct`; `RamMB`; `GCAllocBytes`; `MarkerMs`; `SocketCount`; `PingLatencyMs`; `SloMet`; `EndCause`; `EndT`; |
| **JaCaMoSc** | **`n Agt (complessità k)`** | `RunId`; `AgtId`; `AgtType`; `CountTaskDone`; `Timestamp`; `ReasoningCycleMs`; `CyclesPerSec`; `MailBoxSize`; `EventQueueSize`; `ActionLatencyMs`; `CpuPctJvm`; `JvmHeapMB`; `GcPauseMs`; `EndCause`; `EndT`; |
| **bdiCommunicationLimit** | **`n Agt`** | `RunId`; `AgtId`; `AgtType`; `MsgSent`; `MsgRecv`; `MsgLost`; `LatencyMs`; `MailBoxSize`; `ThroughputMsgPerSec`; `ReasoningCycleMs`; `EndCause`; `EndT`; |
| **TimeScale** | **`timeScale × n Agt`** | `RunId`; `TimeScale`; `RealTimeFactor`; `SimTimeTot`; `CompletionRate`; `FixedStepClamps`; `DiffVsBaseline` (`DiffPosMedia`; `DiffTaskCompletate`); |
| **StartupCost** | **`n Agt × m Art`** | `RunId`; `AgtN`; `ArtM`; `ColdWarm`; `SceneLoadMs`; `AgentInitMs`; `SocketSetupMs`; `JaCaMoReadyMs`; `TimeToFirstStepMs`; `RamMB`; `EndCause`; `EndT`; |
| **QueueRealism** | **`n Agt (2–8) × S`** | `RunId`; `AgtId`; `AgtType`; `ArtId`; `Event`; `Timestamp`; `QueueLen`; `WaitTimeMs`; `DistToArtM`; `NeighborDistM`; `QueueLinearity`; `FifoRankCorr`; `WaitDisplacementM`; `ReactionDelayMs`; `EndCause`; `EndT`; |

>I test (soprattutto quelli sulla Scalability) sono da valutare su diversi agenti (ML vs navMesh; Capsula vs Animation; Social vs notSocial). Fanno eccezione `MutualExclusion` e `QueueRealism`: nel codice visto solo gli agenti ML usano la prenotazione degli artefatti, quindi gli agenti NavMesh servono al massimo come confronto.