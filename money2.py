import main
from kaggle_environments import make
from kaggle_environments.envs.kaggriculture import kaggriculture as kg

env=make("kaggriculture",configuration={"episodeSteps":720,"seed":1},debug=False)
env.run(["main.py","starter"])
for i in range(0,len(env.steps),24):
    out = kg.renderer(env.steps[i], env)
    # just first player line
    for line in out.splitlines():
        if line.startswith("Player 0"):
            print(f"step {i:3d}", line[:160])
