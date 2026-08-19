import traceback, main
from kaggle_environments import make
errs=[]
def traced(obs):
    try:
        return main.agent(obs)
    except Exception:
        errs.append(traceback.format_exc())
        raise
env=make("kaggriculture",configuration={"episodeSteps":50,"seed":1},debug=False)
try:
    env.run([traced,"starter"])
    print("OK no exception")
except Exception:
    print(errs[-1] if errs else "framework error")
