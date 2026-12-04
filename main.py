"""The Great Biology Key Quest: a small, mouse-driven dichotomous-key game."""

import random
from pathlib import Path

import pygame


# Window and layout
WIDTH, HEIGHT = 1000, 700
FPS = 60

# A bright palette keeps the interface cheerful while maintaining readable text.
INK = (38, 48, 77)
MUTED = (100, 112, 137)
CREAM = (255, 250, 235)
WHITE = (255, 255, 255)
NAVY = (44, 58, 97)
CORAL = (255, 111, 97)
TEAL = (50, 183, 166)
YELLOW = (255, 207, 87)
LAVENDER = (151, 137, 219)
PALE_BLUE = (226, 242, 255)
PALE_PINK = (255, 232, 224)
PALE_GREEN = (224, 248, 231)

ANIMALS = {
    "eagle": {
        "label": "EAGLE",
        "fact": "Feathers help this bird fly high and soar through the sky.",
        "color": (238, 153, 63),
        "icon": "E",
    },
    "penguin": {
        "label": "PENGUIN",
        "fact": "This feathered bird cannot fly, but its flippers help it swim.",
        "color": (85, 133, 190),
        "icon": "P",
    },
    "frog": {
        "label": "FROG",
        "fact": "A frog's moist skin helps it absorb water and stay healthy.",
        "color": (78, 177, 108),
        "icon": "F",
    },
    "bat": {
        "label": "BAT",
        "fact": "A bat is a furry mammal. Its wings are made of skin, not feathers.",
        "color": (132, 105, 174),
        "icon": "B",
    },
    "dolphin": {
        "label": "DOLPHIN",
        "fact": "A dolphin has smooth skin and a streamlined body for swimming.",
        "color": (62, 165, 190),
        "icon": "D",
    },
}

# Each answer follows one branch of the dichotomous key. Every path ends at
# exactly one of the five animals, and the animal's observable features supply
# the correct answer at every question on its path.
QUESTIONS = {
    "feathers": {
        "prompt": "Does it have feathers?",
        "hint": "Look for a covering of feathers.",
        "yes": "flight",
        "no": "moist_skin",
    },
    "flight": {
        "prompt": "Can it fly?",
        "hint": "Both animals here have feathers, but only one can fly.",
        "yes": "eagle",
        "no": "penguin",
    },
    "moist_skin": {
        "prompt": "Does it have moist, smooth skin?",
        "hint": "Think about the texture of its skin.",
        "yes": "frog",
        "no": "fur",
    },
    "fur": {
        "prompt": "Is its body covered in fur?",
        "hint": "One has fur; the other has smooth skin and swims.",
        "yes": "bat",
        "no": "dolphin",
    },
}

ANIMAL_ANSWERS = {
    "eagle": {"feathers": "yes", "flight": "yes"},
    "penguin": {"feathers": "yes", "flight": "no"},
    "frog": {"feathers": "no", "moist_skin": "yes"},
    "bat": {"feathers": "no", "moist_skin": "no", "fur": "yes"},
    "dolphin": {"feathers": "no", "moist_skin": "no", "fur": "no"},
}

YES_RECT = pygame.Rect(295, 535, 170, 72)
NO_RECT = pygame.Rect(535, 535, 170, 72)
DROP_RECT = pygame.Rect(350, 425, 300, 75)
HOME_RECT = pygame.Rect(36, 28, 118, 44)
START_RECT = pygame.Rect(370, 405, 260, 68)
HOW_RECT = pygame.Rect(370, 493, 260, 68)
PLAY_AGAIN_RECT = pygame.Rect(370, 540, 260, 62)


def rounded_rect(surface, color, rect, radius=18, border_color=None, border_width=0):
    """Draw a rounded rectangle with an optional outline."""
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border_color and border_width:
        pygame.draw.rect(
            surface, border_color, rect, width=border_width, border_radius=radius
        )


