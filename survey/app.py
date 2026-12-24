"""Phase 4: the online survey.

Start it with:  python3 survey/app.py
Open:           http://127.0.0.1:5000
Answers go to:  data/answers.csv (one row per clip) and
                data/participants.csv (one row per person)
"""

import csv
import os
import random
import secrets
import threading
import time

from flask import Flask, redirect, render_template, request, send_from_directory, session, url_for

import survey_questions

SURVEY_FOLDER = os.path.dirname(os.path.abspath(__file__))
PROJECT_FOLDER = os.path.dirname(SURVEY_FOLDER)
CLIPS_FOLDER = os.path.join(PROJECT_FOLDER, "output", "clips")
DATA_FOLDER = os.environ.get("SURVEY_DATA", os.path.join(PROJECT_FOLDER, "data"))
ANSWERS_FILE = os.path.join(DATA_FOLDER, "answers.csv")
PARTICIPANTS_FILE = os.path.join(DATA_FOLDER, "participants.csv")

CLIP_NAMES = ["happy_mild", "happy_strong", "angry_mild", "angry_strong",
              "sad_mild", "sad_strong", "calm_mild", "calm_strong",
              "neutral_slow", "neutral_towards"]

ANSWER_COLUMNS = ["participant", "position", "clip", "emotion", "valence", "arousal",
                  "confidence", "seconds", "attention"]
PARTICIPANT_COLUMNS = ["participant", "age", "familiarity",
                       "animacy_1", "animacy_2", "animacy_3", "animacy_4", "animacy_5", "animacy_6",
                       "likeability_1", "likeability_2", "likeability_3", "likeability_4",
                       "likeability_5"]

app = Flask(__name__)
# The key signs the cookies. Set SURVEY_KEY when the survey runs on a server,
# otherwise people lose their place whenever the server restarts.
app.secret_key = os.environ.get("SURVEY_KEY", secrets.token_hex(16))
file_lock = threading.Lock()


def add_row(file_name, columns, row):
    # Two people can press "Next" at the same moment. The lock makes the second
    # one wait, so their rows never get mixed.
    with file_lock:
        os.makedirs(DATA_FOLDER, exist_ok=True)
        is_new_file = not os.path.exists(file_name)
        with open(file_name, "a", newline="") as data_file:
            writer = csv.DictWriter(data_file, fieldnames=columns)
            if is_new_file:
                writer.writeheader()
            writer.writerow(row)


def is_number_between(text, lowest, highest):
    is_valid = False
    if text is not None and text.isdigit():
        number = int(text)
        is_valid = lowest <= number <= highest
    return is_valid


def read_clip_answers(form):
    # Returns the answers, or None when something is missing or not allowed
    answers = {}
    emotion = form.get("emotion")
    if emotion not in survey_questions.EMOTIONS:
        return None
    answers["emotion"] = emotion
    for scale in survey_questions.RATING_SCALES:
        name = scale[0]
        value = form.get(name)
        if not is_number_between(value, 1, 9):
            return None
        answers[name] = value
    return answers


def show_clip_page(title, message, with_attention, clip_token):
    page = render_template("clip.html", title=title, message=message,
                           emotions=survey_questions.EMOTIONS,
                           scales=survey_questions.RATING_SCALES,
                           with_attention=with_attention,
                           attention_question=survey_questions.ATTENTION_QUESTION,
                           attention_options=survey_questions.ATTENTION_OPTIONS,
                           clip_token=clip_token)
    return page


@app.route("/", methods=["GET", "POST"])
def consent():
    message = ""
    if request.method == "POST":
        if request.form.get("consent") == "yes":
            # Every person gets a random code and an own random clip order
            order = CLIP_NAMES.copy()
            random.shuffle(order)
            session.clear()
            session["participant"] = secrets.token_hex(4)
            session["order"] = order
            session["position"] = 0
            session["attention_position"] = random.randint(3, 7)
            next_page = redirect(url_for("practice"))
            return next_page
        message = "Please tick the box if you want to take part."
    page = render_template("consent.html", message=message)
    return page


