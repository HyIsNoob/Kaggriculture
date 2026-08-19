import main
from kaggle_environments import make

log = []
def traced(obs):
    a = main.agent(obs)
    log.append((obs.get("step",0), obs.get("day",0), obs.get("hour",0), a))
    return a

env = make("kaggriculture", configuration={"episodeSteps": 30, "seed": 1}, debug=False)
env.run([traced, "starter"])
for s, d, h, a in log[:15]:
    print(s, d, h, a)
