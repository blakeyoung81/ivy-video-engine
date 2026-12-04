"""Preschool Episode 5: 'RUN WITH LITTLE SPROUT! — Don't-Stop-Moving 3D Challenge!' (Danny Go!-style!)
Continuous 3D animated GPU corridor with floating 3D energy orbs, alternating running stride,
and non-stop choreographed jumps, ducks, dodges, color grabs, and turbo rocket boost!"""
import re

CHAPTERS = [
    ("run",   "Start Running!",     (0.30, 0.86, 1.00)),
    ("jump",  "Jump & Duck!",       (1.00, 0.72, 0.25)),
    ("dodge", "Dodge & Grab Orbs!", (1.00, 0.42, 0.78)),
    ("turbo", "Turbo Boost Dance!", (0.45, 0.96, 0.58)),
]

SCENES = [
("s00", "run", """Let's GO! Start running in place with Little Sprout! [c1] Pump those arms! Lift those knees! Welcome to the Ivy Sprouts Don't-Stop-Moving Challenge! [c2] We're racing down the glowing 3D energy tunnel — keep your feet moving fast! [c3] Watch out ahead! Here come our first surprises! Ready? Keep running!"""),

("s01", "jump", """Whoa! Giant RED APPLES rolling straight toward us! Let's count and JUMP over them! [c1] One... JUMP! [c2] Two... JUMP! [c3] Three... JUMP! Woohoo! Three red apples! [c4] Now look UP! Rainbow BUTTERFLIES swooping overhead! B for Butterfly! Get ready to DUCK LOW! [c5] DUCK! Duck down low! [c6] Awesome! Pop back up and keep running!"""),

("s02", "dodge", """Quack, quack! Silly yellow DUCKLINGS waddling down the track! Let's dodge around them! [c1] Dodge LEFT! [c2] Now dodge RIGHT! [c3] One more — dodge LEFT! You're super fast! [c4] Now reach out and grab the glowing color orbs! [c5] Grab YELLOW! Grab BLUE! Grab PINK! [c6] Boom, boom, boom! Look at those magic sparks!"""),

("s03", "turbo", """TURBO TIME! Here comes our shiny blue ROCKET SHIP! Run super-duper FAST! [c1] Count down with me! Five... four... three... two... one... TURBO BLAST OFF! [c2] Woohoo! Rainbow hyper-speed! Keep running! [c3] And... FREEZE! Hold your silly statue pose! [c4] Now DANCE IT OUT! Jump, wiggle, and celebrate! [c5] You ran, jumped, ducked, dodged, counted, and burned so much energy with Little Sprout! High five, super runner! Bye-bye!"""),
]


def clean(text):
    return re.sub(r"\s+", " ", re.sub(r"\[c\d+\]", "", text)).strip()


if __name__ == "__main__":
    tot = 0
    for sid, ch, tx in SCENES:
        c = clean(tx); tot += len(c)
        print(f"{sid:4s} {ch:10s} {len(c.split()):4d} words  {len(c):5d} chars")
    print("total chars:", tot, "est mins:", round(tot / 850, 1))