def draw_text(surface, font, text, color, center, max_width=None):
    """Draw centered text, wrapping it when a maximum width is supplied."""
    if not max_width:
        rendered = font.render(text, True, color)
        surface.blit(rendered, rendered.get_rect(center=center))
        return

    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        if current and font.size(test)[0] > max_width:
            lines.append(current)
            current = word
        else:
            current = test
    if current:
        lines.append(current)

    line_height = font.get_linesize()
    top = center[1] - (line_height * len(lines)) // 2
    for index, line in enumerate(lines):
        rendered = font.render(line, True, color)
        surface.blit(
            rendered,
            rendered.get_rect(center=(center[0], top + line_height * index + line_height // 2)),
        )


def draw_button(surface, rect, label, font, color, hover=False):
    """Draw a button with a small shadow and a hover highlight."""
    shadow = rect.move(0, 5)
    rounded_rect(surface, (211, 217, 226), shadow, 19)
    fill = tuple(min(channel + 12, 255) for channel in color) if hover else color
    rounded_rect(surface, fill, rect, 19)
    draw_text(surface, font, label, WHITE, rect.center)


def draw_background(surface, tick):
    """Paint the shared background and a few slow-moving decorative bubbles."""
    surface.fill(CREAM)
    pygame.draw.rect(surface, PALE_BLUE, (0, 0, WIDTH, 13))
    for index, (x, y, radius, color) in enumerate(
        [
            (68, 174, 13, (255, 224, 169)),
            (924, 194, 19, (205, 235, 220)),
            (94, 610, 10, (226, 211, 248)),
            (902, 625, 14, (255, 220, 216)),
        ]
    ):
        bob = int(5 * pygame.math.Vector2(0, 1).rotate(tick * 0.035 + index * 75).y)
        pygame.draw.circle(surface, color, (x, y + bob), radius)


def load_optional_music():
    """Start local background music when available; the game works without it."""
    try:
        pygame.mixer.init()
    except pygame.error:
        return

    base_dir = Path(__file__).resolve().parent
    for filename in ("funky_music.ogg", "funky_music.mp3", "funky_music.wav"):
        music_path = base_dir / filename
        if music_path.is_file():
            try:
                pygame.mixer.music.load(str(music_path))
                pygame.mixer.music.set_volume(0.35)
                pygame.mixer.music.play(-1)
            except pygame.error:
                # Unsupported or unreadable optional music should not block play.
                pass
            return


def make_confetti():
    """Create colorful particles for the animal reveal."""
    colors = [CORAL, TEAL, YELLOW, LAVENDER, (102, 190, 235), (255, 154, 190)]
    return [
        {
            "x": random.randint(0, WIDTH),
            "y": random.randint(-HEIGHT, 0),
            "speed": random.uniform(2.0, 5.2),
            "size": random.randint(5, 10),
            "color": random.choice(colors),
            "drift": random.uniform(-0.9, 0.9),
            "angle": random.randint(0, 360),
        }
        for _ in range(90)
    ]


def draw_confetti(surface, pieces):
    for piece in pieces:
        piece["y"] += piece["speed"]
        piece["x"] += piece["drift"]
        piece["angle"] += 5
        if piece["y"] > HEIGHT + 14:
            piece["y"] = random.randint(-100, -15)
            piece["x"] = random.randint(0, WIDTH)
        rect = pygame.Rect(
            int(piece["x"]), int(piece["y"]), piece["size"], piece["size"] * 2
        )
        pygame.draw.rect(surface, piece["color"], rect, border_radius=2)


def main():
    pygame.init()
    pygame.display.set_caption("The Great Biology Key Quest")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    title_font = pygame.font.Font(None, 58)
    heading_font = pygame.font.Font(None, 42)
    body_font = pygame.font.Font(None, 29)
    small_font = pygame.font.Font(None, 23)
    button_font = pygame.font.Font(None, 34)
    animal_font = pygame.font.Font(None, 66)

    load_optional_music()

    screen_name = "home"
    animal = None
    question_id = "feathers"
    steps_taken = 0
    dragging = None
    feedback = ""
    feedback_until = 0
    pending_transition = None
    confetti = []
    tick = 0
    running = True

    def start_game():
        nonlocal screen_name, animal, question_id, steps_taken
        nonlocal dragging, feedback, pending_transition, confetti
        animal = random.choice(tuple(ANIMALS))
        question_id = "feathers"
        steps_taken = 0
        dragging = None
        feedback = ""
        pending_transition = None
        confetti = []
        screen_name = "game"

    def finish_answer(answer, now):
        nonlocal question_id, steps_taken, feedback, feedback_until
        nonlocal pending_transition, screen_name, confetti
        if ANIMAL_ANSWERS[animal].get(question_id) != answer:
            feedback = "Try again!"
            feedback_until = now + 1400
            return

        steps_taken += 1
        destination = QUESTIONS[question_id][answer]
        feedback = "Correct!"
        feedback_until = now + 550
        pending_transition = destination
        if destination in ANIMALS:
            pending_transition = ("reveal", destination)

    while running:
        now = pygame.time.get_ticks()
        tick += 1
        mouse_pos = pygame.mouse.get_pos()

        if pending_transition and now >= feedback_until:
            if isinstance(pending_transition, tuple):
                screen_name = "result"
                animal = pending_transition[1]
                confetti = make_confetti()
            else:
                question_id = pending_transition
            pending_transition = None
            feedback = ""

        if feedback and not pending_transition and now >= feedback_until:
            feedback = ""

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if screen_name != "home":
                    screen_name = "home"
                    dragging = None
                    pending_transition = None
                    feedback = ""
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if screen_name == "home":
                    if START_RECT.collidepoint(event.pos):
                        start_game()
                    elif HOW_RECT.collidepoint(event.pos):
                        screen_name = "how"
                elif screen_name == "how":
                    if HOME_RECT.collidepoint(event.pos):
                        screen_name = "home"
                    elif START_RECT.collidepoint(event.pos):
                        start_game()
                elif screen_name == "game":
                    if HOME_RECT.collidepoint(event.pos):
                        screen_name = "home"
                        dragging = None
                        pending_transition = None
                    elif not pending_transition:
                        if YES_RECT.collidepoint(event.pos):
                            dragging = "yes"
                        elif NO_RECT.collidepoint(event.pos):
                            dragging = "no"
                elif screen_name == "result":
                    if HOME_RECT.collidepoint(event.pos):
                        screen_name = "home"
                    elif PLAY_AGAIN_RECT.collidepoint(event.pos):
                        start_game()
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if screen_name == "game" and dragging:
                    answer_rect = YES_RECT if dragging == "yes" else NO_RECT
                    moved_rect = answer_rect.copy()
                    moved_rect.center = event.pos
                    if moved_rect.colliderect(DROP_RECT):
                        finish_answer(dragging, now)
                    dragging = None
            elif event.type == pygame.MOUSEMOTION and dragging:
                # The answer block is drawn under the pointer while it is held.
                pass

        draw_background(screen, tick)

        if screen_name == "home":
            # Friendly title panel with a simple illustrated key motif.
            rounded_rect(screen, WHITE, pygame.Rect(145, 92, 710, 245), 32)
            pygame.draw.circle(screen, YELLOW, (500, 140), 30)
            pygame.draw.circle(screen, CORAL, (500, 140), 13)
            draw_text(screen, title_font, "THE GREAT", NAVY, (500, 205))
            draw_text(screen, title_font, "BIOLOGY KEY QUEST", TEAL, (500, 267))
            draw_text(
                screen,
                body_font,
                "Follow the clues. Discover the animal!",
                MUTED,
                (500, 351),
            )
            draw_button(screen, START_RECT, "START", button_font, CORAL, START_RECT.collidepoint(mouse_pos))
            draw_button(screen, HOW_RECT, "HOW TO PLAY", button_font, TEAL, HOW_RECT.collidepoint(mouse_pos))

        elif screen_name == "how":
            rounded_rect(screen, WHITE, pygame.Rect(115, 92, 770, 510), 30)
            draw_text(screen, heading_font, "HOW TO PLAY", NAVY, (500, 150))
            instructions = [
                ("1", "A dichotomous key uses two-choice questions to identify living things."),
                ("2", "Read each clue and decide whether the animal has that feature."),
                ("3", "Drag YES or NO into the answer box to follow the clue."),
                ("4", "If an answer is wrong, you will see “Try again!”—then retry."),
                ("5", "Keep going to the end of the key to reveal your animal!"),
            ]
            for index, (number, instruction) in enumerate(instructions):
                y = 222 + index * 63
                pygame.draw.circle(screen, (255, 230, 190), (177, y), 20)
                draw_text(screen, small_font, number, NAVY, (177, y))
                draw_text(screen, body_font, instruction, INK, (520, y), max_width=650)
            draw_button(screen, HOME_RECT, "HOME", small_font, NAVY, HOME_RECT.collidepoint(mouse_pos))
            draw_button(screen, START_RECT, "START QUEST", button_font, CORAL, START_RECT.collidepoint(mouse_pos))

        elif screen_name == "game":
            draw_button(screen, HOME_RECT, "HOME", small_font, NAVY, HOME_RECT.collidepoint(mouse_pos))
            draw_text(screen, heading_font, "FOLLOW THE CLUES", NAVY, (500, 76))
            draw_text(
                screen,
                small_font,
                f"QUESTION {steps_taken + 1}  •  Drag your answer into the box",
                MUTED,
                (500, 119),
            )

            # Progress dots show completed clues without revealing the animal.
            for index in range(4):
                color = TEAL if index < steps_taken else (222, 224, 231)
                pygame.draw.circle(screen, color, (446 + index * 36, 160), 8)

            rounded_rect(screen, WHITE, pygame.Rect(145, 192, 710, 196), 28)
            draw_text(
                screen,
                heading_font,
                QUESTIONS[question_id]["prompt"],
                NAVY,
                (500, 265),
                max_width=650,
            )
            draw_text(
                screen,
                body_font,
                QUESTIONS[question_id]["hint"],
                MUTED,
                (500, 328),
                max_width=650,
            )

            zone_color = PALE_GREEN if feedback == "Correct!" else PALE_PINK if feedback == "Try again!" else PALE_BLUE
            rounded_rect(screen, zone_color, DROP_RECT, 20, border_color=(170, 190, 210), border_width=2)
            label = feedback if feedback else "DROP YES OR NO HERE"
            label_color = TEAL if feedback == "Correct!" else CORAL if feedback == "Try again!" else MUTED
            draw_text(screen, body_font, label, label_color, DROP_RECT.center)

            for answer, rect, color in (
                ("yes", YES_RECT, TEAL),
                ("no", NO_RECT, CORAL),
            ):
                if dragging == answer:
                    draw_rect = rect.copy()
                    draw_rect.center = mouse_pos
                else:
                    draw_rect = rect
                draw_button(
                    screen,
                    draw_rect,
                    answer.upper(),
                    button_font,
                    color,
                    hover=draw_rect.collidepoint(mouse_pos) and dragging is None,
                )
            draw_text(screen, small_font, "Drag a block upward to answer", MUTED, (500, 638))

        elif screen_name == "result":
            draw_confetti(screen, confetti)
            draw_button(screen, HOME_RECT, "HOME", small_font, NAVY, HOME_RECT.collidepoint(mouse_pos))
            rounded_rect(screen, WHITE, pygame.Rect(190, 74, 620, 550), 32)
            draw_text(screen, heading_font, "WOHHOOO!", CORAL, (500, 141))

            animal_data = ANIMALS[animal]
            pygame.draw.circle(screen, animal_data["color"], (500, 254), 73)
            draw_text(screen, animal_font, animal_data["icon"], WHITE, (500, 254))
            draw_text(screen, title_font, animal_data["label"], NAVY, (500, 365))
            draw_text(
                screen,
                body_font,
                animal_data["fact"],
                MUTED,
                (500, 427),
                max_width=500,
            )
            draw_text(
                screen,
                small_font,
                f"You followed {steps_taken} clue{'s' if steps_taken != 1 else ''}!",
                TEAL,
                (500, 479),
            )
            draw_button(
                screen,
                PLAY_AGAIN_RECT,
                "PLAY AGAIN",
                button_font,
                TEAL,
                PLAY_AGAIN_RECT.collidepoint(mouse_pos),
            )

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
