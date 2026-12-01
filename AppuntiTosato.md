# Appunti Tesi: Tosato

## Architettura e Flusso dei Dati
La raccolta, la preparazione e l'analisi dei dati di simulazione in Unity e Python si basano su diversi moduli dedicati, i principali sono:
* **`PedPyInitializer.cs`:** Prepara l'ambiente e i file di output per l'analisi spaziale all'avvio della scena.
* **`PedPySceneExporter.cs`:** All'avvio della scena esporta in `SceneBlueprint.json` posizione e dimensione di obiettivi, target e zone (WZ/TZ), usati da `pedPy.py` per disegnare le zone e calcolare il tempo trascorso in ciascuna.
* **`StatsWriter.cs`:** Gestisce la scrittura centralizzata dei log di training, test e traiettorie.
* **`RLAgentPlanning.cs`:** Agente ML-Agents che gestisce il sistema a zone (WZ/TZ) e, durante l'episodio, raccoglie tempi, distanze e attivazioni del NavMesh; a fine episodio scrive `ZoneStatsArtifact.txt` e `ArtifactStatsDetail.txt` e alimenta `StatsWriter` ad ogni passo.
* **`AgentScriptNavMesh.cs`:** Agente controllato dal NavMesh di Unity. Non scrive log: al termine del percorso chiama `PythonAgent.WriteStats`.
* **`PythonAgent.cs`:** Campiona posizione e velocità dell'agente a intervalli regolari e le scrive in un file di log quando l'agente termina.
* **`pedPy.py`:** Elabora i file di traiettoria, calcola metriche e permanenza nelle zone, genera grafici e confronti tramite **PedPy**, `pandas`, `matplotlib` e `seaborn`. Lanciato al termine della simulazione.

### Flusso dei dati
**Agente ML (simulazioni del sistema a zone):**
1. All'avvio della scena `PedPyInitializer` salva `BackgroundMap.png` e cancella `PedPyStats.txt` e `UserStats.txt`; `PedPySceneExporter` scrive `SceneBlueprint.json` con obiettivi, target e zone.
2. Durante l'episodio `RLAgentPlanning` scrive la traiettoria con `StatsWriter.WritePedPyStats` (ad ogni decisione) e riempie i dizionari di tempi, distanze e attivazioni del NavMesh.
3. In `Finished()` scrive `ZoneStatsArtifact.txt` (una riga per episodio) e `ArtifactStatsDetail.txt` (una riga per artefatto).
4. `pedPy.py` legge `PedPyStats.txt`, `BackgroundMap.png` e `SceneBlueprint.json` e produce l'immagine della traiettoria con le zone.
5. Dalla tesi (script non visti): `fill_excel.py` riporta le metriche dei due file di metriche nel foglio Excel; l'analisi statistica è svolta in un notebook Jupyter.

**Agente NavMesh:** `AgentScriptNavMesh.Fine()` → `PythonAgent.WriteStats(4f, "Nav")` → `LogTraining/<runID>/Ambienti/<ambiente><runID>.txt`. Nel codice visto non passa da `StatsWriter` né da `PedPyStats.txt`, e usa `RLAgentScript`, `CurriculumHandler` ed `EnvironmentHandler` invece delle classi di `RLAgentPlanning`: non è chiaro se faccia parte della scena del fast-food.

---

## Script e Classi

### 1. `StatsWriter.cs`
**Ruolo:** Classe statica dedicata alla registrazione delle metriche di simulazione, dei parametri di training e delle traiettorie per PedPy.

**Metodi principali:**

