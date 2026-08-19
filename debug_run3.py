from kaggle_environments import make
import main
from kaggle_environments.envs.kaggriculture import kaggriculture as kg

wrap_actions = []
def wrapped(obs):
    a = main.agent(obs)
    wrap_actions.append((obs.get("step",0), {"farmer": a.get("farmer"), "hands": a.get("hands"), "market": a.get("market")}))
    return a

env = make("kaggriculture", configuration={"episodeSteps": 100, "seed": 1}, debug=False)
env.run([wrapped, "starter"])
for i in range(0, 100, 12):
    print(kg.renderer(env.steps[i], env)[:700])
    print("acts near", wrap_actions[i][1] if i < len(wrap_actions) else None)
    print("="*20)
