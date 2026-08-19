# Kaggriculture agent v19: melon wave + goose empire (15) + wheat/carrot rotation
# Land: NW(start) + NE(day0). No SW/SE (capital drain kills goose economy).
CROPS = {
    "WHEAT": {"seed": 10, "maxday": 4},
    "CARROT": {"seed": 20, "maxday": 3},
    "MELON": {"seed": 80, "maxday": 10},
}
GOOSE_TILES = set([(x, y) for y in range(3) for x in range(5)])  # 15 coop slots NW north
MELON_TILES = set([(x, y) for y in range(4) for x in range(5, 10)])  # 16 melon tiles NE
KEEP_CLEAR = {(4, 4), (5, 4), (4, 5), (5, 5)}
SHED_ADJ = [(4, 4), (5, 4), (4, 5), (5, 5)]
SHED = (4, 4)
GOOSE_TARGET = 15
PLACERS = 4
_S = {"goals": {}, "igs": {}}


def step_toward(cur, tgt):
    dx, dy = tgt[0] - cur[0], tgt[1] - cur[1]
    if dx == 0 and dy == 0:
        return None
    if dx != 0:
        return ["EAST"] if dx > 0 else ["WEST"]
    return ["SOUTH"] if dy > 0 else ["NORTH"]


def fib(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def agent(obs):
    try:
        step = obs.get("step", 0)
        if step == 0:
            _S["goals"] = {}
            _S["igs"] = {}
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
        n_units = len(units)
        money = farm["money"]
        unl = farm.get("unlocked_quadrants", ["NW"])
        lastday = day >= 29

        plant_tiles, animal_tiles, struct_empty, weeds, empties = [], [], [], [], []
        inv_items = {}
        goose_in_shed = shed.get("GOOSE", 0)
        goose_in_inv = 0
        for iv in invs:
            for k, v in iv.items():
                inv_items[k] = inv_items.get(k, 0) + v
            goose_in_inv += iv.get("GOOSE", 0)
        goose_unplaced = goose_in_shed + goose_in_inv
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
        coop_free = [(x, y) for x, y, k in struct_empty if k == "COOP"]
        shed_wheat = shed.get("WHEAT", 0)
        inv_wheat = inv_items.get("WHEAT", 0)
        wheat_stored = shed_wheat + inv_wheat
        goose_stock = n_geese + goose_unplaced

        # ---------------- market ----------------
        m = []
        for good in ("FERTILIZER", "EGG", "MELON", "WOOL", "MILK", "TOMATO", "STRAWBERRY"):
            if shed.get(good, 0):
                m.append(["SELL", good, shed[good]])
        if shed.get("CARROT", 0):
            m.append(["SELL", "CARROT", shed["CARROT"]])
        if shed.get("WHEAT", 0):
            if lastday:
                m.append(["SELL", "WHEAT", shed["WHEAT"]])
            else:
                keep = goose_stock * 2 + 12 if day < 26 else goose_stock * 3 + 20
                if shed_wheat > keep:
                    m.append(["SELL", "WHEAT", shed_wheat - keep])

        if not lastday:
            nland = len(unl) - 1
            if nland == 0 and money > 1150:
                m.append(["BUY_LAND"])
                money -= 1000

            if "NE" in unl and day <= 2 and seeds.get("MELON", 0) < 15 and money > 1000:
                q = min(15 - seeds["MELON"], 15)
                m.append(["BUY_SEED", "MELON", q])
                money -= q * 80
            if "NE" in unl and 4 <= day <= 5 and seeds.get("MELON", 0) < 8 and money > 1800:
                q = 8 - seeds["MELON"]
                m.append(["BUY_SEED", "MELON", q])
                money -= q * 80

            if 9 <= day <= 22 and goose_stock < GOOSE_TARGET and coop_free and money > 700:
                want = min(2, GOOSE_TARGET - goose_stock, len(coop_free))
                if want > 0 and money > want * 300 + 400 and wheat_stored >= goose_stock * 2:
                    m.append(["BUY_ANIMAL", "GOOSE", want])
                    money -= want * 300

            if goose_stock > 0 and wheat_stored < goose_stock * 4 and money > 400 and day <= 27:
                q = min(15, goose_stock * 4 - wheat_stored)
                m.append(["BUY_PRODUCT", "WHEAT", q])

            if day <= 27 and seeds.get("WHEAT", 0) < 16 and money > 350:
                q = 16 - seeds["WHEAT"]
                m.append(["BUY_SEED", "WHEAT", q])
                money -= q * 10

            if day <= 6 and seeds.get("CARROT", 0) < 8 and money > 300:
                q = 8 - seeds["CARROT"]
                m.append(["BUY_SEED", "CARROT", q])
                money -= q * 20

            if day < 27:
                if day < 13:
                    hires = farm.get("hires_today", 0)
                    target = 1 if day == 0 else (3 if day == 1 else (5 if day <= 3 else 12))
                    while hires < target and money > fib(hires) + 40 and len(m) < 10:
                        m.append(["HIRE"])
                        money -= fib(hires)
                        hires += 1
                elif day < 22:
                    hires = farm.get("hires_today", 0)
                    target = 10
                    while hires < target and money > fib(hires) + 40 and len(m) < 10:
                        m.append(["HIRE"])
                        money -= fib(hires)
                        hires += 1
                else:
                    hires = farm.get("hires_today", 0)
                    target = 12
                    while hires < target and money > fib(hires) + 40 and len(m) < 10:
                        m.append(["HIRE"])
                        money -= fib(hires)
                        hires += 1

        m = m[:10]

        # ---------------- micro-goals: goose placement ----------------
        igs = dict(_S["igs"])
        for i in list(igs.keys()):
            if i >= n_units:
                igs.pop(i, None)
        if goose_unplaced > 0 and coop_free and not lastday:
            slots = min(PLACERS, goose_stock)
            cur = sum(1 for i, ig in igs.items() if i < n_units and str(ig.get("mode", "")).startswith("g"))
            i = 0
            while cur < slots and i < n_units:
                if i not in igs:
                    if goose_in_shed > 0:
                        igs[i] = {"mode": "g_pick", "dest": SHED_ADJ[i % len(SHED_ADJ)]}
                        cur += 1
                    elif goose_in_inv > 0:
                        igs[i] = {"mode": "g_place", "dest": coop_free[cur % len(coop_free)]}
                        cur += 1
                i += 1
        elif goose_unplaced == 0:
            igs = {}

        # ---------------- tasks ----------------
        tasks = []
        now = {c: seeds.get(c, 0) for c in CROPS}

        for x, y, t in plant_tiles:
            age = day - t["planted_day"]
            crop = t["crop"]
            if age >= CROPS[crop]["maxday"] or (crop == "MELON" and age >= 10):
                tasks.append((0, x, y, "HARVEST", "P"))
            elif not t.get("watered_today"):
                tasks.append((3, x, y, "WATER"))
        for x, y, t in animal_tiles:
            if not t.get("fed_today"):
                tasks.append((1, x, y, "FEED"))
            if t.get("fertilizer_available"):
                tasks.append((1, x, y, "COLLECT_FERTILIZER"))
            if t.get("yield_units", 0) >= 1:
                tasks.append((4, x, y, "HARVEST", "A"))
            if not t.get("cared_today"):
                tasks.append((5, x, y, "CARE"))

        if not lastday:
            coop_planned = n_geese + len(coop_free)
            for x, y in empties:
                if (x, y) in KEEP_CLEAR:
                    continue
                if "NE" in unl and (x, y) in MELON_TILES and now["MELON"] > 0 and day <= 15:
                    now["MELON"] -= 1
                    tasks.append((7, x, y, "PLANT", "MELON"))
                    continue
                if now["CARROT"] > 0 and day <= 8 and (x, y) not in GOOSE_TILES:
                    now["CARROT"] -= 1
                    tasks.append((8, x, y, "PLANT", "CARROT"))
                    continue
                if day <= 14 and (x, y) in GOOSE_TILES and coop_planned < GOOSE_TARGET:
                    tasks.append((9, x, y, "BUILD_COOP"))
                    coop_planned += 1
                    continue
                if now["WHEAT"] > 0 and (x, y) not in GOOSE_TILES:
                    now["WHEAT"] -= 1
                    tasks.append((10, x, y, "PLANT", "WHEAT"))
                    continue
            for x, y in weeds:
                tasks.append((12, x, y, "DIG"))

        tasks.sort(key=lambda tr: (tr[0], tr[2], tr[1]))
        task_key = {}
        for tr in tasks:
            task_key[(tr[1], tr[2], tr[3])] = tr

        igs_keys = set(igs.keys())
        prev = _S["goals"]
        assignment = {}
        taken = set()
        for i in range(n_units):
            if i in igs_keys:
                continue
            g = prev.get(i)
            if g:
                key = (g[1], g[2], g[3])
                tr = task_key.get(key)
                if tr is not None and key not in taken:
                    assignment[i] = tr
                    taken.add(key)
        ti = 0
        for i in range(n_units):
            if i in igs_keys or i in assignment:
                continue
            while ti < len(tasks) and (tasks[ti][1], tasks[ti][2], tasks[ti][3]) in taken:
                ti += 1
            if ti < len(tasks):
                assignment[i] = tasks[ti]
                taken.add((tasks[ti][1], tasks[ti][2], tasks[ti][3]))
                ti += 1
        new_goals = {}
        for i, tr in assignment.items():
            new_goals[i] = (tr[0], tr[1], tr[2], tr[3])
        _S["goals"] = new_goals
        _S["igs"] = igs

        # ---------------- emit ----------------
        occupied_coop = set((x, y) for x, y, _ in animal_tiles)
        ops = []
        for i in range(n_units):
            pos = units[i]
            uinv = invs[i] if i < len(invs) else {}
            ig = igs.get(i)

            if ig is not None:
                mode = ig.get("mode")
                if mode == "g_pick":
                    if goose_in_shed > 0:
                        if pos in SHED_ADJ:
                            ops.append(["PICKUP", "GOOSE", 1])
                            igs[i] = {"mode": "g_place", "dest": coop_free[i % len(coop_free)] if coop_free else SHED}
                        else:
                            ops.append(step_toward(pos, SHED) or ["PASS"])
                    else:
                        igs.pop(i, None)
                        ops.append(["PASS"])
                    continue
                if mode == "g_place":
                    d = tuple(ig.get("dest")) if ig.get("dest") else None
                    if uinv.get("GOOSE", 0) > 0:
                        if d and d not in occupied_coop and d not in KEEP_CLEAR:
                            if pos == d:
                                ops.append(["PLACE", "GOOSE", 1])
                                coop_free = [c for c in coop_free if c != d]
                                if goose_in_shed > 0 and not lastday:
                                    igs[i] = {"mode": "g_pick", "dest": SHED_ADJ[i % len(SHED_ADJ)]}
                                else:
                                    igs.pop(i, None)
                            else:
                                ops.append(step_toward(pos, d) or ["PASS"])
                        else:
                            igs.pop(i, None)
                            ops.append(["PASS"])
                    elif goose_in_shed > 0 and not lastday:
                        igs[i] = {"mode": "g_pick", "dest": SHED_ADJ[i % len(SHED_ADJ)]}
                        ops.append(["PICKUP", "GOOSE", 1] if pos in SHED_ADJ else (step_toward(pos, SHED) or ["PASS"]))
                    else:
                        igs.pop(i, None)
                        ops.append(["PASS"])
                    continue

            tr = assignment.get(i)
            if tr is None:
                if n_geese > 0 and uinv.get("WHEAT", 0) == 0 and inv_wheat < goose_stock * 2 and shed_wheat > 0 and not lastday:
                    ops.append(["PICKUP", "WHEAT", 10] if pos in SHED_ADJ else (step_toward(pos, SHED) or ["PASS"]))
                else:
                    ops.append(["PASS"])
                continue
            tx, ty, tag = tr[1], tr[2], tr[3]
            if tag == "FEED":
                if uinv.get("WHEAT", 0) > 0:
                    if pos == (tx, ty):
                        ops.append(["FEED"])
                    else:
                        ops.append(step_toward(pos, (tx, ty)) or ["PASS"])
                elif shed_wheat > 0:
                    ops.append(["PICKUP", "WHEAT", 10] if pos in SHED_ADJ else (step_toward(pos, SHED) or ["PASS"]))
                else:
                    ops.append(["PASS"])
                continue
            if pos != (tx, ty):
                ops.append(step_toward(pos, (tx, ty)) or ["PASS"])
                continue
            if tag == "WATER":
                ops.append(["WATER"])
            elif tag == "HARVEST":
                ops.append(["HARVEST"])
            elif tag == "COLLECT_FERTILIZER":
                ops.append(["COLLECT_FERTILIZER"])
            elif tag == "CARE":
                ops.append(["CARE"])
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