| metodo(args) | funzionamento |
| :--- | :--- |
| `setupCurriculum(String runId, String env, float minScore, Curriculum curriculum)` | Imposta `runID` e attiva la modalità training (`isTraining = true`); se `runId` non è vuoto crea le cartelle di salvataggio (`Stats/<runId>_<timestamp>`, `TensorBoard` e `Screenshot Env`). |
| `setupTesting(String runId)` | Imposta `runID` e attiva la modalità test (`isTraining = false`); se `runId` non è vuoto crea la cartella base e resetta (`Delete`) la sottocartella `TestLog` per ripulire eventuali run precedenti. |
| `WriteAgentStats(float x, float z, Group group, float desiredSpeed, float realSpeed, float angle, string envID, string ID, int iteraction)` | In fase di test (`!isTraining` e `runID != ""`) appende una riga in `AgentStats.txt` (separatore `;`) con timestamp, tempo trascorso, coordinate `x` e `z`, gruppo, velocità desiderata e reale, angolo, ID ambiente, ID agente e iterazione. |
| `WritePedPyStats(float x, float y, float z, int ID)` | Appende in `Assets/PedPy/PedPyStats.txt` (separatore tab `\t`) una riga con `ID`, tempo trascorso in centesimi di secondo e coordinate `x` e `z` scalate per `50` in formato invariante. Non controlla `isTraining` o `runID`. |
| `WriteUserStats(float x, float z, Quaternion rotation)` | Appende in `Assets/PedPy/UserStats.txt` (separatore tab `\t`) una riga con ID fisso `0`, tempo trascorso in centesimi di secondo, coordinate `x` e `z` scalate per `50` e rotazione (`Quaternion`). Non controlla `isTraining` o `runID`. |
| `WriteEnvStats(Group group, int episodeDuration)` | In fase di test (`!isTraining` e `runID != ""`) appende in `EnvStats.txt` (separatore `;`) data/ora, epoch time, durata dell'episodio e gruppo. |
| `WriteEnvTimeStats(int episodeDuration)` | In fase di test (`!isTraining` e `runID != ""`) appende in `EnvTimeStats.txt` (separatore `;`) data/ora, epoch time e durata dell'episodio. |
| `WriteAgentCollision(float x, float z, string tag, string pos, string ID)` | In fase di test (`!isTraining` e `runID != ""`) appende in `AgentCollision.txt` (separatore `;`) timestamp, tempo trascorso, coordinate `x` e `z`, `tag`, `pos` e `ID` dell'agente. |
| `WriteChangeEnv(string envName, float minScore, string phase)` | In fase di training (`isTraining` e `runID != ""`) appende in `EnvironmentChanges.txt` (separatore `;`) timestamp, tempo trascorso, nome ambiente, `minScore` e fase del curriculum. |
| `WriteEnvRewards(float agentNumber, float reward)` | In fase di test (`!isTraining` e `runID != ""`) appende in `EnvRewards.txt` (separatore `;`) timestamp, tempo trascorso, numero agenti e `reward`. |
| `WriteGeneralSetting(Curriculum curriculum, IAgentConstants constants)` | In fase di training (`isTraining` e `runID != ""`) scrive in `GeneralSetting.txt` i parametri generali (reward, angolo/raggio vista, velocità, angoli, distanze prossimità) e i dettagli delle liste del curriculum (*Training*, *Retrain*, *Consolidation*). |
| `ChangeEnvSetup(string env)` | Se `runID` è impostato, crea (se assente) la sottocartella dedicata all'ambiente `env` dentro `TestLog` (`envPath`). |

**Note tecniche:**
* **Parametro `y` inutilizzato:** Nel metodo `WritePedPyStats`, la coordinata `y` viene passata come argomento ma non viene scritta nel file di output (viene salvata solo la proiezione sul piano `x, z`).
* **Gestione I/O:** Ogni chiamata ai metodi di scrittura apre e chiude immediatamente uno `StreamWriter` in modalità *append*; su simulazioni molto lunghe o con molti agenti, questo comportamento può introdurre overhead sul disco.

---

### 2. `PedPyInitializer.cs`
**Ruolo:** Componente `MonoBehaviour` responsabile dell'inizializzazione dei file e della mappa visiva per l'analisi con PedPy.

**Metodi principali:**

| metodo(args) | funzionamento |
| :--- | :--- |
| `Start()` | Avviato all'inizio della scena: chiama `Capture()` per generare la mappa di sfondo ed elimina eventuali log precedenti (`PedPyStats.txt` e `UserStats.txt`) in `Assets/PedPy` per evitare di accodare nuovi dati a simulazioni vecchie. |
| `Capture()` | Cattura uno screenshot dalla `Camera` collegata allo script tramite `targetTexture` e lo salva in `Assets/PedPy/BackgroundMap.png`, fornendo a **PedPy** la mappa di riferimento su cui tracciare i percorsi degli agenti. |

**Note tecniche:**
* **Dipendenza con `StatsWriter.cs`:** Deve essere eseguito prima che `WritePedPyStats()` e `WriteUserStats()` inizino a scrivere, poiché questi ultimi operano in modalità *append* e presuppongono che i file siano stati ripuliti all'avvio della scena.

---

### 3. `PedPySceneExporter.cs`
**Ruolo:** Componente `MonoBehaviour` (assegnato a `AnalysisManager`, secondo la tesi) che all'avvio della scena esporta in `Assets/PedPy/SceneBlueprint.json` posizione e dimensione degli elementi della scena. Il file serve a `pedPy.py` per disegnare le zone sulle traiettorie (`draw_scene_blueprint`) e per calcolare il tempo trascorso in ciascuna zona (`load_zones`, `analyze_time_in_zones`).

