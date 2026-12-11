LANE_COUNT = 3
STATE_MENU = 0
STATE_PLAYING = 1
STATE_PAUSED = 2
STATE_GAME_OVER = 3

game_state = STATE_MENU
current_lane = 1
player_x = 0.0
player_y = 0.0
player_vy = 0.0
ground_y = 0.0
on_ground = True
is_sliding = False
slide_timer = 0
SLIDE_DURATION = 26

GRAVITY = 0.92
BASE_JUMP_VELOCITY = -16.5
SUPER_JUMP_VELOCITY = -20.5
JUMP_VELOCITY = BASE_JUMP_VELOCITY
PLAYER_W = 44
PLAYER_H = 64
SLIDE_H = 34

scroll_offset = 0.0
scroll_speed = 7.0
score = 0
coins = 0
banked_coins = 0
high_score = 0
combo_count = 0
combo_timer = 0
near_miss_flash = 0
shake_timer = 0
game_over_reason = ""

obstacles = []
pickups = []
particles = []
spawn_cooldown = 35
pickup_cooldown = 18

active_timers = {
    "shield": 0,
    "magnet": 0,
    "x2": 0,
    "shoes": 0,
    "jet": 0
}

CHARACTERS = ["ava", "luna", "max", "rio", "zane"]
char_index = 0
anim_tick = 0
pursuer_x = 0.0

sprites = {
    "coin": None,
    "train": None,
    "pu": {},
    "chars": {},
    "police": [],
    "dog": []
}


def load_progress():
    global high_score, banked_coins, char_index
    try:
        lines = loadStrings("progress.txt")
        if lines and len(lines) >= 2:
            high_score = int(lines[0].strip())
            banked_coins = int(lines[1].strip())
        if lines and len(lines) >= 3:
            char_index = int(lines[2].strip()) % len(CHARACTERS)
    except Exception:
        pass


def save_progress():
    try:
        saveStrings("progress.txt", [str(high_score), str(banked_coins), str(char_index)])
    except Exception:
        pass


def get_lane_x(lane_index):
    lane_width = float(width) / LANE_COUNT
    return lane_width * (lane_index + 0.5)


def get_player_height():
    return SLIDE_H if is_sliding else PLAYER_H


def spawn_burst(x, y, col_r, col_g, col_b, count=14):
    for _ in range(count):
        ang = random(0, TWO_PI)
        spd = random(2.0, 6.5)
        particles.append({
            "x": x,
            "y": y,
            "vx": cos(ang) * spd,
            "vy": sin(ang) * spd,
            "life": int(random(14, 26)),
            "r": col_r,
            "g": col_g,
            "b": col_b
        })


def reset_entities():
    global obstacles, pickups, particles, spawn_cooldown, pickup_cooldown
    global active_timers, near_miss_flash, combo_count, combo_timer, shake_timer
    obstacles = []
    pickups = []
    particles = []
    spawn_cooldown = 35
    pickup_cooldown = 18
    near_miss_flash = 0
    combo_count = 0
    combo_timer = 0
    shake_timer = 0
    for k in active_timers:
        active_timers[k] = 0


def start_new_run():
    global game_state, current_lane, player_x, player_y, player_vy
    global on_ground, is_sliding, slide_timer, scroll_offset, scroll_speed
    global score, coins, game_over_reason, JUMP_VELOCITY

    game_state = STATE_PLAYING
    current_lane = 1
    player_x = get_lane_x(current_lane)
    player_y = ground_y
    player_vy = 0.0
    on_ground = True
    is_sliding = False
    slide_timer = 0
    scroll_offset = 0.0
    scroll_speed = 7.0
    JUMP_VELOCITY = BASE_JUMP_VELOCITY
    score = 0
    coins = 0
    game_over_reason = ""
    reset_entities()


def safe_load(filename):
    try:
        img = loadImage(filename)
        return img if img and img.width > 0 else None
    except Exception:
        return None


def load_game_sprites():
    sprites["coin"] = safe_load("coin.png")
    sprites["train"] = safe_load("train_front.png")
    for pu_name in ["jet", "magnet", "shield", "shoes", "x2"]:
        sprites["pu"][pu_name] = safe_load("pu_" + pu_name + ".png")

    for cname in CHARACTERS:
        run_frames = []
        for idx in range(1, 5):
            f = safe_load(cname + "_run" + str(idx) + ".png")
            if f:
                run_frames.append(f)
        sprites["chars"][cname] = {
            "front": safe_load(cname + "_front.png"),
            "run": run_frames,
            "jump": safe_load(cname + "_jump.png"),
            "slide": safe_load(cname + "_slide.png")
        }

    for idx in range(1, 5):
        pf = safe_load("police_run" + str(idx) + ".png")
        if pf:
            sprites["police"].append(pf)
    for idx in range(1, 3):
        df = safe_load("dog_run" + str(idx) + ".png")
        if df:
            sprites["dog"].append(df)


