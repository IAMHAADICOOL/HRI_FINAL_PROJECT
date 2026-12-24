"""Phase 5: the statistics from the proposal.

python analysis/analyse.py          real answers in data/
python analysis/analyse.py --test   invented answers in data/test/
"""

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEATURE_FILE = os.path.join(PROJECT_FOLDER, "output", "motion_features.csv")
SHOWN = ["happy", "angry", "sad", "calm", "neutral"]
CHOSEN = ["happy", "angry", "sad", "calm"]
CHANCE = 0.25
CLIPS_PER_PERSON = 10
# Watching a clip takes 8 seconds, so a faster answer means it was not watched
SHORTEST_ANSWER = 8.0


def exclude_people(answers, participants):
    # Rules fixed before the data collection: a person is removed when the
    # survey was not finished, the attention check failed, or more than half of
    # the answers were rushed.
    keep = []
    for person, person_answers in answers.groupby("participant"):
        finished = len(person_answers) == CLIPS_PER_PERSON
        in_final_part = person in participants["participant"].values
        passed = "passed" in person_answers["attention"].values
        rushed = person_answers["seconds"] < SHORTEST_ANSWER
        rushed_share = rushed.mean()
        if finished and in_final_part and passed and rushed_share <= 0.5:
            keep.append(person)
        else:
            print("  removed", person, "| finished:", finished and in_final_part,
                  "| attention passed:", passed, "| rushed answers:", round(rushed_share, 2))
    kept_answers = answers[answers["participant"].isin(keep)].copy()
    kept_participants = participants[participants["participant"].isin(keep)].copy()
    return kept_answers, kept_participants


def test_recognition(answers):
    # RQ1 / H1: is each emotion recognised more often than 25%?
    rows = []
    for emotion in SHOWN[:4]:
        shown = answers[answers["shown"] == emotion]
        correct = shown["emotion"] == emotion
        hits = int(correct.sum())
        total = len(shown)
        test = stats.binomtest(hits, total, CHANCE, alternative="greater")
        interval = stats.binomtest(hits, total, CHANCE).proportion_ci(0.95)
        row = {"emotion": emotion, "correct": hits, "answers": total,
               "hit_rate": hits / total, "ci_low": interval.low, "ci_high": interval.high,
               "p_value": test.pvalue}
        rows.append(row)
    table = pd.DataFrame(rows)
    return table


def draw_confusion(answers, file_name, is_test):
    counts = pd.crosstab(answers["shown"], answers["emotion"])
    counts = counts.reindex(index=SHOWN, columns=CHOSEN, fill_value=0)
    totals = counts.sum(axis=1)
    percent = counts.div(totals, axis=0) * 100

    figure, axis = plt.subplots(figsize=(6.5, 5.5))
    axis.imshow(percent, cmap="Blues", vmin=0, vmax=100)
    for row in range(len(SHOWN)):
        for column in range(len(CHOSEN)):
            value = percent.iloc[row, column]
            text_color = "black"
            if value > 55:
                text_color = "white"
            axis.text(column, row, str(round(value)) + "%", ha="center", va="center",
                      color=text_color)
    axis.set_xticks(range(len(CHOSEN)), CHOSEN)
    axis.set_yticks(range(len(SHOWN)), SHOWN)
    axis.set_xlabel("emotion chosen")
    axis.set_ylabel("emotion shown")
    title = "Emotion shown and emotion chosen"
    if is_test:
        title = "INVENTED TEST DATA - not a result\n" + title
    axis.set_title(title)
    figure.tight_layout()
    figure.savefig(file_name, dpi=150)
    plt.close(figure)
    return counts


def fit_rating_model(answers, rating):
    # RQ2 / H2 and H3: which motion features change the rating?
    # Every person uses the scale a bit differently, so the mixed model gives
    # each person an own starting level: that is the "random intercept".
    # The features were turned into z-scores, so their numbers can be compared.
    formula = rating + " ~ speed_z + acceleration_z + approach_z"
    model = smf.mixedlm(formula, answers, groups=answers["participant"])
    result = model.fit()
    if not result.converged:
        print("  WARNING: the model for", rating, "did not converge, do not report its numbers")
    intervals = result.conf_int()
    rows = []
    for name in ["speed_z", "acceleration_z", "approach_z"]:
        row = {"rating": rating, "feature": name, "effect": result.params[name],
               "ci_low": intervals.loc[name, 0], "ci_high": intervals.loc[name, 1],
               "p_value": result.pvalues[name]}
        rows.append(row)
    table = pd.DataFrame(rows)
    return table


