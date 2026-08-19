from kaggle_environments import make
for seed in [10,11]:
    env=make("kaggriculture",configuration={"episodeSteps":720,"seed":seed},debug=False)
    env.run(["main.py","main.py"])
    f=env.steps[-1]
    print("selfplay seed",seed,(f[0].reward,f[1].reward),[s.status for s in f])
