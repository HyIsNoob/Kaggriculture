from kaggle_environments import make
from kaggle_environments.envs.kaggriculture import kaggriculture as kg
env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": 1}, debug=False)
env.run(["main.py", "starter"])
for i in (0, 5, 10, 20, 40, 72):
    print(kg.renderer(env.steps[i], env)[:900])
    print("="*30)
# also print actions taken steps 0-5
for i in range(6):
    a = env.steps[i][0].action
    print(i, a)
