# Commento della Review

## Punti che la tesi può coprire:

La review è composta da 7 punti, non tutti sono però attinenti al percorso di tesi. Quelli che si possono integrare sono: 

### 1. The main limitation is the lack of a proper experimental evaluation. The paper mainly demonstrates feasibility through example scenarios, but does not provide quantitative results for performance, scalability, latency, or behavioral realism.

Questa parte è coperta dai test prestazionali (soprattuto per quanto riguarda il field Scalability), la scelta delle metriche sarà cruciale ma l'impostazione e la strada su cui si sta lavorando è quella corretta

### 2. Since the paper emphasizes "behaviorally realistic" virtual humans, the authors should provide some objective or user-based evaluation showing that the generated behaviors are actually perceived as more realistic than conventional scripted avatars.

Ciò è invece il punto per cui si impegnano i test più empirici, o visivi, verranno documentati con immagini e descrizioni.

### 5. No experiments are provided to quantify how the communication overhead changes as the number of agents increases.

Non coperto nella sua essenza ma vengono valutati test "laterali" che riguardano la rappresentazione della comunicazione tra agenti (tramite Unity Canvas), il tutto è parte dei test visivi.

### 7. The examples are useful for illustrating the framework, but they are relatively small and controlled scenarios.

Anche questo parzialmente coperto, il tutto sarà testato con un numero variabile di agenti (anche se non eccessivamente alto). Tuttavia è da considerare che non viene fornita una dimensione oltre la quale lo scenario divene meno controllato e questo è considerabile realistico e non piccolo
