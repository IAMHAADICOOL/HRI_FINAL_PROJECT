"""Phase 4 check: plays a participant from start to end and checks the saved answers.

Run:  python3 survey/test_survey.py   (uses a temporary folder, not the real data)
"""

import csv
import os
import tempfile

temporary_folder = tempfile.mkdtemp()
os.environ["SURVEY_DATA"] = temporary_folder

import app
import survey_questions


def read_rows(file_name):
    with open(file_name) as csv_file:
        reader = csv.DictReader(csv_file)
        rows = list(reader)
    return rows


def play_participant():
    client = app.app.test_client()

    # All 18 SAM pictures must be there
    for scale_name in ["valence", "arousal"]:
        for number in range(1, 10):
            picture = client.get("/static/sam/" + scale_name + "-" + str(number) + ".svg")
            assert picture.status_code == 200

    # Skipping the consent page must not work
    response = client.get("/clip")
    assert response.status_code == 302
    client.post("/", data={})
    with client.session_transaction() as session:
        assert "participant" not in session

    client.post("/", data={"consent": "yes"})
    answers = {"emotion": "happy", "valence": "7", "arousal": "8", "confidence": "5"}
    client.post("/practice", data=answers)

    # Sending an incomplete answer without opening the page must not crash
    response = client.post("/clip", data={"clip_token": "0"})
    assert response.status_code == 200

    saw_attention = 0
    for position in range(10):
        page = client.get("/clip").get_data(as_text=True)
        # The page must not give the emotion of the clip away
        for clip_name in app.CLIP_NAMES:
            assert clip_name not in page
        video = client.get("/video/" + str(position))
        assert video.status_code == 200

        form = answers.copy()
        form["clip_token"] = str(position)
        # An impossible rating must be refused
        wrong_form = form.copy()
        wrong_form["valence"] = "10"
        response = client.post("/clip", data=wrong_form)
        assert response.status_code == 200
        # "none" is not one of the four emotions, so it must be refused too
        wrong_form = form.copy()
        wrong_form["emotion"] = "none"
        response = client.post("/clip", data=wrong_form)
        assert response.status_code == 200
        if survey_questions.ATTENTION_QUESTION[:20] in page:
            saw_attention = saw_attention + 1
            form["attention"] = survey_questions.ATTENTION_ANSWER
        response = client.post("/clip", data=form)
        assert response.status_code == 302
        # Pressing "Next" twice must not save the answer twice
        client.post("/clip", data=form)
    assert saw_attention == 1

    final_form = {"age": "25", "familiarity": "3"}
    for item in survey_questions.ANIMACY_ITEMS + survey_questions.LIKEABILITY_ITEMS:
        final_form[item[0]] = "4"
    too_young = final_form.copy()
    too_young["age"] = "17"
    response = client.post("/final", data=too_young)
    assert response.status_code == 200
    response = client.post("/final", data=final_form)
    assert response.status_code == 302
    response = client.get("/debrief")
    assert response.status_code == 200


def main():
    people = 5
    for person in range(people):
        play_participant()
    answers = read_rows(app.ANSWERS_FILE)
    participants = read_rows(app.PARTICIPANTS_FILE)
    assert len(answers) == 10 * people
    assert len(participants) == people

    orders = []
    for start in range(0, len(answers), 10):
        order = []
        for row in answers[start:start + 10]:
            order.append(row["clip"])
        assert sorted(order) == sorted(app.CLIP_NAMES)
        orders.append(order)
    assert orders[0] != orders[1]
    print("Survey test passed:", len(answers), "answers from", people, "test people")


main()