def pick_safe_lane():
    recent_lanes = [o["lane"] for o in obstacles if o["y"] < 145]
    candidates = [i for i in range(LANE_COUNT) if i not in recent_lanes]
    if candidates:
        return candidates[int(random(0, len(candidates)))]
    return int(random(0, LANE_COUNT))


def spawn_obstacle():
    lane = pick_safe_lane()
    kind = int(random(0, 4))
    if kind == 0:
        obs = {"lane": lane, "y": -60.0, "w": 54, "h": 44, "kind": "barrier", "requires_slide": False, "passed": False, "extra_speed": 0.0}
    elif kind == 1:
        obs = {"lane": lane, "y": -60.0, "w": 62, "h": 34, "kind": "overhead", "requires_slide": True, "passed": False, "extra_speed": 0.0}
    elif kind == 2:
        obs = {"lane": lane, "y": -140.0, "w": 66, "h": 130, "kind": "train", "requires_slide": False, "passed": False, "extra_speed": 0.0}
    else:
        obs = {"lane": lane, "y": -150.0, "w": 66, "h": 130, "kind": "express train", "requires_slide": False, "passed": False, "extra_speed": 3.2}
    obstacles.append(obs)


def spawn_pickup():
    lane = int(random(0, LANE_COUNT))
    if random(0, 1) < 0.78:
        for step in range(4):
            pickups.append({"lane": lane, "y": -30.0 - step * 32.0, "r": 14, "kind": "coin"})
    else:
        pu_types = ["shield", "magnet", "x2", "shoes", "jet"]
        pu_kind = pu_types[int(random(0, len(pu_types)))]
        pickups.append({"lane": lane, "y": -30.0, "r": 18, "kind": pu_kind})


def trigger_game_over(reason):
    global game_state, game_over_reason, high_score, banked_coins, shake_timer
    if active_timers["shield"] > 0:
        active_timers["shield"] = 0
        shake_timer = 10
        spawn_burst(player_x, player_y, 90, 220, 255, 18)
        return
    game_state = STATE_GAME_OVER
    game_over_reason = reason
    shake_timer = 16
    spawn_burst(player_x, player_y, 255, 95, 95, 24)
    banked_coins += coins
    if int(score) > high_score:
        high_score = int(score)
    save_progress()


def draw_track():
    global scroll_offset
    lane_width = float(width) / LANE_COUNT
    background(24, 28, 38)

    noStroke()
    fill(40, 46, 60)
    rect(20, 0, width - 40, height)

    if game_state == STATE_PLAYING:
        scroll_offset = (scroll_offset + scroll_speed) % 60

    stroke(72, 82, 102)
    strokeWeight(2)
    y = scroll_offset - 60
    while y < height:
        line(24, y, width - 24, y)
        y += 60

    stroke(96, 108, 132)
    strokeWeight(2)
    for i in range(1, LANE_COUNT):
        x = i * lane_width
        line(x, 0, x, height)

    stroke(150, 162, 184)
    strokeWeight(3)
    line(20, ground_y + PLAYER_H / 2.0, width - 20, ground_y + PLAYER_H / 2.0)


def update_player():
    global player_x, player_y, player_vy, on_ground, is_sliding, slide_timer
    global score, near_miss_flash, combo_timer, combo_count, shake_timer

    target_x = get_lane_x(current_lane)
    player_x = lerp(player_x, target_x, 0.28)

    if near_miss_flash > 0:
        near_miss_flash -= 1
    if shake_timer > 0:
        shake_timer -= 1
    if combo_timer > 0:
        combo_timer -= 1
        if combo_timer <= 0:
            combo_count = 0

    if active_timers["jet"] > 0:
        is_sliding = False
        on_ground = False
        player_vy = 0.0
        player_y = lerp(player_y, ground_y - 135, 0.16)
        if anim_tick % 6 == 0:
            pickups.append({"lane": current_lane, "y": player_y - 90, "r": 14, "kind": "coin"})
    else:
        if is_sliding:
            slide_timer -= 1
            if slide_timer <= 0:
                is_sliding = False

        if not on_ground:
            player_y += player_vy
            player_vy += GRAVITY
            if player_y >= ground_y:
                player_y = ground_y
                player_vy = 0.0
                on_ground = True

    if game_state == STATE_PLAYING:
        mult = 2 if active_timers["x2"] > 0 else 1
        score += 0.25 * mult