**Metodi principali:**

| metodo(args) | funzionamento |
| :--- | :--- |
| `Start()` | Chiama `ExportBlueprint()`. |
| `ExportBlueprint()` | Crea un `SceneData`, cerca per nome i GameObject `Objectives` e `Targets` (`GameObject.Find`) e, se esistono, ne esporta i figli con `AddFromGroup`. Poi chiama `ExportWarningZones` ed `ExportTransitionZones`, serializza con `JsonUtility.ToJson(data, true)` e scrive `Assets/PedPy/SceneBlueprint.json` con `File.WriteAllText` (il file viene sovrascritto). |
| `AddFromGroup(GameObject group, string type, SceneData data)` | Per ogni figlio diretto **attivo** (`activeInHierarchy`) aggiunge un elemento di tipo `Objective` o `Target`: `x = position.x`, `y = position.z`, `size_x = lossyScale.x`, `size_y = lossyScale.z`, `rotation = eulerAngles.y`, `radius = 0`. Gli inattivi vengono saltati. |
| `ExportWarningZones(SceneData data)` | Per ogni `WarningZoneTrigger` attivo (`FindObjectsOfType`) legge il raggio dallo `SphereCollider` dello stesso GameObject (`7` se manca) e aggiunge un elemento `WarningZone` di nome `<nome> (WZ)`: `x`, `y` dalla posizione (x, z) del Transform, `size_x = size_y = 2·raggio`, `rotation = 0`, `radius`. |
| `ExportTransitionZones(SceneData data)` | Come sopra per ogni `ArtifactTrigger` attivo (raggio di default `2` se manca il collider), con tipo `TransitionZone` e nome `<nome> (TZ)`. |

**Formato di `SceneBlueprint.json`:** un oggetto `{"Items": [ ... ]}` con un elemento per oggetto esportato, nell'ordine obiettivi, target, WZ, TZ.

| campo | contenuto |
| :--- | :--- |
| `name` | Nome del GameObject (per le zone con suffisso ` (WZ)` o ` (TZ)`). |
| `type` | `Objective`, `Target`, `WarningZone` o `TransitionZone`. |
| `x` | Posizione `x` del Transform (coordinate mondo). |
| `y` | Posizione `z` del Transform: il piano della scena è (x, z), esportato come (x, y). |
| `size_x`, `size_y` | Obiettivi e target: `lossyScale` su x e z. Zone: diametro. |
| `rotation` | `eulerAngles.y` per obiettivi e target; `0` per le zone. |
| `radius` | Raggio per le zone; `0` per obiettivi e target. |

Le coordinate sono **non scalate**: il fattore `50` che le allinea alla traiettoria di `StatsWriter` viene applicato in `pedPy.py` (`SCALE = 50`).

**Note tecniche:**
* **Tutte le zone, non solo quelle dell'agente:** esporta ogni `WarningZoneTrigger` e `ArtifactTrigger` attivo nella scena, anche degli artefatti non assegnati all'agente (nelle immagini della tesi, Fig. 23, si vedono le TZ non assegnate).
* **Raggio locale del collider:** il raggio esportato è `SphereCollider.radius`, che non include la scala dell'oggetto. Per la WZ la scala è compensata da `WarningZoneTrigger` (tesi, Sez. 3.2), per la TZ no: se l'oggetto di `ArtifactTrigger` ha scala diversa da 1, il raggio disegnato non coincide con quello reale. È la stessa fonte di `tzRadius` in `ZoneStatsArtifact.txt`.
* **Centro della zona:** la posizione è quella del Transform, non il centro del collider. Se il centro di una zona è spostato tramite `SphereCollider.center` (tesi, Sez. 3.2), il JSON non lo riporta e la zona disegnata, e il tempo nelle zone calcolato da `pedPy.py`, risultano traslati.
* **Dimensioni di obiettivi e target:** vengono dalla scala del Transform, non dalle dimensioni del collider.
* **Raccolta per nome:** `Objectives` e `Targets` sono cercati con `GameObject.Find`; se mancano o sono inattivi vengono saltati senza avviso. Si esportano solo i figli diretti attivi.
* **Momento di esportazione:** avviene in `Start()`, quindi il file riflette i raggi presenti in quel momento (vedi punti non verificati).
* **File e cartella:** `Assets/PedPy/SceneBlueprint.json` viene riscritto a ogni avvio; lo script non crea la cartella `Assets/PedPy`.

---

