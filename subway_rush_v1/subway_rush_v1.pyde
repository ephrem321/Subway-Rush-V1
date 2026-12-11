LANE_COUNT = 3
STATE_MENU = 0
STATE_PLAYING = 1
STATE_GAME_OVER = 2

game_state = STATE_PLAYING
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
JUMP_VELOCITY = -16.5
BASE_JUMP_VELOCITY = -16.5
SUPER_JUMP_VELOCITY = -20.5
PLAYER_W = 44
PLAYER_H = 64
SLIDE_H = 34

scroll_offset = 0.0
scroll_speed = 7.0
score = 0
coins = 0
high_score = 0
game_over_reason = ""


def get_lane_x(lane_index):
    lane_width = float(width) / LANE_COUNT
    return lane_width * (lane_index + 0.5)


def get_player_height():
    return SLIDE_H if is_sliding else PLAYER_H


def reset_core_state():
    global game_state, current_lane, player_x, player_y, player_vy
    global on_ground, is_sliding, slide_timer, scroll_offset, scroll_speed
    global score, coins, game_over_reason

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
    score = 0
    coins = 0
    game_over_reason = ""


def setup():
    global player_x, player_y, ground_y
    size(480, 720)
    ground_y = height - 135
    reset_core_state()


def draw_track():
    global scroll_offset, scroll_speed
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
    global player_x, player_y, player_vy, on_ground, is_sliding, slide_timer, score

    target_x = get_lane_x(current_lane)
    player_x = lerp(player_x, target_x, 0.28)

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
        score += 0.25


def draw_player():
    h = get_player_height()
    feet_y = ground_y + PLAYER_H / 2.0
    draw_y = feet_y - h / 2.0 if is_sliding else player_y

    rectMode(CENTER)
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
    text("COINS: " + str(coins), 28, 44)

    if game_state == STATE_GAME_OVER:
        fill(0, 0, 0, 165)
        rectMode(CORNER)
        rect(0, 0, width, height)
        fill(255, 90, 90)
        textSize(32)
        textAlign(CENTER, CENTER)
        text("GAME OVER", width / 2.0, height / 2.0 - 30)
        fill(240, 244, 255)
        textSize(18)
        text(game_over_reason if game_over_reason else "Press R to restart", width / 2.0, height / 2.0 + 12)
        text("Press R to restart", width / 2.0, height / 2.0 + 42)


def draw():
    draw_track()
    if game_state == STATE_PLAYING:
        update_player()
    draw_player()
    draw_hud()


def keyPressed():
    global current_lane, player_vy, on_ground, is_sliding, slide_timer

    if (key == 'r' or key == 'R') and game_state == STATE_GAME_OVER:
        reset_core_state()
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


_orig_setup = setup
_orig_draw = draw
_orig_keyPressed = keyPressed


def setup():
    global pursuer_x
    _orig_setup()
    load_game_sprites()
    reset_entities()
    pursuer_x = player_x


def draw():
    global anim_tick
    anim_tick += 1
    draw_track()
    if game_state == STATE_PLAYING:
        update_player()
        update_part2()
    draw_pursuers()
    draw_part2()

    spr = get_active_character_sprite()
    if spr:
        h = get_player_height()
        feet_y = ground_y + PLAYER_H / 2.0
        draw_y = feet_y - h / 2.0 if is_sliding else player_y
        imageMode(CENTER)
        image(spr, player_x, draw_y, PLAYER_W + 10, h + 10)
    else:
        draw_player()

    draw_hud()
    fill(210, 220, 240)
    textAlign(RIGHT, TOP)
    textSize(14)
    text("RUNNER: " + CHARACTERS[char_index].upper() + " [C] | BEST: " + str(high_score), width - 26, 20)


def keyPressed():
    global char_index
    if key == 'c' or key == 'C':
        char_index = (char_index + 1) % len(CHARACTERS)
        return
    if (key == 'r' or key == 'R') and game_state == STATE_GAME_OVER:
        reset_entities()
    _orig_keyPressed()


def keyPressed():
    global char_index, current_lane, player_vy, on_ground, is_sliding, slide_timer

    if key == 'c' or key == 'C':
        char_index = (char_index + 1) % len(CHARACTERS)
        return

    if (key == 'r' or key == 'R') and game_state == STATE_GAME_OVER:
        reset_core_state()
        reset_entities()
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
