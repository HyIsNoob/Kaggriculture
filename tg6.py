import json, main
snap = {}
def traced(obs):
    a = main.agent(obs)
    snap["last"] = {
        "step": obs.get("step"),
        "day": obs.get("day"),
        "hour": obs.get("hour"),
        "player": obs["player"],
        "farms": json.loads(json.dumps(obs["farms"])),
        "private": json.loads(json.dumps(obs["private"])),
        "market": json.loads(json.dumps(obs["market"])),
    }
    return a
from kaggle_environments import make
env = make("kaggriculture", configuration={"episodeSteps": 365, "seed": 1}, debug=False)
env.run([traced, "starter"])
open("obs_360.json","w").write(json.dumps(snap["last"]))
a = main.agent(snap["last"])
print("farmer:", a["farmer"])
print("hands:", a["hands"])
