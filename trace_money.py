import main
from kaggle_environments import make

recs=[]
def traced(obs):
    me=obs["farms"][obs["player"]]
    sh=obs["private"]["shed"]
    nanim=sum(1 for row in me["tiles"] for t in row if isinstance(t,dict) and "animal" in t)
    nplant=sum(1 for row in me["tiles"] for t in row if isinstance(t,dict) and t.get("kind")=="PLANT")
    nweed=sum(1 for row in me["tiles"] for t in row if isinstance(t,dict) and t.get("kind")=="WEED")
    recs.append((obs.get("step",0),obs.get("day",0),me["money"],nanim,nplant,nweed,sh.get("GOOSE",0),sh.get("FERTILIZER",0),sh.get("EGG",0),sh.get("MELON",0)))
    return main.agent(obs)

env=make("kaggriculture",configuration={"episodeSteps":720,"seed":1},debug=False)
env.run([traced,"starter"])
print("step day money geesePlanted plants weeds shedGoose fert egg melon")
for r in recs[::24]:
    print(*r)