def update_world():
    global spawn_cooldown, pickup_cooldown, scroll_speed, score, coins
    global JUMP_VELOCITY, near_miss_flash, combo_count, combo_timer, shake_timer

    if game_state != STATE_PLAYING:
        return

    scroll_speed = min(16.0, 7.0 + score * 0.002)
    JUMP_VELOCITY = SUPER_JUMP_VELOCITY if active_timers["shoes"] > 0 else BASE_JUMP_VELOCITY

    for k in active_timers:
        if active_timers[k] > 0:
            active_timers[k] -= 1

    spawn_cooldown -= 1
    if spawn_cooldown <= 0:
        spawn_obstacle()
        spawn_cooldown = int(max(34, 78 - scroll_speed * 2.5))

    pickup_cooldown -= 1
    if pickup_cooldown <= 0:
        spawn_pickup()
        pickup_cooldown = 26

    p_h = get_player_height()
    p_top = player_y - p_h / 2.0
    p_bottom = player_y + p_h / 2.0

    for obs in obstacles[:]:
        obs["y"] += scroll_speed + obs["extra_speed"]
        obs_x = get_lane_x(obs["lane"])
        obs_top = obs["y"] - obs["h"] / 2.0
        obs_bottom = obs["y"] + obs["h"] / 2.0

        same_lane = abs(player_x - obs_x) < (PLAYER_W * 0.45 + obs["w"] * 0.45)
        vert_hit = (p_bottom > obs_top + 6) and (p_top < obs_bottom - 6)

        if obs["requires_slide"] and is_sliding:
            vert_hit = False
        if active_timers["jet"] > 0:
            vert_hit = False

        if same_lane and vert_hit:
            if active_timers["shield"] > 0:
                active_timers["shield"] = 0
                shake_timer = 10
                spawn_burst(obs_x, obs["y"], 90, 220, 255, 16)
                obstacles.remove(obs)
            else:
                trigger_game_over("Hit " + obs["kind"] + "!")
                break

        if (not obs["passed"]) and (obs["y"] - obs["h"] / 2.0 > p_bottom):
            obs["passed"] = True
            if abs(player_x - obs_x) < (PLAYER_W + obs["w"] * 0.65):
                mult = 2 if active_timers["x2"] > 0 else 1
                score += 15 * mult
                near_miss_flash = 18

        if obs["y"] - obs["h"] / 2.0 > height + 60:
            obstacles.remove(obs)

    for item in pickups[:]:
        item["y"] += scroll_speed
        ix = get_lane_x(item["lane"])
        if active_timers["magnet"] > 0 and item["kind"] == "coin":
            ix = lerp(ix, player_x, 0.28)
            item["y"] = lerp(item["y"], player_y, 0.22)

        dist_sq = (player_x - ix) ** 2 + (player_y - item["y"]) ** 2
        hit_r = (PLAYER_W * 0.55 + item["r"]) ** 2
        if dist_sq <= hit_r:
            mult = 2 if active_timers["x2"] > 0 else 1
            if item["kind"] == "coin":
                combo_count = min(5, combo_count + 1)
                combo_timer = 75
                coins += 1 * mult
                score += (10 * combo_count) * mult
                spawn_burst(ix, item["y"], 255, 220, 70, 6)
            else:
                active_timers[item["kind"]] = 300
                score += 25 * mult
                spawn_burst(ix, item["y"], 110, 230, 255, 12)
            pickups.remove(item)
            continue

        if item["y"] - item["r"] > height + 40:
            pickups.remove(item)

    for pt in particles[:]:
        pt["x"] += pt["vx"]
        pt["y"] += pt["vy"]
        pt["life"] -= 1
        if pt["life"] <= 0:
            particles.remove(pt)


