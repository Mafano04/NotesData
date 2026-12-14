import itertools
import json
from pathlib import Path

# "path_ex" non esiste è per non generare errori
PATH_INPUT= {"path_ex"}

testEnv = json.loads(PATH_INPUT)


# sono anche queste provvisorie, gestisci con la prof.ssa
variants = [
    {"navigation": "ML", "body": "Capsule", "sociality": "NotSocial"},
    {"navigation": "NavMesh", "body": "Capsule", "sociality": "NotSocial"},
    {"navigation": "NavMesh", "body": "Animation", "sociality": "Social"},
]

out_dir = Path("runs") / testEnv["id"]
out_dir.mkdir(parents=True, exist_ok=True)

agentNumber = testEnv["factors"]["n_agent"]
artifactNumber = testEnv["factors"]["n_artifact"]
reps = range(1, testEnv["repetitions"] + 1)

combos = itertools.product(
    agentNumber,
    artifactNumber,
    reps,
    variants,
)

for idx, (nag, nart, rep, var) in enumerate(combos, start=1):
    cfg = {
        "configNumber": idx,
        "runId": f"{testEnv['id']}_{idx:04d}",
        "testId": testEnv["id"],
        "sceneName": testEnv["scene"],
        "repetition": rep,
        **var,
        "n_agent": nag,
        "n_artifact": nart,
    }

    out_file = out_dir / f"{cfg['runId']}.json"
    out_file.write_text(json.dumps(cfg, indent=2), encoding="utf-8")