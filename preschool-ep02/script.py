"""Preschool Episode 2: 'Before & After with Little Sprout!' (IvySprouts Curriculum Lesson 2).
Uses the 3D Little Sprout mascot with bright, joyful animations for ages 2-5."""
import re

CHAPTERS = [
    ("intro",  "Meet Little Sprout",  (0.42, 0.92, 0.56)),
    ("snack",  "Snack Time",          (0.35, 0.86, 1.00)),
    ("nature", "Nature Magic",        (1.00, 0.78, 0.28)),
    ("bed",    "Bedtime & Yay!",      (1.00, 0.52, 0.78)),
]

SCENES = [
("s00", "intro", """Hi friends! I'm Little Sprout! [c1] Welcome back to Ivy Sprouts! [c2] Today we are learning two magic words: Before, and After! [c3] Before means what happens earlier. After means what happens later! [c4] Ready to play our Before and After game? Let's go!"""),

("s01", "snack", """Let's get ready for a yummy snack! [c1] Look at these two pictures: washing our hands with sparkly soap bubbles, and taking a big crunchy bite of a red apple. [c2] What do we do BEFORE we eat our apple? [c3] Yes! We wash our hands with soap and water BEFORE we eat! Scrub, scrub, scrub! [c4] And what do we do AFTER our hands are squeaky clean? [c5] Crunch! We eat our yummy red apple AFTER washing our hands! Before eating, wash hands. After washing, snack time!"""),

("s02", "nature", """Now let's look at nature magic! [c1] Look at a wiggly green caterpillar and a bright fluttering butterfly. [c2] Which one comes BEFORE the butterfly? Point to it! [c3] You got it! The wiggly green caterpillar comes BEFORE the butterfly! [c4] Now try one more! Look at a big blue rain cloud and a giant colorful rainbow. [c5] What comes AFTER the rain? [c6] Hooray! The shining rainbow comes AFTER the rain! Caterpillar before butterfly. Rainbow after rain!"""),

("s03", "bed", """Last one, super detective! It's bedtime! [c1] Before we hop into our cozy bed, what do we do with our toothbrush? [c2] Yes! We brush our teeth BEFORE bed! Brush, brush, brush! [c3] And AFTER we brush our teeth, we snuggle under the stars for sweet dreams! [c4] Yay! You mastered Before and After with Little Sprout! You are a super Ivy Sprouts learner!"""),
]


def clean(text):
    return re.sub(r"\s+", " ", re.sub(r"\[c\d+\]", "", text)).strip()
