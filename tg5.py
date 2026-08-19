import main
from kaggle_environments import make
def traced(obs): return main.agent(obs)
env=make("kaggriculture",configuration={"episodeSteps":380,"seed":1},debug=False)
env.run([traced,"starter"])
