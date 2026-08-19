from kaggle_environments import make
env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": 1}, debug=False)
env.run(["main.py", "starter"])
import json
eps = env.steps
# print renderer every 24 steps
for s in eps[::48]:
    print(env.render(mode=None) if False else "")
# simpler: use the module renderer manually
from kaggle_environments.envs.kaggriculture import kaggriculture as kg
for i in range(0, len(eps), 96):
    try:
        txt = kg.renderer(eps[i], env)
        print(txt[:1500])
        print("="*40)
    except Exception as e:
        print("render fail", e)
