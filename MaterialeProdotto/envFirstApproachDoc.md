# Note e Linee Guida sui Test del Tutorial

## 1. Stato Generale dei Test
Le funzionalità principali del tutorial risultano operative, con alcuni aspetti specifici da correggere o approfondire:
- **Waypoint movement (1 agente) verso Token Machine:** 
- **Waypoint movement (1 agente) verso InfoPoint e poi Cinema:** funzionante.
- **Test con 2 agenti verso la Token Machine** funzionante, nessun problema di sovrapposizione riscontrato, mutua esclusione rispettata.
- **Test con 2 agenti verso la InfoPoint e poi Cinema:** funzionante, nessun problema di sovrapposizione riscontrato.
- **Test con 2 agenti con piani diversi (i due visti prima):** funzionante, nessun problema di sovrapposizione riscontrato.
- **Ripetizione con Agenti Animati:** funzionante, animazioni coerenti con gli stati degli agenti
- **Topological movement con JaCaMo:** non funzionante, genera un errore JaCaMo.
  > [esplo2] [vesna] go_to Target<no-value> blocked. at=[] env_manager=[] graphReady=[] current_room=[] ...

---

## 2. Gestione Collisione con l'Utente
- **Verifica del Collider:** controllare che l'oggetto che rappresenta l'utente nella scena disponga di un componente collider coerente con la sua forma e il tipo di movimento previsto.