### 4. `pedPy.py`
**Ruolo:** Script Python di analisi traiettorie, calcolo metriche e visualizzazione basato su **PedPy**, `pandas`, `matplotlib` e `seaborn`, richiamato da `master_run.py` al termine delle simulazioni.

**Funzioni principali:**

| funzione(args) | funzionamento |
| :--- | :--- |
| `preprocess_file(file_path, clean_path)` | Legge un file di traiettoria separato da tab (`\t`), rimuove le virgole usate come separatori delle migliaia e salva il file ripulito. |
| `draw_scene_blueprint(ax, blueprint_path)` | Legge `SceneBlueprint.json` e disegna sull'asse `matplotlib` le zone circolari (`WarningZone` e `TransitionZone`) e i rettangoli ruotati (`Objective` e altri elementi) scalati per `50`. |
| `compute_agent_metrics(traj, agent_names)` | Calcola per ogni agente durata totale in secondi, distanza percorsa e velocità media a partire da coordinate e `frame_rate`. |
| `load_zones(blueprint_path)` | Estrae da `SceneBlueprint.json` le liste delle `WarningZone` e `TransitionZone` con posizione e raggio scalati per `50`. |
| `analyze_time_in_zones(traj, blueprint_path)` | Calcola per ciascun agente il tempo (in secondi e percentuale) trascorso in *Transition Zone*, *Warning Zone* e *Free Navigation* (dando priorità alla *Transition Zone*). |
| `plot_trajectories_with_zones(...)` | Sovrappone le traiettorie degli agenti a `BackgroundMap.png` e al blueprint delle zone, salvando l'immagine (es. in `traiettorie/configurazione<N>.png`) o mostrandola a video. |
| `plot_zone_time_pie_charts(...)` | Genera un grafico a torta per agente con la distribuzione temporale tra *Free Navigation*, *Warning Zone* e *Transition Zone*. |
| `draw_table_image(df, title)` | Esporta un `DataFrame` in formato immagine tabellare con intestazione stilizzata. |
| `create_heatmap(...)` e `create_comparison_heatmap(...)` | Generano heatmap affiancate (`hist2d` su griglia `100x100` sopra `BackgroundMap.png`) per confrontare la copertura spaziale tra agenti `ML-Agent` e `NavMesh`. |
| `plot_metric_with_values(...)` | Crea un grafico a barre (`seaborn`) con i valori numerici etichettati sopra ciascuna barra. |
| `plot_zone_time_distribution(...)` | Disegna un grafico a barre impilate del tempo trascorso nelle tre zone per ciascun agente. |
| `plot_timeline_zones(traj, blueprint_path)` | Mostra con una barra temporale (`pcolormesh`) la sequenza delle zone attraversate da ciascun agente nel tempo. |
| `plot_speed_over_time(...)` | Calcola la velocità istantanea, applica una media mobile (`window=30`) con limite superiore a `150` e traccia l'andamento nel tempo. |
| `densify_trajectory(traj_df, factor)` | Interpola linearmente `factor` punti intermedi tra campioni consecutivi della traiettoria. |
| `create_zone_heatmap(...)` | Densifica i punti (`factor=2`), li classifica per zona e genera tre mappe a punti affiancate (*Free Navigation*, *Warning Zone*, *Transition Zone*). |
| `compare_scenarios(...)` | Confronta un file `baseline` e uno `warningzone` calcolando medie, variazioni percentuali (`Improvement (%)`) e una griglia di grafici comparativi. |
| `main_analysis(...)` | Carica i file di traiettoria (`frame_rate=100`, `unit=1`), assegna ID/colori a `ML-Agent` e `NavMesh`, calcola metriche e zone e genera i grafici (o il solo plot della configurazione se `save_only_traj=True`). |

**Note tecniche:**
* **Fattore di scala:** Usa `SCALE = 50` e un'area di riferimento `[-1750, 1750]`, allineandosi al fattore moltiplicativo `50` applicato in `StatsWriter.cs`.
* **Esecuzione da CLI vs funzioni extra:** Nell'entry point `__main__` viene richiamato `main_analysis(..., save_only_traj=True)` per salvare rapidamente l'immagine della singola configurazione; molte altre funzioni di plot o il confronto `compare_scenarios` restano pensate per analisi esplorative o blocchi commentati. Se non si ha intenzione di generare grafi secondari. Buona parte dei metodi rimane inutilizzato
* **Assegnazione ruoli in `main_analysis`:** Divide l'elenco degli ID presenti a metà tra `ML-Agent` (prima metà) e `NavMesh` (seconda metà).

---

