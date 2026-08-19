import main
from kaggle_environments import make

log=[]
def traced(obs):
    a=main.agent(obs)
    me=obs["farms"][obs["player"]]
    ig=[iv.get("GOOSE",0) for iv in obs["private"]["inventories"]]
    sg=obs["private"]["shed"].get("GOOSE",0)
    farmer=a.get("farmer")
    hands=a.get("hands",[])
    if farmer and farmer[0] in ("PICKUP","PLACE") or any(h and h[0] in ("PICKUP","PLACE") for h in hands):
        log.append((obs.get("step",0),obs.get("day",0), farmer, [h for h in hands if h and (h[0]=='PICKUP' or h[0]=='PLACE')] ))
    if obs.get("step",0)==400:
        print("at 400: shed=",sg,"invs=",ig)
    return a

env=make("kaggriculture",configuration={"episodeSteps":400,"seed":1},debug=False)
env.run([traced,"starter"])
for r in log[:80]:
    print(r)
