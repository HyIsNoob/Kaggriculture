import sys
from kaggle_environments import make

OPPONENTS = ["starter", "random", "pass"]

def run(opp="starter", steps=720, seed=None):
    cfg = {"episodeSteps": steps}
    if seed is not None:
        cfg["seed"] = seed
    env = make("kaggriculture", configuration=cfg, debug=False)
    env.run([sys.argv[1] if len(sys.argv) > 1 else "main.py", opp])
    final = env.steps[-1]
    ours = None
    theirs = None
    for i, s in enumerate(final):
        if i == 0:
            ours = s.reward
        else:
            theirs = s.reward
    return ours, theirs

if __name__ == "__main__":
    opp = sys.argv[2] if len(sys.argv) > 2 else "starter"
    ours, theirs = run(opp)
    print(f"vs {opp}: ours={ours:.0f}  theirs={theirs:.0f}  diff={ours-theirs:+.0f}")