### 5. `RLAgentPlanning.cs`
**Ruolo:** Agente ML-Agents (`Agent`) che gestisce il sistema a zone (WZ/TZ). Qui sono descritte solo le parti che producono dati: cosa viene registrato, in quale momento e in quali file.

#### Dove nasce ogni colonna di `ZoneStatsArtifact.txt`
Riga **complessiva** (una per episodio), scritta da `LogZoneStatsTotal()` in `Assets/PedPy/ZoneStatsArtifact.txt` (separatore tab). Le metriche sono sommate sugli artefatti in `_assignedArtifacts`.

| colonna | origine |
| :--- | :--- |
| `agente` | `name` del GameObject dell'agente. |
| `configNumber`, `campione` | Campi pubblici dell'agente, valorizzati dall'esterno (secondo la tesi da `ConfigLoader`, Sez. 4.2). |
| `angularSpeed`, `warningSpeedMultiplier` | Campi pubblici dell'agente, scritti così come sono al momento del log. |
| `wzRadius` | `WarningZoneTrigger.WarningRadius` del **primo** artefatto assegnato. |
| `tzRadius` | `radius` dello `SphereCollider` di `ArtifactTrigger` del **primo** artefatto assegnato (raggio locale del collider). |
| `posObiettivo` | Campo pubblico dell'agente (default `"Dentro WZ"`). La tesi non dice che `ConfigLoader` lo scriva sull'agente: da verificare. |
| `tempoWZ` | Se `wzEntry > 0`: `tzEntry - wzEntry` se `tzEntry > 0`, altrimenti `wzExit - wzEntry` se `wzExit > 0`, altrimenti `0`. Se `wzEntry = 0`: `0`. |
| `navMesh` | Artefatti con NavMesh attivato diviso `_assignedArtifacts.Count` (con due artefatti: `0`, `0,5` o `1`). |
| `distanzaWZ`, `distanzaTZ` | Somma di `_distancesWZ` e `_distancesTZ` sugli artefatti. |
| `tempoTZ` | Se `tzEntry > 0` e `tzExit > 0`: `(tzExit - tzEntry) - InteractionDuration`, altrimenti `0`. `InteractionDuration` è letta da `ArtifactInteractionBehavior` dell'artefatto. |
| `tempoTot` | `Time.time - _episodeStartTime`. Comprende le durate delle interazioni. |
| `timeout` | Dichiarata nell'header ma **mai scritta** (le righe hanno 14 valori su 15 colonne). |

#### Colonne di `ArtifactStatsDetail.txt`
Una riga **per artefatto**, scritta da `LogArtifactStatsDetail()` in `Assets/PedPy/ArtifactStatsDetail.txt`.

| colonna | origine |
| :--- | :--- |
| `configNumber`, `agente` | Come sopra. |
| `artifactName` | `ArtifactName` dell'artefatto. |
| `tempoWZ`, `tempoTZ` | Stesse formule del file complessivo, ma per singolo artefatto e limitate a zero con `Mathf.Max(0f, ...)`. |
| `distWZ`, `distTZ` | Valori di `_distancesWZ` e `_distancesTZ` per quell'artefatto. |
| `navMesh` | `1` se `_navMeshActivations[artifact]` è vero, altrimenti `0`. |

**Timeout:** se `_timedOut` è vero (episodio oltre `_maxEpisodeDuration = 120` s) viene scritta comunque una riga con le metriche a `0`: una sola nel file complessivo, una per artefatto in quello di dettaglio. Così la simulazione risulta nei dati e viene riconosciuta in seguito (tesi, Sez. 4.3).

#### Eventi che alimentano i dati
Durante l'episodio `RLAgentPlanning` riempie dizionari `Artifact → valore`: `_wzEntryTimes`, `_wzExitTimes`, `_tzEntryTimes`, `_tzExitTimes` (istanti in `Time.time`), `_distancesWZ`, `_distancesTZ` (distanze) e `_navMeshActivations` (`bool`).

