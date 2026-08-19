# v4: goose-tilled crops in northern strip; wheat planted after geese settlement
# Test: python test_local.py v4.py starter

ANIMALS = {"GOOSE": {"cost": 300, "structure": "COOP"}}
CROPS = {
    "WHEAT":  {"seed": 10, "maxday": 4},
    "CARROT": {"seed": 20, "maxday": 3},
    "MELON":  {"seed": 80, "maxday": 10},
}
SELLABLE = ["MELON", "EGG", "CARROT", "WHEAT", "FERTILIZER"]
SHED = (4, 4)
GOOSE_TILES = [(x, y) for y in (0, 1) for x in range(4)]  # 8 goose plots in north


def fib(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def step_toward(cur, tgt):
    dx, dy = tgt[0] - cur[0], tgt[1] - cur[1]
    if dx == 0 and dy == 0:
        return None
    if abs(dx) >= abs(dy):
        return ["EAST"] if dx > 0 else ["WEST"]
    return ["SOUTH"] if dy > 0 else ["NORTH"]


def agent(obs):
    try:
        player = obs["player"]
        day = obs.get("day", 0)
        hour = obs.get("hour", 0)
        farm = obs["farms"][player]
        priv = obs["private"]
        prices = obs["market"].get("prices", {})
        board = farm["tiles"]
        bs = len(board)
        seeds = priv.get("seeds", {})
        shed = priv.get("shed", {})
        invs = priv.get("inventories", [{}])
        hands = list(farm.get("hands", []))
        units = [tuple(farm["farmer"])] + [tuple(h) for h in hands]
        money = farm["money"]
        unl = farm.get("unlocked_quadrants", ["NW"])
        endgame = day >= 27

        # scan
        plant_tiles = []
        animal_tiles = []
        empty_tiles = []
        struct_empty = []
        weeds = []
        inv_wheat = 0
        goose_unplaced = shed.get("GOOSE", 0)
        for iv in invs:
            inv_wheat += iv.get("WHEAT", 0)
            goose_unplaced += iv.get("GOOSE", 0)
        for y in range(bs):
            for x in range(bs):
                t = board[y][x]
                if t == "LOCKED":
                    continue
                if t is None:
                    empty_tiles.append((x, y))
                    continue
                if not isinstance(t, dict):
                    continue
                k = t.get("kind")
                if k == "PLANT":
                    plant_tiles.append((x, y, t))
                elif "animal" in t:
                    animal_tiles.append((x, y, t))
                elif k == "WEED":
                    weeds.append((x, y))
                elif k in ("COOP", "PASTURE"):
                    struct_empty.append((x, y, k))
        n_geese = sum(1 for _, _, t in animal_tiles if t["animal"] == "GOOSE")
        coop_free = sum(1 for _, _, k in struct_empty if k == "COOP")

        # ---- market ----
        m = []
        for g in SELLABLE:
            if shed.get(g, 0) > 0:
                m.append(["SELL", g, shed[g]])
        if not endgame:
            hires = farm.get("hires_today", 0)
            target = 4
            while hires < target and money > fib(hires) + 40:
                m.append(["HIRE"])
                money -= fib(hires)
                hires += 1
            # geese buying: 2/day until 10 placed
            goose_target = min(10, max(2, day * 2))
            if n_geese + goose_unplaced < goose_target and money > 700:
                m.append(["BUY_ANIMAL", "GOOSE", 1])
            # wheat seeds for field
            if day < 26:
                low_seed = seeds.get("WHEAT", 0) < 12
                if low_seed and money > 400:
                    m.append(["BUY_SEED", "WHEAT", 12])
                elif seeds.get("CARROT", 0) < 12 and money > 600 and day < 9:
                    m.append(["BUY_SEED", "CARROT", 12])
            # wheat feed top-up
            if n_geese > 0 and (shed.get("WHEAT", 0) + inv_wheat) < n_geese * 2 and money > 400:
                m.append(["BUY_PRODUCT", "WHEAT", 8])
            # land: NE to fit geese
            if (("NE" not in unl and "SW" not in unl) and n_geese < 4 and money > 1400):
                m.append(["BUY_LAND"])
        m = m[:10]

        # ---- tasks ----
        tasks = []
        now_plant_budget = dict(seeds)

        # crops: water > harvest > plant pref
        for x, y, t in plant_tiles:
            if not t.get("watered_today"):
                tasks.append((0, x, y, "WATER"))
            age = day - t["planted_day"]
            if age >= CROPS[t["crop"]]["maxday"]:
                tasks.append((1, x, y, "HARVEST_CROP"))
        # animals: feed > harvest > fertilize
        for x, y, t in animal_tiles:
            if not t.get("fed_today"):
                tasks.append((0, x, y, "FEED"))
            if t.get("yield_units", 0) >= 2:
                tasks.append((2, x, y, "HARVEST_ANIMAL"))
        # place waiting geese in empty coops
        if goose_unplaced > 0:
            for x, y, k in struct_empty:
                if k == "COOP":
                    tasks.append((3, x, y, "PLACE_GOOSE"))

        # plant tasks: pick crop per empty tile
        def pick_crop(x, y):
            # keep goose strip clear
            if (x, y) in GOOSE_TILES:
                return None
            if endgame:
                return None
            if now_plant_budget.get("WHEAT", 0) >= 1:
                return "WHEAT"
            if now_plant_budget.get("CARROT", 0) >= 1:
                return "CARROT"
            return None

        for x, y in empty_tiles:
            c = pick_crop(x, y)
            if c:
                now_plant_budget[c] -= 1
                tasks.append((4, x, y, "PLANT", c))
                continue
            # build coops until we have enough for geese target
            if not endgame and (x, y) in GOOSE_TILES and coop_free + n_geese < 12:
                tasks.append((5, x, y, "BUILD_COOP"))
                coop_free += 1

        if not endgame:
            for x, y in weeds:
                tasks.append((6, x, y, "DIG"))

        # order tasks: sort by score, then stable by row-major
        tasks.sort(key=lambda tr: (tr[0], tr[2], tr[1]))

        # ---- fair assignment: round-robin of sorted tasks across units ----
        n_units = len(units)
        assignments = [[] for _ in units]
        for i, tr in enumerate(tasks):
            assignments[i % n_units].append(tr)

        ops = []
        for idx, pos in enumerate(units):
            local = assignments[idx]
            # within one unit, sort its tasks by distance (nearest first) for sane walking
            local.sort(key=lambda tr: abs(pos[0] - tr[1]) + abs(pos[1] - tr[2]))
            uinv = invs[idx] if idx < len(invs) else {}
            act = ["PASS"]
            if local:
                tr = local[0]
                _, tx, ty = tr[0], tr[1], tr[2]
                if pos != (tx, ty):
                    act = step_toward(pos, (tx, ty)) or ["PASS"]
                    ops.append(act)
                    continue
                tag = tr[3]
                if tag == "WATER":
                    act = ["WATER"]
                elif tag == "FEED":
                    if uinv.get("WHEAT", 0) > 0:
                        act = ["FEED"]
                    else:
                        # go fetch wheat at shed
                        act = (step_toward(pos, SHED) or ["PASS"]) if pos != SHED else ["PICKUP", "WHEAT", 8]
                elif tag in ("HARVEST_CROP", "HARVEST_ANIMAL"):
                    act = ["HARVEST"]
                elif tag == "PLACE_GOOSE":
                    if uinv.get("GOOSE", 0) > 0:
                        act = ["PLACE", "GOOSE", 1]
                    else:
                        act = (step_toward(pos, SHED) or ["PASS"]) if pos != SHED else ["PICKUP", "GOOSE", 1]
                elif tag == "PLANT":
                    crop = tr[4] if len(tr) > 4 else None
                    act = ["PLANT", crop] if crop else ["PASS"]
                elif tag == "BUILD_COOP":
                    act = ["BUILD_COOP"]
                elif tag == "DIG":
                    act = ["DIG"]
            else:
                if n_geese > 0 and inv_wheat == 0 and shed.get("WHEAT", 0) > 0 and not endgame:
                    act = (step_toward(pos, SHED) or ["PASS"]) if pos != SHED else ["PICKUP", "WHEAT", 8]
            ops.append(act)

        return {"farmer": ops[0] if ops else ["PASS"],
                "hands": ops[1:1 + len(hands)], "market": m}
    except Exception:
        return {"farmer": ["PASS"], "hands": [], "market": []}
