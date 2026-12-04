"""Preschool Episode 4: 'Little Sprout's Living 3D World!' (IvySprouts Immersive Spark Adventure).
Rich 3D Pixar/Nintendo game-like worlds where OpenGL GPU sparks swirl and bring real 3D items to life!"""
import re

CHAPTERS = [
    ("meadow",    "Enchanted Meadow",    (0.45, 0.95, 0.56)),
    ("pond",      "Crystal Pond",        (0.35, 0.88, 1.00)),
    ("treehouse", "Rainbow Treehouse",   (1.00, 0.72, 0.30)),
    ("twilight",  "Starry Valley Blast", (0.78, 0.56, 1.00)),
]

SCENES = [
("s00", "meadow", """Whoa! Look around, friend! We stepped right inside Little Sprout's magical 3D meadow! [c1] Watch my magic sparks! Let's bring something colorful to life! Wiggle your fingers... three, two, one... SPARKLE! [c2] Ooh! A rainbow BUTTERFLY! Look at her shimmering wings fluttering through the flowers! [c3] Butterfly starts with the letter B! Buh, buh, butterfly! Can you flap your arms like a butterfly? Flap, flap, flap! Yay!"""),

("s01", "pond", """Splash! Now we're at the Sparkling Crystal Pond! [c1] Let's wake up a new friend on the lily pads with our golden sparks! Ready? Three, two, one... POOF! [c2] Quack, quack! ONE sunny yellow DUCKLING! [c3] Wait — let's make MORE with our magic sparks! Count with me! ONE duckling... TWO ducklings... THREE happy yellow ducklings! [c4] One, two, three! Quack, quack, quack! You counted to three in our living pond!"""),

("s02", "treehouse", """Welcome inside my cozy Rainbow Treehouse! [c1] I'm hungry for a crunchy, healthy snack! Let's spark it to life right on the floor! Three, two, one... SHINE! [c2] Crunch! A shiny RED APPLE! [c3] What color is this yummy apple? Shout it out! Three... two... one... [c4] RED! Bright ruby RED, with a fresh green leaf on top! Apple starts with the letter A! Ah, ah, apple! Mmm, delicious!"""),

("s03", "twilight", """Look up! Now we're in Starry Firefly Valley at twilight! [c1] Let's spark one last giant surprise into the starry sky! Ready? Three, two, one... WHOOSH! [c2] A super shiny BLUE ROCKET SHIP! [c3] Let's count down together and blast it into the stars! Five... four... three... two... one... BLAST OFF! [c4] Woohoo! Look at all the rainbow fireworks! You discovered B for Butterfly, counting one-two-three Ducklings, red A for Apple, and our blasting Rocket! [c5] You are an Ivy Sprouts Magic Explorer! See you next adventure! Bye-bye!"""),
]


def clean(text):
    return re.sub(r"\s+", " ", re.sub(r"\[c\d+\]", "", text)).strip()


if __name__ == "__main__":
    tot = 0
    for sid, ch, tx in SCENES:
        c = clean(tx); tot += len(c)
        print(f"{sid:4s} {ch:10s} {len(c.split()):4d} words  {len(c):5d} chars")
    print("total chars:", tot, "est mins:", round(tot / 820, 1))
