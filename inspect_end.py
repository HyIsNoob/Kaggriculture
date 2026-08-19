import subprocess, sys, json
code = '''
from kaggle_environments import make
import json
env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": 1}, debug=False)
env.run(["main.py", "starter"])
last = env.steps[-1]
obs = json.loads(last[0].json) if False else None
# just get rendered output
from kaggle_environments.envs.kaggriculture import kaggriculture as kg
print(kg.renderer(env.steps[-1], env))
'''
out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=600)
print(out.stdout[-3000:])
