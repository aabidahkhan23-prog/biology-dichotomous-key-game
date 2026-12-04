# The Great Biology Key Quest

A colorful, mouse-driven Pygame game that teaches players to identify animals
with a dichotomous key. Follow the two-choice clues to discover an eagle,
penguin, frog, bat, or dolphin.

## Install

Use Python 3.9 or newer. Install Pygame with:

```bash
python -m pip install pygame
```

## Run

From this directory, start the game with:

```bash
python main.py
```

On the home screen, choose **HOW TO PLAY** for the instructions or **START** to
begin. Drag each YES or NO block into the answer box. A wrong answer lets you
retry the same clue; completing the key reveals the animal. Use the **HOME**
button or press Escape to return home, or choose **PLAY AGAIN** after a reveal.

Background music is optional. If you place `funky_music.ogg`,
`funky_music.mp3`, or `funky_music.wav` next to `main.py`, the game will try to
play it; missing or unavailable music does not prevent the game from running.

## Play in a web browser

Open [`web/index.html`](web/index.html) in a browser to play the browser version.
To publish it with GitHub Pages, push the project to the `main` branch. The
included workflow deploys the contents of `web/`; after its first successful
run, the game will be available at:

<https://aabidahkhan23-prog.github.io/biology-dichotomous-key-game/>

If GitHub Pages is not enabled for the repository, open **Settings → Pages**,
choose **GitHub Actions** as the build and deployment source, and rerun the
**Deploy biology key game** workflow.
