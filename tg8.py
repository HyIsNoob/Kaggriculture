import json, main
from kaggle_environments import make

def traced(obs):
    a = main.agent(obs)
    s = obs.get("step", 0)
    if 313 <= s <= 336:
        print(s, "igs=", main._S["igs"], "ops=", a["farmer"], a["hands"])
    return a

env = make("kaggriculture", configuration={"episodeSteps": 380, "seed": 1}, debug=False)
env.run([traced, "starter"])
