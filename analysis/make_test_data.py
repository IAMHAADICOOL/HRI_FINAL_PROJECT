"""Phase 5: makes INVENTED answers to test the analysis before the study.

These numbers are NOT results. They go to data/test/ and must never be mixed
with the real answers in data/.
"""

import csv
import os
import random

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST_FOLDER = os.path.join(PROJECT_FOLDER, "data", "test")
PEOPLE = 30
EMOTIONS = ["happy", "angry", "sad", "calm"]
CLIPS = ["happy_mild", "happy_strong", "angry_mild", "angry_strong",
         "sad_mild", "sad_strong", "calm_mild", "calm_strong",
         "neutral_slow", "neutral_towards"]
# Invented average ratings: (valence, arousal)
AVERAGES = {"happy": (7, 7), "angry": (3, 7), "sad": (3, 3), "calm": (6, 3), "neutral": (5, 4)}
CHANCE_CORRECT = 0.55


def random_rating(average, low, high):
    number = random.gauss(average, 1.5)
    number = round(number)
    number = max(low, number)
    number = min(high, number)
    return number


def write_csv(file_name, rows):
    columns = list(rows[0].keys())
    with open(file_name, "w", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main():
    random.seed(1)
    os.makedirs(TEST_FOLDER, exist_ok=True)
    answers = []
    people = []
    for number in range(PEOPLE):
        person = "test" + str(number)
        order = CLIPS.copy()
        random.shuffle(order)
        attention_position = random.randint(4, 8)
        # The last two people are invented "bad" participants, so that we can
        # see whether the exclusion rules work: one fails the attention check
        # and one answers much too fast.
        fails_check = number == PEOPLE - 2
        is_rushing = number == PEOPLE - 1
        # Some people always rate a bit higher or lower than others
        personal_style = random.gauss(0, 0.8)
        for index in range(len(order)):
            clip = order[index]
            shown = clip.split("_")[0]
            if shown != "neutral" and random.random() < CHANCE_CORRECT:
                chosen = shown
            else:
                chosen = random.choice(EMOTIONS)
            averages = AVERAGES[shown]
            attention = ""
            if index + 1 == attention_position:
                attention = "passed"
                if fails_check:
                    attention = "failed"
            seconds = random.uniform(12, 40)
            if is_rushing:
                seconds = random.uniform(2, 5)
            answer = {"participant": person, "position": index + 1, "clip": clip,
                      "emotion": chosen,
                      "valence": random_rating(averages[0] + personal_style, 1, 9),
                      "arousal": random_rating(averages[1] + personal_style, 1, 9),
                      "confidence": random_rating(6, 1, 9),
                      "seconds": round(seconds, 1), "attention": attention}
            answers.append(answer)

        row = {"participant": person, "age": random.randint(19, 60),
               "familiarity": random.randint(1, 5)}
        for item in range(1, 7):
            row["animacy_" + str(item)] = random_rating(3, 1, 5)
        for item in range(1, 6):
            row["likeability_" + str(item)] = random_rating(4, 1, 5)
        people.append(row)
    write_csv(os.path.join(TEST_FOLDER, "answers.csv"), answers)
    write_csv(os.path.join(TEST_FOLDER, "participants.csv"), people)
    print("Invented test answers saved in", TEST_FOLDER)


main()
