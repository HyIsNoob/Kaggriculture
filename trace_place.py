import main
from kaggle_environments import make

log=[]
def traced(obs):
    a=main.agent(obs)
    me=obs["farms"][obs["player"]]
    ncoop=sum(1 for row in me["tiles"] for t in row if isinstance(t,dict) and t.get("kind")=="COOP" and "animal" not in t)
    nanim=sum(1 for row in me["tiles"] for t in row if isinstance(t,dict) and "animal" in t)
    if obs.get("step",0)>=13*24:
        log.append((obs.get("step",0),a.get("farmer"),a.get("hands",[])[:4],ncoop,nanim,obs["private"]["shed"].get("GOOSE",0)))
    return a

env=make("kaggriculture",configuration={"episodeSteps":720,"seed":1},debug=False)
env.run([traced,"starter"])
for r in log[::3]:
    print(*r)
