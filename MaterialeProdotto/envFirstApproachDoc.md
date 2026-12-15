# Note e Linee Guida sui Test del Tutorial

## 1. Stato Generale dei Test
Le funzionalità principali del tutorial risultano operative, con alcuni aspetti specifici da correggere o approfondire:
- **Waypoint movement (1 agente) verso Token Machine:** 
- **Waypoint movement (1 agente) verso InfoPoint e poi Cinema:** funzionante.
- **Test con 2 agenti verso la Token Machine** funzionante, nessun problema di sovrapposizione riscontrato, mutua esclusione rispettata.
- **Test con 2 agenti verso la InfoPoint e poi Cinema** funzionante, nessun problema di sovrapposizione riscontrato.
- **Test con 2 agenti con piani diversi (i due visti prima)** funzionante, nessun problema di sovrapposizione riscontrato.
- **Ripetizione con Agenti Animati** funzionante, animazioni coerenti con gli stati degli agenti
- **Topological movement con JaCaMo:** non funzionante, genera un errore JaCaMo.

---

## 2. Linee Guida Operative

### Gestione Collisione con l'Utente
- **Verifica del Collider:** controllare che l'oggetto che rappresenta l'utente nella scena disponga di un componente collider coerente con la sua forma e il tipo di movimento previsto.

### Risoluzione Errore JaCaMo nel Topological Movement
- **Analisi del log:** raccogliere e leggere il messaggio di errore completo prodotto da JaCaMo durante l'esecuzione del topological movement per individuare l'ambito esatto del problema (credenze, piani, percezioni o riferimenti alla mappa).

---

## 3. Riepilogo per il Prossimo Ciclo di Verifica
1. Aggiungere o verificare il collider sull'utente e ritestare il passaggio degli agenti attorno a esso.