def cronbach_alpha(items):
    # Do the items of one questionnaire scale measure the same thing?
    # alpha = k / (k - 1) * (1 - sum of item variances / variance of the sum)
    number_of_items = items.shape[1]
    item_variances = items.var(axis=0, ddof=1).sum()
    sum_variance = items.sum(axis=1).var(ddof=1)
    factor = number_of_items / (number_of_items - 1)
    alpha = factor * (1 - item_variances / sum_variance)
    return alpha


def add_z_score(table, column, new_column):
    mean = table[column].mean()
    deviation = table[column].std()
    table[new_column] = (table[column] - mean) / deviation


def main():
    is_test = "--test" in sys.argv
    data_folder = os.path.join(PROJECT_FOLDER, "data")
    result_folder = os.path.join(PROJECT_FOLDER, "output", "results")
    if is_test:
        print("*** INVENTED TEST DATA - these numbers are not results ***")
        data_folder = os.path.join(data_folder, "test")
        result_folder = os.path.join(PROJECT_FOLDER, "output", "results_test")
    answers_file = os.path.join(data_folder, "answers.csv")
    participants_file = os.path.join(data_folder, "participants.csv")
    if not os.path.exists(answers_file) or not os.path.exists(participants_file):
        print("No answers found in", data_folder)
        sys.exit(1)
    os.makedirs(result_folder, exist_ok=True)

    text_columns = {"participant": str}
    answers = pd.read_csv(answers_file, dtype=text_columns)
    participants = pd.read_csv(participants_file, dtype=text_columns)
    print("People who started:", answers["participant"].nunique())
    answers, participants = exclude_people(answers, participants)
    print("People used in the analysis:", len(participants))
    if len(participants) < 2:
        print("Not enough people for the statistics yet.")
        sys.exit(1)

    features = pd.read_csv(FEATURE_FILE)
    add_z_score(features, "mean_speed", "speed_z")
    add_z_score(features, "mean_acceleration", "acceleration_z")
    add_z_score(features, "approach", "approach_z")
    print("\nHow similar are the features? (correlation, close to 1 or -1 = hard to separate)")
    print(features[["speed_z", "acceleration_z", "approach_z"]].corr().round(2))
    features = features.rename(columns={"emotion": "shown"})
    answers = answers.merge(features, on="clip")

    print("\nRQ1: recognition against 25% chance")
    recognition = test_recognition(answers)
    print(recognition.round(4).to_string(index=False))
    recognition.to_csv(os.path.join(result_folder, "recognition.csv"), index=False)
    figure_file = os.path.join(result_folder, "confusion_matrix.png")
    counts = draw_confusion(answers, figure_file, is_test)
    print("\nConfusion matrix (rows = shown, columns = chosen)")
    print(counts)

    print("\nRatings per clip")
    summary = answers.groupby("clip")[["valence", "arousal", "confidence"]].agg(["mean", "std"])
    print(summary.round(2))
    summary.to_csv(os.path.join(result_folder, "ratings.csv"))

    print("\nRQ2: linear mixed models (effect of +1 standard deviation of the feature)")
    arousal_effects = fit_rating_model(answers, "arousal")
    valence_effects = fit_rating_model(answers, "valence")
    effects = pd.concat([arousal_effects, valence_effects])
    print(effects.round(4).to_string(index=False))
    effects.to_csv(os.path.join(result_folder, "feature_effects.csv"), index=False)

    print("\nGodspeed scales (1 to 5) and BB-8 familiarity")
    for scale in ["animacy", "likeability"]:
        names = []
        for column in participants.columns:
            if column.startswith(scale):
                names.append(column)
        items = participants[names]
        person_scores = items.mean(axis=1)
        alpha = cronbach_alpha(items)
        print(" ", scale, "mean", round(person_scores.mean(), 2), "SD", round(person_scores.std(), 2),
              "Cronbach's alpha", round(alpha, 2))

    # Bias check: do people who know BB-8 well recognise more emotions?
    emotional = answers[answers["shown"] != "neutral"].copy()
    emotional["correct"] = emotional["shown"] == emotional["emotion"]
    person_hits = emotional.groupby("participant")["correct"].mean()
    familiarity = participants.set_index("participant")["familiarity"]
    familiarity = familiarity.loc[person_hits.index]
    correlation = stats.spearmanr(familiarity, person_hits)
    print("  familiarity and hit rate: Spearman rho", round(correlation.statistic, 2),
          "p", round(correlation.pvalue, 3))
    print("\nTables and figure saved in", result_folder)


main()
