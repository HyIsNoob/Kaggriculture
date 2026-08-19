import main, json
from kaggle_environments import make

snap = {}
def traced(obs):
    snap["last"] = {
        "step": obs.get("step"),
        "player": obs["player"],
        "day": obs.get("day"),
        "hour": obs.get("hour"),
        "farms": json.loads(json.dumps(obs["farms"]), object_hook=lambda d: d),
        "private": json.loads(json.dumps(obs["private"])),
        "market": json.loads(json.dumps(obs["market"])),
    }
    return main.agent(obs)

env = make("kaggriculture", configuration={"episodeSteps": 320, "seed": 1}, debug=False)
env.run([traced, "starter"])
json.dump(snap["last"], open("obs_313.json", "w"))
a = main.agent(snap["last"])
print("farmer:", a["farmer"])
print("hands:", a["hands"])
print("market:", a["market"])
