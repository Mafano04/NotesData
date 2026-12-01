# Ipotesi per la fase di testing 

## Pipeline

**Pipeline ideale** → Geremy
**Struttura Ideale** → Tosato
**Scenario** → Centro Commerciale

**Approssimazione di questa:**

1. **Preparazione** → avvio di JaCaMo (e Unity tramite file "segnale")
2. **Esecuzione** → prendo i dati tramite una strategia adeguata e li scrivo su file appositi
3. **Rappresentazione** → leggo i dati dai file e il tutto viene mostrato in maniera efficace



## Design del test

- **Fully Crossed Factorial**
- **Numero di ripetizioni** per combinazione da valutare

### Parametri utili

`n_agent` × `type_agents` × `type_nav`
> I tipi sono da considerare come classi non indivisibili (es. type_agents=D può essere una combinazione di agenti differenti)

## Test utili

Ipotesi percorribili:

- `end_cause` - che finisce in diversi fields (es. timeout, task_ended, crash, ...)
- `hardware_use` - comprende metriche come utilizzo di RAM, CPU e simili, viene spezzato in più test
- `distance` - distanza percorsa
- `time` - tempo utilizzato
- `completed_task` - task completate
- `agent_done` - agenti che hanno completato le task

## Prossimi step: 

1. Creazione di files pertinenti con i parametri di test o modifica degli esistenti (da fare su più aspetti nel tempo)
2. Modifica della struttura (base Tosato) in modo che si adatti ai dati
3. Modifica di files in modo che restituiscano dati utili (vedi soprattutto StatsWriter.cs, RLagentPlanning.cs, PythonAgent.cs)
4. Scelta di rappresentazioni efficaci
5. Comprendere come strutturare i file che ospitano i dati (Excel, txt o CSV)

> non toccherei tutta la parte di pedpy che mi sembra già corretta, magari aggiungo solo qualche metrica e non valuto WZ e TZ ma per quanto riguarda la struttura va bene così.