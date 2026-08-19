# Kaggriculture agent v10: melon wave + goose empire + wheat/carrot rotation
CROPS = {
    "WHEAT": {"seed": 10, "maxday": 4},
    "CARROT": {"seed": 20, "maxday": 3},
    "MELON": {"seed": 80, "maxday": 10},
}
GOOSE_TILES = set([(x, 0) for x in range(6)] + [(x, 1) for x in range(6)])
MELON_TILES = set([(x, y) for y in range(4) for x in range(5, 10)])
KEEP_CLEAR = {(4, 4), (5, 4), (4, 5), (5, 5)}
SHED_ADJ = {(4, 4), (5, 4), (4, 5), (5, 5)}
SHED = (4, 4)
GOOSE_TARGET = 12
_S = {"goals": {}}


def step_toward(cur, tgt):
    dx, dy = tgt[0] - cur[0], tgt[1] - cur[1]
    if dx == 0 and dy == 0:
        return None
    if abs(dx) >= abs(dy):
        return ["EAST"] if dx > 0 else ["WEST"]
    return ["SOUTH"] if dy > 0 else ["NORTH"]


def fib(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def agent(obs):
    try:
        if obs.get("step", 0) == 0:
            _S["goals"] = {}
        player = obs["player"]
        day = obs.get("day", 0)
        hour = obs.get("hour", 0)
        farm = obs["farms"][player]
        priv = obs["private"]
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

        plant_tiles, animal_tiles, struct_empty, weeds, empties = [], [], [], [], []
        inv_items = {}
        goose_unplaced = shed.get("GOOSE", 0)
        for iv in invs:
            for k, v in iv.items():
                inv_items[k] = inv_items.get(k, 0) + v
            goose_unplaced += iv.get("GOOSE", 0)
        for y in range(bs):
            row = board[y]
            for x in range(bs):
                t = row[x]
                if t == "LOCKED":
                    continue
                if t is None:
                    empties.append((x, y))
                elif isinstance(t, dict):
                    k = t.get("kind")
                    if k == "PLANT":
                        plant_tiles.append((x, y, t))
                    elif k == "WEED":
                        weeds.append((x, y))
                    elif k in ("COOP", "PASTURE"):
                        if "animal" not in t:
                            struct_empty.append((x, y, k))
                        else:
                            animal_tiles.append((x, y, t))

        n_geese = len(animal_tiles)
        coop_free = sum(1 for _, _, k in struct_empty if k == "COOP")
        shed_wheat = shed.get("WHEAT", 0)
        inv_wheat = inv_items.get("WHEAT", 0)
        wheat_stored = shed_wheat + inv_wheat
        unfed = sum(1 for _, _, t in animal_tiles if not t.get("fed_today"))

        # ---------------- market ----------------
        m = []
        for good in ("FERTILIZER", "EGG", "MELON", "WOOL", "MILK", "TOMATO", "STRAWBERRY"):
            if shed.get(good, 0):
                m.append(["SELL", good, shed[good]])
        if shed.get("CARROT", 0):
            m.append(["SELL", "CARROT", shed["CARROT"]])
        if shed.get("WHEAT", 0):
            if endgame:
                m.append(["SELL", "WHEAT", shed["WHEAT"]])
            elif shed_wheat > max(n_geese * 3, unfed) + 10:
                m.append(["SELL", "WHEAT", shed_wheat - (n_geese * 2 + 4)])

        if not endgame:
            hires = farm.get("hires_today", 0)
            target = 1 if day == 0 else (3 if day == 1 else (5 if day <= 3 else 8))
            while hires < target and money > fib(hires) + 30:
                m.append(["HIRE"])
                money -= fib(hires)
                hires += 1

            nland = len(unl) - 1
            if nland == 0 and money > 1150:
                m.append(["BUY_LAND"])
            elif nland == 1 and "SW" not in unl and day >= 8 and money > 3500:
                m.append(["BUY_LAND"])
            elif nland == 1 and "SE" not in unl and day >= 16 and money > 6500:
                m.append(["BUY_LAND"])

            to_buy = 10 - len(m)

            if to_buy > 0 and day <= 2 and seeds.get("MELON", 0) < 15 and money > 800 and "NE" in unl:
                q = min(15 - seeds["MELON"], 15)
                m.append(["BUY_SEED", "MELON", q])
                money -= q * CROPS["MELON"]["seed"]
                to_buy -= 1
            if to_buy > 0 and day <= 5 and seeds.get("CARROT", 0) < 8 and money > 250:
                q = 8 - seeds["CARROT"]
                m.append(["BUY_SEED", "CARROT", q])
                money -= q * CROPS["CARROT"]["seed"]
                to_buy -= 1

            if to_buy > 0 and 12 <= day <= 22 and goose_unplaced + n_geese < GOOSE_TARGET and coop_free + goose_unplaced < GOOSE_TARGET and money > 520:
                m.append(["BUY_ANIMAL", "GOOSE", 1])
                money -= 300
                to_buy -= 1
                if to_buy > 0 and goose_unplaced + n_geese + 1 < GOOSE_TARGET and money > 850:
                    m.append(["BUY_ANIMAL", "GOOSE", 1])
                    money -= 300
                    to_buy -= 1

            if to_buy > 0 and n_geese + goose_unplaced > 0 and wheat_stored < (n_geese + goose_unplaced) * 3 and money > 320:
                q = min(12, (n_geese + goose_unplaced) * 3 - wheat_stored)
                m.append(["BUY_PRODUCT", "WHEAT", q])
                to_buy -= 1

            if to_buy > 0 and day <= 25 and seeds.get("WHEAT", 0) < 12 and money > 200:
                q = 12 - seeds["WHEAT"]
                m.append(["BUY_SEED", "WHEAT", q])
                money -= q * CROPS["WHEAT"]["seed"]
                to_buy -= 1

        m = m[:10]

        # ---------------- tasks ----------------
        tasks = []
        now = {c: seeds.get(c, 0) for c in CROPS}

        for x, y, t in plant_tiles:
            age = day - t["planted_day"]
            crop = t["crop"]
            if age >= CROPS[crop]["maxday"] or (crop == "MELON" and age >= 10):
                tasks.append((0, x, y, "HARVEST", "P"))
            elif not t.get("watered_today"):
                tasks.append((1, x, y, "WATER"))
        for x, y, t in animal_tiles:
            if not t.get("fed_today"):
                tasks.append((2, x, y, "FEED"))
            if t.get("fertilizer_available"):
                tasks.append((3, x, y, "COLLECT_FERTILIZER"))
            if t.get("yield_units", 0) >= 2 or (t.get("yield_units", 0) >= 1 and hour >= 21):
                tasks.append((4, x, y, "HARVEST", "A"))
            if not t.get("cared_today"):
                tasks.append((5, x, y, "CARE"))
        if goose_unplaced > 0:
            avail = goose_unplaced
            for x, y, k in struct_empty:
                if k == "COOP" and avail > 0:
                    tasks.append((6, x, y, "PLACE_GOOSE"))
                    avail -= 1

        if not endgame:
            coop_planned = n_geese + coop_free
            for x, y in empties:
                if (x, y) in KEEP_CLEAR:
                    continue
                if "NE" in unl and (x, y) in MELON_TILES and now["MELON"] > 0 and day <= 12:
                    now["MELON"] -= 1
                    tasks.append((7, x, y, "PLANT", "MELON"))
                    continue
                if now["CARROT"] > 0 and day <= 8 and (x, y) not in GOOSE_TILES:
                    now["CARROT"] -= 1
                    tasks.append((8, x, y, "PLANT", "CARROT"))
                    continue
                if (x, y) in GOOSE_TILES and coop_planned < GOOSE_TARGET:
                    tasks.append((9, x, y, "BUILD_COOP"))
                    coop_planned += 1
                    continue
                if now["WHEAT"] > 0 and (x, y) not in GOOSE_TILES:
                    now["WHEAT"] -= 1
                    tasks.append((10, x, y, "PLANT", "WHEAT"))
                    continue
                if now["WHEAT"] > 0 and day >= 12:
                    now["WHEAT"] -= 1
                    tasks.append((10, x, y, "PLANT", "WHEAT"))
                    continue
            for x, y in weeds:
                tasks.append((11, x, y, "DIG"))

        tasks.sort(key=lambda tr: (tr[0], tr[2], tr[1]))
        task_key = {}
        for tr in tasks:
            task_key[(tr[1], tr[2], tr[3])] = tr

        n_units = len(units)
        prev = _S["goals"]
        assignment = [None] * n_units
        taken = set()
        for i in range(n_units):
            g = prev.get(i)
            if g:
                key = (g[1], g[2], g[3])
                tr = task_key.get(key)
                if tr is not None and key not in taken:
                    assignment[i] = tr
                    taken.add(key)
        ti = 0
        for i in range(n_units):
            if assignment[i] is not None:
                continue
            while ti < len(tasks) and (tasks[ti][1], tasks[ti][2], tasks[ti][3]) in taken:
                ti += 1
            if ti < len(tasks):
                assignment[i] = tasks[ti]
                taken.add((tasks[ti][1], tasks[ti][2], tasks[ti][3]))
                ti += 1
        _S["goals"] = {i: (tr[0], tr[1], tr[2], tr[3]) for i, tr in enumerate(assignment) if tr}

        # ---------------- emit ----------------
        ops = []
        for i in range(n_units):
            pos = units[i]
            uinv = invs[i] if i < len(invs) else {}
            tr = assignment[i]
            if tr is None:
                if n_geese > 0 and inv_wheat < unfed + 4 and shed_wheat > 0 and not endgame:
                    ops.append(["PICKUP", "WHEAT", 10] if pos in SHED_ADJ else (step_toward(pos, SHED) or ["PASS"]))
                else:
                    ops.append(["PASS"])
                continue
            tx, ty, tag = tr[1], tr[2], tr[3]
            if pos != (tx, ty):
                ops.append(step_toward(pos, (tx, ty)) or ["PASS"])
                continue
            if tag == "WATER":
                ops.append(["WATER"])
            elif tag == "FEED":
                if uinv.get("WHEAT", 0) > 0:
                    ops.append(["FEED"])
                elif shed_wheat > 0:
                    ops.append(["PICKUP", "WHEAT", 10] if pos in SHED_ADJ else (step_toward(pos, SHED) or ["PASS"]))
                else:
                    ops.append(["PASS"])
            elif tag == "HARVEST":
                ops.append(["HARVEST"])
            elif tag == "COLLECT_FERTILIZER":
                ops.append(["COLLECT_FERTILIZER"])
            elif tag == "CARE":
                ops.append(["CARE"])
            elif tag == "PLACE_GOOSE":
                if uinv.get("GOOSE", 0) > 0:
                    ops.append(["PLACE", "GOOSE", 1])
                elif shed.get("GOOSE", 0) > 0:
                    ops.append(["PICKUP", "GOOSE", 1] if pos in SHED_ADJ else (step_toward(pos, SHED) or ["PASS"]))
                else:
                    ops.append(["PASS"])
            elif tag == "PLANT":
                crop = tr[4] if len(tr) > 4 else None
                ops.append(["PLANT", crop] if crop and seeds.get(crop, 0) > 0 else ["PASS"])
            elif tag == "BUILD_COOP":
                ops.append(["BUILD_COOP"])
            elif tag == "DIG":
                ops.append(["DIG"])
            else:
                ops.append(["PASS"])

        return {"farmer": ops[0] if ops else ["PASS"],
                "hands": ops[1:1 + len(hands)],
                "market": m}
    except Exception:
        return {"farmer": ["PASS"], "hands": [], "market": []}
