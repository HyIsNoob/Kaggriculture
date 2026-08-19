import main
from kaggle_environments import make

lines=[]
def traced(obs):
    s=obs.get("step",0)
    me=obs["farms"][obs["player"]]
    anims=[t for row in me["tiles"] for t in row if isinstance(t,dict) and "animal" in t]
    if s%24==0:
        lines.append((obs.get("day"), len(anims), sum(1 for t in anims if t.get("fed_today")), sum(t.get("yield_units",0) for t in anims), sum(1 for t in anims if t.get("fertilizer_available"))))
    return main.agent(obs)

env=make("kaggriculture",configuration={"episodeSteps":720,"seed":1},debug=False)
env.run([traced,"starter"])
open("feed.out","w").write("\n".join(str(l) for l in lines))
