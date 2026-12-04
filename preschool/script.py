"""Preschool example script: 'First, Next & Last with Ivy!' (IvySprouts Curriculum Lesson 1).
Short, joyful, interactive scenes for ages 2-5 with [cN] visual cue markers."""
import re

CHAPTERS = [  # bright, cheerful preschool palette
    ("intro",  "Meet Ivy",          (0.35, 0.85, 1.00)),
    ("garden", "Grow a Flower",     (0.42, 0.92, 0.50)),
    ("game",   "Your Turn!",        (1.00, 0.78, 0.28)),
    ("outro",  "Super Learner!",    (1.00, 0.52, 0.78)),
]

SCENES = [
("s00", "intro", """Hi friends! I'm Ivy! [c1] Welcome to Ivy Sprouts! [c2] Today we are going to play a super fun game called First, Next, and Last. [c3] Every big adventure has an order: what happens first, what happens next, and what happens last! [c4] Are you ready to learn together? Let's grow!"""),

("s01", "garden", """Let's grow a giant flower together! [c1] Watch closely! [c2] First, we plant a tiny brown seed deep in the cozy soil. That comes first! [c3] Next, we pour sparkly blue water from our watering can, and the warm golden sun shines down. That comes next! [c4] And last, pop! Up shoots a tall green stem and a big bright flower! [c5] Let's say it together: First, plant the seed. Next, add water and sun. Last, watch the flower bloom!"""),

("s02", "game", """Now it's your turn to be the detective! [c1] Look at these three pictures for getting ready to play: cozy striped socks, bright red sneakers, and a sunny playground slide. [c2] Hmm, which one comes FIRST? Point to it! [c3] Yes! You put on your socks first! [c4] Great job! Now what comes NEXT? [c5] You got it! Put on your red sneakers next! [c6] And what comes LAST? [c7] Hooray! Running outside to play on the slide comes last! First socks, next shoes, last playtime!"""),

("s03", "outro", """You are amazing! Let's try one quick two-step game together right now! [c1] First, touch your nose! Boop! [c2] Next, give yourself a big clap! Clap, clap, clap! [c3] Yay! You followed two steps in order: first, next, and last! [c4] You are a super Ivy Sprouts learner. Can't wait to play again!"""),
]


def clean(text):
    return re.sub(r"\s+", " ", re.sub(r"\[c\d+\]", "", text)).strip()


if __name__ == "__main__":
    tot = 0
    for sid, ch, tx in SCENES:
        c = clean(tx); tot += len(c)
        print(f"{sid:4s} {ch:8s} {len(c.split()):3d} words  {len(c):4d} chars")
    print("total chars:", tot)