| momento / metodo | cosa registra |
| :--- | :--- |
| `OnEpisodeBegin()` | Svuota tutti i dizionari, imposta `_episodeStartTime = Time.time`, `_timedOut = false`, genera un nuovo `uniqueID` (Guid). |
| `HandleWarningZoneEnter(...)` (prenotazione riuscita) | `_wzEntryTimes[artifact] = Time.time`; azzera `_distancesWZ` e `_distancesTZ`; `_navMeshActivations[artifact] = false`. |
| `Update()` (ogni frame) | Se `approachingArtifact != null`, somma `Vector3.Distance(posizione, _lastTrackedPosition)` a `_distancesWZ` (stato Warning) o `_distancesTZ` (stato Transition). Se `Time.time - _episodeStartTime > 120` imposta `_timedOut` e chiama `Finished()`. |
| `OnArtifactTriggerEntered(...)` | `_tzEntryTimes[approachingArtifact] = Time.time`. |
| `EnableNavMeshMode()` | `_navMeshActivations[approachingArtifact] = true`. |
| `OnArtifactTriggerExited(...)` | `_tzExitTimes[approachingArtifact] = Time.time`, **prima** di controllare a quale agente si riferisce l'evento. |
| `HandleWarningZoneExit(...)` | `_wzExitTimes[approachingArtifact] = Time.time`, poi azzera `approachingArtifact`. |
| `Finished()` | Chiama `LogZoneStatsTotal()` e `LogArtifactStatsDetail()` (scrittura dei due file), poi `StatsWriter.WriteEnvStats(...)`. |

#### Chiamate a `StatsWriter`

| dove | chiamata |
| :--- | :--- |
| `OnActionReceived(...)`, se `walking` (ogni decisione) | `StatsWriter.WriteAgentStats(x, z, group, currentSpeed, GetCurrentSpeed(), angolo, envID, uniqueID, numberOfIteraction)` e `StatsWriter.WritePedPyStats(x, y, z, uniqueID.GetHashCode())`. Il secondo scrive la traiettoria letta da `pedPy.py`; l'ID cambia a ogni episodio perché `uniqueID` è un Guid nuovo. |
| `CollectObservations(...)` → `rewardsWallsAndTargetsObservations` e `CheckProxemicRanges` | `StatsWriter.WriteAgentCollision(x, z, tipo, tag, uniqueID)`: per i muri con tag `Small`; per gli agenti con tag `Large`, `Medium` o `Small` secondo l'intervallo, solo se l'indice del raggio è inferiore a `2·RaysNumber + 1`. |
| `Finished()` | `StatsWriter.WriteEnvStats(group, (int)(Time.time - tempoIniziale))`. |

Come indicato nella sezione 1, `WriteAgentStats`, `WriteAgentCollision` e `WriteEnvStats` scrivono solo in modalità test con `runID` impostato; `WritePedPyStats` scrive sempre.

