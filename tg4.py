import main
from kaggle_environments import make

log=[]
def traced(obs):
    a=main.agent(obs)
    me=obs["farms"][obs["player"]]
    sg=obs["private"]["shed"].get("GOOSE",0)
    ig=sum(iv.get("GOOSE",0) for iv in obs["private"]["inventories"])
    nanim=sum(1 for row in me["tiles"] for t in row if isinstance(t,dict) and "animal" in t)
    s=obs.get("step",0)
    if 340<=s<=400:
        log.append((s,me["farmer"],me["hands"],sg,ig,nanim,a["farmer"],[h for h in a["hands"] if h and h[0] in ("PICKUP","PLACE","PASS")]))
    return a

env=make("kaggriculture",configuration={"episodeSteps":420,"seed":1},debug=False)
env.run([traced,"starter"])
for r in log:
    print(r)
