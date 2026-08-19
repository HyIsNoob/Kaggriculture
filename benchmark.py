import sys
import subprocess
import json

AGENT = "main.py"
OPPONENTS = ["starter", "random"]
SEEDS = [1, 2, 3, 4, 5, 6]

if __name__ == "__main__":
    for opp in OPPONENTS:
        results = []
        for seed in SEEDS:
            code = f"""
from kaggle_environments import make
env = make("kaggriculture", configuration={{"episodeSteps": 720, "seed": {seed}}}, debug=False)
env.run(["{AGENT}", "{opp}"])
f = env.steps[-1]
print(int(f[0].reward), int(f[1].reward))
"""
            out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=600)
            line = out.stdout.strip().splitlines()[-1] if out.stdout.strip() else "0 0"
            a, b = map(int, line.split())
            results.append((a, b))
        wins = sum(1 for a, b in results if a > b)
        avg = sum(a for a, _ in results) / len(results)
        avgopp = sum(b for _, b in results) / len(results)
        print(f"vs {opp}: avg_us={avg:.0f} avg_them={avgopp:.0f} wins={wins}/{len(results)} seeds={[a for a, _ in results]}")
