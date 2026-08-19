import json, main
obs = json.load(open("obs_360.json"))
a = main.agent(obs)
goals = json.loads(json.dumps(main._S["goals"]))
for i, g in goals.items():
    print("unit", i, "goal", g)