def get_active_character_sprite():
    cname = CHARACTERS[char_index]
    pack = sprites["chars"].get(cname)
    if not pack:
        return None
    if is_sliding and pack["slide"]:
        return pack["slide"]
    if not on_ground and pack["jump"]:
        return pack["jump"]
    if pack["run"]:
        frame_i = (anim_tick // 7) % len(pack["run"])
        return pack["run"][frame_i]
    return pack["front"]


def draw_pursuers():
    global pursuer_x
    pursuer_x = lerp(pursuer_x, player_x, 0.14)
    base_y = ground_y + 42

    if sprites["police"]:
        p_img = sprites["police"][(anim_tick // 8) % len(sprites["police"])]
        imageMode(CENTER)
        image(p_img, pursuer_x - 26, base_y, 44, 54)
    else:
        fill(45, 95, 220)
        rectMode(CENTER)
        rect(pursuer_x - 26, base_y, 34, 46, 5)

    if sprites["dog"]:
        d_img = sprites["dog"][(anim_tick // 7) % len(sprites["dog"])]
        imageMode(CENTER)
        image(d_img, pursuer_x + 28, base_y + 8, 34, 30)
    else:
        fill(165, 105, 55)
        rectMode(CENTER)
        rect(pursuer_x + 28, base_y + 8, 28, 24, 5)


def draw_world_and_player():
    rectMode(CENTER)
    for obs in obstacles:
        ox = get_lane_x(obs["lane"])
        if "train" in obs["kind"] and sprites["train"]:
            imageMode(CENTER)
            image(sprites["train"], ox, obs["y"], obs["w"], obs["h"])
        else:
            if obs["kind"] == "express train":
                fill(255, 85, 45)
            elif obs["kind"] == "train":
                fill(210, 65, 65)
            elif obs["kind"] == "overhead":
                fill(235, 155, 45)
            else:
                fill(190, 85, 150)
            noStroke()
            rect(ox, obs["y"], obs["w"], obs["h"], 6)

    for item in pickups:
        ix = get_lane_x(item["lane"])
        if active_timers["magnet"] > 0 and item["kind"] == "coin":
            ix = lerp(ix, player_x, 0.28)
        if item["kind"] == "coin" and sprites["coin"]:
            imageMode(CENTER)
            image(sprites["coin"], ix, item["y"], item["r"] * 2, item["r"] * 2)
        elif item["kind"] != "coin" and sprites["pu"].get(item["kind"]):
            imageMode(CENTER)
            image(sprites["pu"][item["kind"]], ix, item["y"], item["r"] * 2, item["r"] * 2)
        else:
            noStroke()
            if item["kind"] == "coin":
                fill(255, 215, 60)
                ellipse(ix, item["y"], item["r"] * 1.8, item["r"] * 1.8)
            else:
                fill(110, 220, 255)
                rect(ix, item["y"], item["r"] * 1.8, item["r"] * 1.8, 6)

    noStroke()
    for pt in particles:
        fill(pt["r"], pt["g"], pt["b"], min(255, pt["life"] * 14))
        ellipse(pt["x"], pt["y"], 6, 6)

    spr = get_active_character_sprite()
    h = get_player_height()
    feet_y = ground_y + PLAYER_H / 2.0
    draw_y = feet_y - h / 2.0 if is_sliding else player_y

    if active_timers["shield"] > 0:
        noFill()
        stroke(90, 220, 255)
        strokeWeight(3)
        ellipse(player_x, draw_y, PLAYER_W + 24, h + 24)
    elif active_timers["jet"] > 0:
        noFill()
        stroke(255, 145, 70)
        strokeWeight(3)
        ellipse(player_x, draw_y, PLAYER_W + 22, h + 22)

    if spr:
        imageMode(CENTER)
        image(spr, player_x, draw_y, PLAYER_W + 10, h + 10)
    else:
        noStroke()
        fill(0, 0, 0, 75)
        ellipse(player_x, feet_y + 6, PLAYER_W * 0.9, 14)
        if is_sliding:
            fill(255, 196, 64)
        elif not on_ground:
            fill(110, 235, 175)
        else:
            fill(64, 196, 255)
        rect(player_x, draw_y, PLAYER_W, h, 8)


def draw_hud():
    fill(240, 244, 255)
    textSize(18)
    textAlign(LEFT, TOP)
    text("SCORE: " + str(int(score)), 28, 20)
    combo_label = " (x" + str(combo_count) + ")" if combo_count > 1 else ""
    text("COINS: " + str(coins) + combo_label, 28, 44)

    y_hud = 70
    if near_miss_flash > 0:
        fill(130, 255, 185)
        textSize(15)
        text("NEAR MISS +15", 28, y_hud)
        y_hud += 22

    textSize(14)
    for k in active_timers:
        if active_timers[k] > 0:
            fill(140, 245, 200)
            text(k.upper() + ": " + str(int(active_timers[k] / 60.0) + 1) + "s", 28, y_hud)
            y_hud += 20

    fill(210, 220, 240)
    textAlign(RIGHT, TOP)
    textSize(14)
    text("RUNNER: " + CHARACTERS[char_index].upper() + " [C]", width - 26, 20)
    text("BEST: " + str(high_score) + " | BANK: " + str(banked_coins), width - 26, 40)

    if game_state == STATE_MENU:
        fill(0, 0, 0, 150)
        rectMode(CORNER)
        rect(0, 0, width, height)
        fill(255, 255, 255)
        textSize(34)
        textAlign(CENTER, CENTER)
        text("SUBWAY RUSH V1", width / 2.0, height / 2.0 - 70)
        textSize(16)
        fill(180, 220, 255)
        text("A/D or Left/Right: Move   W/Up/Space: Jump", width / 2.0, height / 2.0 - 15)
        text("S/Down: Slide   C: Runner   P: Pause", width / 2.0, height / 2.0 + 13)
        fill(255, 225, 110)
        text("Best Score: " + str(high_score) + "   Banked Coins: " + str(banked_coins), width / 2.0, height / 2.0 + 44)
        fill(120, 245, 175)
        textSize(20)
        text("Press ENTER or SPACE to Start", width / 2.0, height / 2.0 + 86)

    elif game_state == STATE_PAUSED:
        fill(0, 0, 0, 150)
        rectMode(CORNER)
        rect(0, 0, width, height)
        fill(255, 230, 110)
        textSize(32)
        textAlign(CENTER, CENTER)
        text("PAUSED", width / 2.0, height / 2.0 - 15)
        fill(240, 244, 255)
        textSize(17)
        text("Press P to resume", width / 2.0, height / 2.0 + 24)

    elif game_state == STATE_GAME_OVER:
        fill(0, 0, 0, 165)
        rectMode(CORNER)
        rect(0, 0, width, height)
        fill(255, 90, 90)
        textSize(32)
        textAlign(CENTER, CENTER)
        text("GAME OVER", width / 2.0, height / 2.0 - 40)
        fill(240, 244, 255)
        textSize(18)
        text(game_over_reason if game_over_reason else "Crash!", width / 2.0, height / 2.0)
        text("Score: " + str(int(score)) + "   Coins: +" + str(coins), width / 2.0, height / 2.0 + 30)
        fill(120, 245, 175)
        text("Press R to restart", width / 2.0, height / 2.0 + 64)


def setup():
    global ground_y, pursuer_x
    size(480, 720)
    ground_y = height - 135
    load_progress()
    load_game_sprites()
    reset_entities()
    pursuer_x = get_lane_x(current_lane)


def draw():
    global anim_tick
    anim_tick += 1
    pushMatrix()
    if shake_timer > 0:
        translate(random(-5, 5), random(-5, 5))
    draw_track()
    if game_state == STATE_PLAYING:
        update_player()
        update_world()
    draw_pursuers()
    draw_world_and_player()
    popMatrix()
    draw_hud()


def keyPressed():
    global char_index, current_lane, player_vy, on_ground, is_sliding, slide_timer, game_state

    if key == 'c' or key == 'C':
        char_index = (char_index + 1) % len(CHARACTERS)
        save_progress()
        return

    if game_state == STATE_MENU:
        if keyCode == ENTER or keyCode == RETURN or key == ' ':
            start_new_run()
        return

    if key == 'p' or key == 'P':
        if game_state == STATE_PLAYING:
            game_state = STATE_PAUSED
        elif game_state == STATE_PAUSED:
            game_state = STATE_PLAYING
        return

    if (key == 'r' or key == 'R') and game_state == STATE_GAME_OVER:
        start_new_run()
        return

    if game_state != STATE_PLAYING:
        return

    if keyCode == LEFT or key == 'a' or key == 'A':
        if current_lane > 0:
            current_lane -= 1
    elif keyCode == RIGHT or key == 'd' or key == 'D':
        if current_lane < LANE_COUNT - 1:
            current_lane += 1
    elif (keyCode == UP or key == 'w' or key == 'W' or key == ' ') and on_ground:
        is_sliding = False
        slide_timer = 0
        player_vy = JUMP_VELOCITY
        on_ground = False
    elif keyCode == DOWN or key == 's' or key == 'S':
        if not on_ground:
            player_vy = max(player_vy + 9.0, 12.0)
        is_sliding = True
        slide_timer = SLIDE_DURATION
