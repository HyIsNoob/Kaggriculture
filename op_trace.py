import main
from kaggle_environments import make

cnt={}
def traced(obs):
    a=main.agent(obs)
    for op in [a["farmer"]]+a["hands"]:
        if op and isinstance(op,list) and op:
            cnt[op[0]] = cnt.get(op[0],0)+1
    if obs.get("step",0)%24==0:
        print("day",obs.get("day"),"shed fert",obs["private"]["shed"].get("FERTILIZER",0),"wheat",obs["private"]["shed"].get("WHEAT",0),"eggs",obs["private"]["shed"].get("EGG",0),"melons",obs["private"]["shed"].get("MELON",0))
    return a
env=make("kaggriculture",configuration={"episodeSteps":720,"seed":1},debug=False)
env.run([traced,"starter"])
print(sorted(cnt.items(), key=lambda kv:-kv[1]))
