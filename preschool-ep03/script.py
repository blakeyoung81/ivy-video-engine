"""Preschool Episode 3: 'Little Sprout's Super Adventure!' (IvySprouts Curriculum Lesson 3).
Fast-paced, ultra-animated, interactive preschool adventure for ages 2-5:
Shapes Express, Silly Animal Counting (1-5), Color Mixing Magic, Opposites Playground, and Feelings & Dance Party!"""
import re

CHAPTERS = [
    ("intro",     "Blastoff Welcome!",    (0.45, 0.95, 0.56)),
    ("shapes",    "Shape Hunt Express",   (1.00, 0.78, 0.25)),
    ("count",     "Count Silly Animals",  (0.35, 0.86, 1.00)),
    ("colors",    "Color Mixing Magic",   (1.00, 0.48, 0.78)),
    ("opposites", "Opposites Playground", (0.72, 0.56, 1.00)),
    ("dance",     "Feelings Dance Party", (1.00, 0.84, 0.30)),
]

SCENES = [
("s00", "intro", """Whoa! Hi friends! I'm Little Sprout! [c1] Welcome to Ivy Sprouts! [c2] Give me three big claps! Clap, clap, clap! Yay! [c3] Today we are going on a Super Adventure! We're playing with shapes, silly animals, magic colors, opposites, and a dance party! [c4] Put on your adventure shoes! Three, two, one... blast off!"""),

("s01", "shapes", """Choo-choo! Here comes the Shape Express! [c1] Look! A round orange CIRCLE, spinning like a sunny beach ball! [c2] Next is a pointy yellow TRIANGLE, with one, two, three corners, just like a yummy pizza slice! [c3] Here's a bouncy blue SQUARE, with four equal sides like a birthday present! [c4] And a sparkly golden STAR twinkling in the sky! [c5] Quick game! Which shape has THREE pointy corners? Point to it! Three... two... one... [c6] TRIANGLE! Woohoo! You found the triangle!"""),

("s02", "count", """Now let's count silly animals from one to five! Count out loud with me! [c1] ONE! One yellow duck splashing in a puddle! Quack, quack! [c2] TWO! Two pink bunnies hopping high! Hop, hop! [c3] THREE! Three orange fish blowing bubbles! Bloop, bloop, bloop! [c4] FOUR! Four purple butterflies flapping their wings! Flutter, flutter! [c5] FIVE! Five golden stars zooming across the sky! [c6] Let's count them super fast! One, two, three, four, five! High five, friend!"""),

("s03", "colors", """Abracadabra! Welcome to my Color Mixing Magic Pot! [c1] Splash in bright RED! Splash in sunny YELLOW! Stir, stir, stir... POP! [c2] Red plus yellow makes ORANGE, like a juicy orange! [c3] Now let's mix bright RED and cool BLUE! Swirl, swirl, swirl... POP! [c4] Red plus blue makes PURPLE, like yummy purple grapes! [c5] Mystery mix time! What happens when we mix BLUE and YELLOW? Shout it out! Three... two... one... [c6] GREEN! Just like me, Little Sprout! Hooray!"""),

("s04", "opposites", """Time for the Opposites Playground! Act them out with me! [c1] Stomp your feet like a BIG blue elephant! Stomp, stomp! Now squeak like a SMALL pink mouse! Squeak, squeak! Big and small! [c2] Now zoom super FAST like a red rocket ship! Whoosh! [c3] Now crawl super SLOW like a sleepy green turtle! Fast and slow! [c4] Last one! Reach way UP high like a rainbow hot-air balloon! [c5] Now float gently DOWN like a parachute! Up and down! You're amazing!"""),

("s05", "dance", """Before we finish, let's play the Feelings Freeze Dance! [c1] Show me your biggest HAPPY smile! Jump, jump, jump! [c2] Now wiggle and make a goofy SILLY face! Wiggle, wiggle, wiggle! [c3] Now let's feel CALM together. Watch the magic rainbow bubble and take a slow belly breath... breathe in... and breathe out! Ah, so calm! [c4] Now it's Celebration Dance Party time! Hop and dance with Little Sprout! [c5] You learned shapes, counting, magic colors, opposites, and feelings! [c6] You are a super Ivy Sprouts explorer! See you next adventure! Bye-bye!"""),
]


def clean(text):
    return re.sub(r"\s+", " ", re.sub(r"\[c\d+\]", "", text)).strip()


if __name__ == "__main__":
    tot = 0
    for sid, ch, tx in SCENES:
        c = clean(tx); tot += len(c)
        print(f"{sid:4s} {ch:10s} {len(c.split()):4d} words  {len(c):5d} chars")
    print("total chars:", tot, "est mins:", round(tot / 820, 1))
