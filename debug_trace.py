import traceback
import main
from kaggle_environments import make
from kaggle_environments.envs.kaggriculture import kaggriculture as kg

errseen = []
def traced(obs):
    try:
        return main.agent(obs)
    except Exception:
        errseen.append(traceback.format_exc())
        raise

env = make("kaggriculture", configuration={"episodeSteps": 60, "seed": 1}, debug=False)
try:
    env.run([traced, "starter"])
except Exception as e:
    print("EPISODE FAILED")
    if errseen:
        print(errseen[-1])
    else:
        print(traceback.format_exc())
if not errseen:
    print("no agent exceptions; final:")
    print(kg.renderer(env.steps[-1], env)[:800])