@app.route("/practice", methods=["GET", "POST"])
def practice():
    if "participant" not in session:
        next_page = redirect(url_for("consent"))
        return next_page
    message = ""
    if request.method == "POST":
        answers = read_clip_answers(request.form)
        if answers is not None:
            # Practice answers are not saved
            next_page = redirect(url_for("clip"))
            return next_page
        message = "Please answer every question."
    page = show_clip_page("Practice clip", message, False, "practice")
    return page


@app.route("/clip", methods=["GET", "POST"])
def clip():
    if "participant" not in session:
        next_page = redirect(url_for("consent"))
        return next_page
    position = session["position"]
    if position >= len(CLIP_NAMES):
        next_page = redirect(url_for("final_questions"))
        return next_page

    if "clip_start" not in session:
        session["clip_start"] = time.time()
    clip_name = session["order"][position]
    with_attention = position == session["attention_position"]
    message = ""

    # The page sends back which position it was showing. If somebody presses
    # "Next" twice or uses the back button, the number is old and we ignore it.
    form_position = request.form.get("clip_token")
    if request.method == "POST" and form_position == str(position):
        answers = read_clip_answers(request.form)
        attention = ""
        attention_missing = False
        if with_attention:
            given_answer = request.form.get("attention")
            if given_answer is None:
                attention_missing = True
            elif given_answer == survey_questions.ATTENTION_ANSWER:
                attention = "passed"
            else:
                attention = "failed"
        if answers is not None and not attention_missing:
            seconds = time.time() - session["clip_start"]
            answers["participant"] = session["participant"]
            answers["position"] = position + 1
            answers["clip"] = clip_name
            answers["seconds"] = round(seconds, 1)
            answers["attention"] = attention
            add_row(ANSWERS_FILE, ANSWER_COLUMNS, answers)
            session["position"] = position + 1
            session.pop("clip_start")
            next_page = redirect(url_for("clip"))
            return next_page
        message = "Please answer every question."

    title = "Clip " + str(position + 1) + " of " + str(len(CLIP_NAMES))
    page = show_clip_page(title, message, with_attention, str(position))
    return page


@app.route("/final", methods=["GET", "POST"])
def final_questions():
    if "participant" not in session:
        next_page = redirect(url_for("consent"))
        return next_page
    if session["position"] < len(CLIP_NAMES):
        next_page = redirect(url_for("clip"))
        return next_page

    godspeed_items = survey_questions.ANIMACY_ITEMS + survey_questions.LIKEABILITY_ITEMS
    message = ""
    if request.method == "POST":
        row = {"participant": session["participant"]}
        all_valid = True
        for item in godspeed_items:
            name = item[0]
            row[name] = request.form.get(name)
            if not is_number_between(row[name], 1, 5):
                all_valid = False
        row["familiarity"] = request.form.get("familiarity")
        if not is_number_between(row["familiarity"], 1, 5):
            all_valid = False
        row["age"] = request.form.get("age")
        if not is_number_between(row["age"], 18, 120):
            all_valid = False
        if all_valid:
            add_row(PARTICIPANTS_FILE, PARTICIPANT_COLUMNS, row)
            session.clear()
            next_page = redirect(url_for("debrief"))
            return next_page
        message = "Please answer every question. You must be at least 18 to take part."
    page = render_template("final.html", items=godspeed_items, message=message)
    return page


@app.route("/debrief")
def debrief():
    page = render_template("debrief.html")
    return page


@app.route("/video/<token>")
def video(token):
    # The address only says "practice" or the position number. The real file
    # name contains the emotion, so people must never see it.
    clip_name = None
    if token == "practice":
        clip_name = "practice"
    elif token.isdigit() and "order" in session and int(token) < len(CLIP_NAMES):
        clip_name = session["order"][int(token)]
    if clip_name is None:
        return "Video not found", 404
    video_file = send_from_directory(CLIPS_FOLDER, clip_name + ".mp4", max_age=0)
    return video_file


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
