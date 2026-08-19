import main
from kaggle_environments import make

log=[]
def traced(obs):
    a=main.agent(obs)
    me=obs["farms"][obs["player"]]
    ncoop=sum(1 for row in me["tiles"] for t in row if isinstance(t,dict) and t.get("kind")=="COOP" and "animal" not in t)
    nanim=sum(1 for row in me["tiles"] for t in row if isinstance(t,dict) and "animal" in t)
    sg=obs["private"]["shed"].get("GOOSE",0)
    ig=sum(iv.get("GOOSE",0) for iv in obs["private"]["inventories"])
    if sg+ig+nanim>0:
        log.append((obs.get("step",0),obs.get("day",0),sg,ig,nanim,ncoop,a.get("farmer"),[h for h in a.get("hands",[]) if "GOOSE" in str(h) or "PICKUP" in str(h) or "PLACE" in str(h)][:3]))
    return a

env=make("kaggriculture",configuration={"episodeSteps":400,"seed":1},debug=False)
env.run([traced,"starter"])
prev_sg=-1
for r in log:
    if r[2]!=prev_sg or r[3]>0 or r[4]>0:
        print(r)
        prev_sg=r[2]
