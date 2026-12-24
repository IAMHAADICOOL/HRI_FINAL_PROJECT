"""All texts and answer options of the survey are in this one file."""

EMOTIONS = ["happy", "angry", "sad", "calm"]

# All scales go from 1 to 9: (name, question, text at 1, text at 9, has pictures)
# The pictures are the Self-Assessment Manikin (SAM) in static/sam/
RATING_SCALES = [
    ("valence", "How pleasant is the robot's feeling?", "very unpleasant", "very pleasant", True),
    ("arousal", "How energetic is the robot's feeling?", "very calm, sleepy", "very excited, energetic", True),
    ("confidence", "How sure are you about the emotion you chose?", "not sure at all", "completely sure", False),
]

# Godspeed questionnaire (Bartneck et al., 2009), scales from 1 to 5:
# (name, word at 1, word at 5)
ANIMACY_ITEMS = [
    ("animacy_1", "Dead", "Alive"),
    ("animacy_2", "Stagnant", "Lively"),
    ("animacy_3", "Mechanical", "Organic"),
    ("animacy_4", "Artificial", "Lifelike"),
    ("animacy_5", "Inert", "Interactive"),
    ("animacy_6", "Apathetic", "Responsive"),
]
LIKEABILITY_ITEMS = [
    ("likeability_1", "Dislike", "Like"),
    ("likeability_2", "Unfriendly", "Friendly"),
    ("likeability_3", "Unkind", "Kind"),
    ("likeability_4", "Unpleasant", "Pleasant"),
    ("likeability_5", "Awful", "Nice"),
]

# The attention check is shown together with one of the ten clips
ATTENTION_QUESTION = "To show that you are reading the questions, please choose 'green' here."
ATTENTION_OPTIONS = ["red", "blue", "green", "yellow"]
ATTENTION_ANSWER = "green"
