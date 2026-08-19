import main
from kaggle_environments import make

recs=[]
def traced(obs):
    me=obs["farms"][obs["player"]]
    ncoop=sum(1 for row in me["tiles"] for t in row if isinstance(t,dict) and t.get("kind")=="COOP" and "animal" not in t)
    nanim=sum(1 for row in me["tiles"] for t in row if isinstance(t,dict) and "animal" in t)
    recs.append((obs.get("day",0),me["money"],ncoop,nanim,obs["private"]["shed"].get("GOOSE",0),me.get("hires_today",0)))
    return main.agent(obs)

env=make("kaggriculture",configuration={"episodeSteps":720,"seed":1},debug=False)
env.run([traced,"starter"])
for i,r in enumerate(recs[::24]):
    print(*r)