**Note tecniche:**
* **Colonna `timeout` mai scritta:** vedi la tabella delle colonne.
* **Valori negativi solo nel file complessivo:** `tempoWZ` e `tempoTZ` in `LogZoneStatsTotal` non sono limitati a zero, mentre in `LogArtifactStatsDetail` sì. Coincide con quanto dice la tesi sui tempi negativi (Sez. 4.4): gli istanti di ingresso vengono sovrascritti ai rientri nella WZ, mentre quelli di uscita restano quelli precedenti.
* **Azzeramento al rientro nella WZ:** ad ogni ingresso riuscito nella WZ vengono riportati a `0` le distanze e `_navMeshActivations[artifact]` a `false`. `Artifact.SetCurrentUser` non impedisce il rientro (restituisce `true` se l'artefatto è libero o già prenotato dallo stesso agente), quindi l'unico filtro è il cooldown di `artifactCooldown` secondi, che parte dall'**ingresso nella TZ** e non dalla fine dell'interazione. Se l'agente esce dalla WZ e rientra dopo il cooldown, i dati della visita precedente vengono sovrascritti. Ricavato dal codice, non verificato nelle simulazioni; un indizio sarebbero righe di `ArtifactStatsDetail` con `tempoTZ > 0` ma `navMesh = 0`.
* **Attribuzione tramite `approachingArtifact`:** tempi e attivazioni sono scritti con `approachingArtifact` e non con l'artefatto dell'evento. Se è `null` (ad esempio TZ raggiunta senza una WZ registrata) il dato non viene scritto; un ingresso nella TZ di un artefatto non in avvicinamento viene attribuito a un altro (limite descritto in tesi, Sez. 3.6).
* **Attesa davanti a un artefatto occupato:** in quel ramo `_wzEntryTimes` non viene registrato, quindi `tempoWZ` risulta `0`. Con un solo agente il ramo non si presenta.
* **Distanze per frame, in 3D:** sono calcolate in `Update()` (ogni frame, non ogni decisione) con `Vector3.Distance`, che include anche la coordinata `y`. Se è in corso un'animazione di obiettivo, `Update()` esce prima del calcolo e `_lastTrackedPosition` non viene aggiornato.
* **Traiettoria anche durante il NavMesh:** `OnActionReceived` scrive `WriteAgentStats` e `WritePedPyStats` ogni volta che `walking` è vero, anche quando l'agente è guidato dal NavMesh (il blocco di movimento è saltato, quello di logging no).
* **Formato numerico:** le metriche sono scritte con due decimali (`F2`); i parametri (`angularSpeed`, `warningSpeedMultiplier`, `wzRadius`, `tzRadius`) senza formato. Le righe del file complessivo e quelle normali del file di dettaglio usano `FormattableString.Invariant`; la riga di timeout del file di dettaglio no.

---

### 6. `AgentScriptNavMesh.cs`
**Ruolo:** Agente controllato dal `NavMeshAgent` di Unity (nessun modello ML). Non registra tempi, distanze o traiettorie: al termine del percorso delega il log a `PythonAgent`.

**Metodi principali:**

| metodo(args) | funzionamento |
| :--- | :--- |
| `Start()` | Salva posizione e rotazione iniziali, colora l'agente in base al nome del genitore (`Sotto` rosso, `Sopra` ciano), legge il `TargetScript` del target finale (`targetFinaleNMA`) e imposta la prima destinazione con `GestisciDestinazione()`. Se `nDestinazioni == -1` usa tutti i `magneti` del target. Se `isRicalcola` è attivo avvia `RicalcoloPercorso()`. |
| `GestisciDestinazione()` | Tra i `nDestinazioni` punti (`magneti`) del target finale più vicini all'agente ne sceglie uno a caso, con probabilità inversamente proporzionale alla distanza. |
| `RicalcoloPercorso()` | Ogni 2 secondi ricalcola la destinazione se la distanza dalla destinazione è `>= 8`. |
| `FixedUpdate()` | Calcola la distanza orizzontale (senza `y`) tra l'agente e `agent.destination`; se è `<= distanzaDaTarget` chiama `Fine()`. Aggiorna anche animazione e orientamento. |
| `OnTriggerEnter(Collider other)` | Se il collider ha lo stesso nome del target finale chiama `Fine()`. |
| `Fine()` | Chiama `GetComponent<PythonAgent>().WriteStats(4f, "Nav")` e disattiva l'agente. È l'unico punto in cui parte il log. |

**Parametri che influenzano i dati:**

| parametro | significato | default |
| :--- | :--- | :--- |
| `distanzaDaTarget` | Distanza dalla destinazione entro cui l'agente termina. | `2` m |
| `nDestinazioni` | Numero di destinazioni candidate; `1` rende la destinazione deterministica, `-1` usa tutti i `magneti`. | `4` |
| `isRicalcola` | Se attivo, ricalcola la destinazione ogni 2 s quando la distanza è `>= 8`. | `false` |

**Note tecniche:**
* **Criterio di fine diverso dall'agente ML:** il NavMesh termina entro `distanzaDaTarget` dalla destinazione scelta o all'ingresso nel target finale; l'agente ML termina all'ingresso nel trigger del target finale (`RLAgentPlanning.OnTriggerEnter`). I due traguardi possono non coincidere, quindi durata e distanza non sono perfettamente confrontabili.
* **Nessuna misura in questo script:** `tempoUscita`, `oldPosition`, `startingPos` e `startingRot` sono dichiarati ma non usati.
* **Dipendenza da `PythonAgent`:** se il componente manca, `Fine()` va in errore. Una seconda chiamata a `Fine()` non duplica righe, perché le liste sono già state svuotate.
* **Traiettoria per PedPy:** lo script non chiama `StatsWriter.WritePedPyStats`; la traiettoria NavMesh letta da `pedPy.py` deve provenire da un altro componente (non visto).

---

### 7. `PythonAgent.cs`
**Ruolo:** Componente che campiona posizione e velocità dell'agente a intervalli regolari e le scrive in un file di testo quando l'agente termina (`WriteStats`). Nel codice visto è usato da `AgentScriptNavMesh` con tipo `"Nav"`.

**Metodi principali:**

| metodo(args) | funzionamento |
| :--- | :--- |
| `Start()` | Legge `runID` e il flag `testing` dal `CurriculumHandler` del genitore, assegna un `id` progressivo (`agentIDcounter++`), recupera gli altri `RLAgentScript` e l'`EnvironmentHandler`, memorizza posizione iniziale e `startTimestamp = environmentHandler.currentSteps`. Si iscrive a `EnvironmentHandler.RegularRefresh` (il commento nel codice dice: richiamato ogni 5 step). Assegna `colorIndex` dal nome del genitore (`Sotto` red, `Sopra` blue, `Destra` green, `Sinistra` yellow), altrimenti stampa un errore. |
| `GatherStats()` | A ogni `RegularRefresh`, se l'agente è attivo: `desiredSpeed` = `rlAgent.minMaxSpeed.y` (`1.7` se manca `RLAgentScript`); densità percepita = `1` + numero di altri agenti `RLAgentScript` attivi davanti all'agente; velocità = distanza tra `localPosition` attuale e precedente divisa per `Time.time - lastTimer`, arrotondata a 3 decimali e limitata a `desiredSpeed`. Aggiunge un campione a `avgSpeed`, `avgDensity`, `timestamps` (`currentSteps`) e `positions` (x e z locali, 3 decimali). |
| `WriteStats(float score, string type, bool finished = true)` | Se `environmentHandler != null`: se `testing` è vero appende al file una riga per campione. In ogni caso poi svuota `avgSpeed`, `avgDensity` e `positions` e riporta `startTimestamp` a `currentSteps`. `score` non è usato. |

**Formato del log:** `LogTraining/<runID>/Ambienti/<nome ambiente><runID>.txt`, dove il nome ambiente è quello del GameObject `transform.parent.parent`. Percorso relativo, separatore `;`, nessun header, una riga per campione.

| # | contenuto | origine |
| :--- | :--- | :--- |
| 1 | posizione x | `positions[i].x` (coordinate locali) |
| 2 | posizione z | `positions[i].z` |
| 3 | velocità | `avgSpeed[i]`: velocità tra due campioni, limitata a `desiredSpeed` |
| 4 | colore | `colorIndex` |
| 5 | id agente | `id` |
| 6 | velocità desiderata | `desiredSpeed` |
| 7 | timestamp (step) | `timestamps[i]` |
| 8 | tempo di arrivo (step) | `currentSteps - startTimestamp` se `finished`, altrimenti `-1`; uguale su tutte le righe dello stesso giro |
| 9 | tipo | argomento `type` (`"Nav"` per `AgentScriptNavMesh`) |

**Note tecniche:**
* **Unità diverse da `RLAgentPlanning`:** `timestamps` e il tempo di arrivo sono in step (`currentSteps`), non in secondi; la velocità è in unità locali al secondo (`Time.time`). Le coordinate sono locali e `y` non è scritta.
* **`timestamps` non viene svuotata in `WriteStats`:** se lo stesso agente scrive più giri, dal secondo in poi `timestamps[i]` non corrisponde più alla posizione `positions[i]`. Con `AgentScriptNavMesh`, che si disattiva dopo `Fine()`, il problema c'è solo se l'agente viene riutilizzato.
* **`avgDensity` raccolta ma mai scritta**; la densità conta solo gli agenti `RLAgentScript` (gli agenti NavMesh sono esclusi).
* **Primo campione:** `lastTimer` parte da `0`, quindi la prima velocità è divisa per `Time.time` dall'avvio della scena e risulta sottostimata.
* **Scrittura solo in test:** con `testing` falso le liste vengono svuotate senza scrivere nulla.
* **Cartella non creata qui:** `StreamWriter` fallisce se `LogTraining/<runID>/Ambienti/` non esiste; presumibilmente la crea `CurriculumHandler` (non visto).
* **Fuori dalla pipeline di `StatsWriter`:** non scrive `PedPyStats.txt` né metriche per zona; l'elaborazione di questo file non è nel codice visto.

---

### Punti non verificati
* `ConfigLoader.cs`: chi imposta `configNumber`, `campione`, `posObiettivo` e i raggi (qui solo dalla tesi, Sez. 4.2).
* Ordine di esecuzione tra `PedPySceneExporter` (esporta in `Start()`) e `ConfigLoader` (applica i raggi della configurazione): se i raggi vengono applicati dopo, `SceneBlueprint.json` contiene quelli di default della scena.
* Come `WarningZoneTrigger` sposta il centro della WZ (Transform o `SphereCollider.center`): l'esportatore legge solo la posizione del Transform.
* `fill_excel.py`, `master_run.py` e notebook di analisi: descritti solo dalla tesi (Sez. 4.2, 4.3 e 4.5).
* `ArtifactNavigationHandler.cs` e `ArtifactInteractionBehavior.cs`: istante di rilascio della prenotazione e uso di `interactionDelay` nel calcolo di `tempoTZ`.
* Script che scrive la traiettoria dell'agente NavMesh nella scena del fast-food e se `PythonAgent` fa parte di quella pipeline.
* Se l'azzeramento dei dati al rientro nella WZ (sezione 5) avviene davvero nelle simulazioni.
