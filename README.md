# Can a Faceless Robot Show How It Feels?

Recognising emotion from the motion of BB-8 in simulation.

Human-Robot Interaction, FER, University of Zagreb, winter semester 2026/27
Juan Diego Castillo Amaya, Jan Soler, Mohammad Haadi Akhter, Pablo Padilla Roca

BB-8 has no face and no voice. In this project it shows **happy, angry, sad and calm** in the Webots simulator
using only motion. People watch short clips in a survey, choose the emotion they see and rate it. The statistics
then tell us which emotions are recognised and which motion features matter.

## Contents

1. [Quick start](#1-quick-start)
2. [Progress by date](#2-progress-by-date)
3. [How the parts work together](#3-how-the-parts-work-together)
4. [Set-up](#4-set-up)
5. [Watch a motion live](#5-watch-a-motion-live)
6. [Generate the videos](#6-generate-the-videos)
7. [Change a motion](#7-change-a-motion)
8. [Run the survey](#8-run-the-survey)
9. [Run the analysis](#9-run-the-analysis)
10. [What is in each file](#10-what-is-in-each-file)
11. [What is in the data tables](#11-what-is-in-the-data-tables)
12. [Problems and solutions](#12-problems-and-solutions)
13. [Points for the report](#13-points-for-the-report)
14. [Sources and licences](#14-sources-and-licences)

## 1. Quick start

After the [set-up](#4-set-up), open a terminal **in the project folder** and run:

```bash
source .venv/bin/activate
```

Do this once in every new terminal. Then:

| I want to... | Command |
|---|---|
| watch one motion live | `BB8_CLIP=happy_strong ~/webots/webots simulation/worlds/bb8_emotions.wbt` |
| record all videos | `python scripts/record_clips.py` |
| record one video | `python scripts/record_clips.py sad_mild` |
| measure and draw the motions | `python scripts/motion_features.py` |
| make the side-by-side video | `python scripts/make_showreel.py` |
| start the survey | `python survey/app.py`, then open http://127.0.0.1:5000 |
| check the survey automatically | `python survey/test_survey.py` |
| try the analysis with invented data | `python analysis/make_test_data.py`, then `python analysis/analyse.py --test` |
| analyse the real answers | `python analysis/analyse.py` |

The finished videos are already in `output/clips/`, so nothing has to be recorded just to see them.

## 2. Progress by date

Last update: **24 December 2026**. The weeks and activities are from the time plan in the proposal.

| Week starting | Planned | State | What was done / what is missing |
|---|---|---|---|
| 7 Dec | **Milestone:** proposal; Webots set-up | done | Final proposal and slides saved on 14 Dec. Webots was installed on 24 Dec. |
| 14 Dec | Controller; design of the four emotions | done | Finished on 24 Dec. |
| 21 Dec - 4 Jan | Record clips; build survey | done, review open | Clips recorded and survey working on 24 Dec. The team still has to review the motions together. |
| 4 Jan | Pilot with 3 people; fix motions | to do | |
| 11 Jan | **Milestone:** mid-project check; start data collection | to do | The survey must be online by then. |
| 18 Jan | Data collection | to do | Goal: about 30 people. |
| 25 Jan | Analysis; draft report | to do | The scripts are ready and were tested with invented data. |
| 1 Feb | **Milestone:** final report, video and presentation | to do | |

**Finished on 24 December**

- Webots scene with a fixed camera, floor, light and start pose
- Controller, 8 emotion clips, 2 neutral clips and 1 practice clip
- Measured motion features, figures and the side-by-side video
- Survey with consent, practice, random order, SAM pictures, attention check, Godspeed scales and debrief
- Analysis scripts, tested with invented answers

**Open tasks**

- [x] Put the project on GitHub (24 Dec)
- [ ] Watch all clips as a team and agree on the motions
- [ ] Slides 10 and 11: remove the fifth answer "none"
- [ ] Consent page: add a contact name and e-mail address
- [ ] Ask the lecturer whether the study needs an ethics approval
- [ ] Pilot with 3 people (from 4 Jan)
- [ ] Freeze the motions, questions and exclusion rules
- [ ] Put the survey online (before 11 Jan)
- [ ] Collect the answers of about 30 people
- [ ] Run the analysis on the real answers
- [ ] Report, video and presentation (week of 1 Feb)

There are **no study results yet**. The scripts can make invented answers for testing, in `data/test/` and
`output/results_test/`. These two folders are not on GitHub.

## 3. How the parts work together

```text
emotion_config.py  ->  Webots controller  ->  videos  ->  survey  ->  answers  ->  analysis
 (all numbers)          (moves BB-8)     \                                          /
                                          ->  motion logs  ->  motion features  ---
```

The controller repeats four steps, 125 times per second:

1. Read the wanted speed, direction and head angle for this moment.
2. Limit how fast these values may change (acceleration and turning speed).
3. Send them to the three motors: body pitch (rolling), body yaw (turning) and head yaw (looking).
4. Measure what BB-8 really did and write it into the log.

### The motions

| Emotion | Speed | Path | Head |
|---|---|---|---|
| Happy | fast, rises and falls smoothly | loops that move towards the viewer | looks around |
| Angry | sudden charges with stops | straight at the viewer | locked on the viewer, jitters |
| Sad | slow and gentle | turns its back and drifts away | turned away |
| Calm | slow and very smooth | wide arcs from side to side | slow sweep |
| Neutral | constant | straight, across the view or towards the viewer | looks forward |

Each emotion has a `mild` and a `strong` version. For sad, "strong" means even slower.

The clip names are: `happy_mild`, `happy_strong`, `angry_mild`, `angry_strong`, `sad_mild`, `sad_strong`,
`calm_mild`, `calm_strong`, `neutral_slow`, `neutral_towards` and `practice`.

## 4. Set-up

Download the project (about 70 MB):

```bash
git clone https://github.com/IAMHAADICOOL/HRI_FINAL_PROJECT.git
cd HRI_FINAL_PROJECT
```

Tested on Ubuntu 24.04 with Python 3.12 and Webots R2027a. Recording uses Linux tools. The survey and the analysis
are normal Python and should also run on Windows and macOS, but we have not tested that.

| Task | Needs |
|---|---|
| Watch motions | Webots |
| Record videos | Webots, `xvfb`, `ffmpeg` |
| Side-by-side video | `ffmpeg` |
| Survey and analysis | only the Python packages |

**On the computer where the project was built, all steps below are already done.**

### Step 1: system tools

```bash
sudo apt update
sudo apt install ffmpeg xvfb python3-venv libglu1-mesa libegl1 libopengl0 libxcb-util1 libxcb-xkb1 libxkbcommon-x11-0
```

The `lib...` packages are needed by Webots. Without them it can stop with
`error while loading shared libraries: libGLU.so.1`.

### Step 2: Webots

Webots needs about 500 MB and no administrator rights:

```bash
cd ~
wget https://github.com/cyberbotics/webots/releases/download/R2027a/webots-R2027a-x86-64.tar.bz2
tar xjf webots-R2027a-x86-64.tar.bz2
rm webots-R2027a-x86-64.tar.bz2
~/webots/webots --version
```

The last command must print `Webots version: R2027a`.

If Webots is somewhere else, tell the recording script where it is:

```bash
export WEBOTS=/path/to/webots
```

The first start needs internet, because Webots downloads the BB-8 model.

### Step 3: Python packages

In the project folder (about 500 MB):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The folder `.venv` only works on the computer where it was made. Do not send it to others; everybody makes their own.

### Step 4: check that everything works

```bash
python survey/test_survey.py
python scripts/record_clips.py --no-video --output /tmp/bb8_test happy_mild
```

You should see `Survey test passed` and `OK      happy_mild`.

## 5. Watch a motion live

```bash
BB8_CLIP=angry_strong ~/webots/webots simulation/worlds/bb8_emotions.wbt
```

- Replace `angry_strong` with any clip name. Without `BB8_CLIP`, Webots plays `happy_strong`.
- The motion starts after 1 second and lasts 8 seconds.
- If nothing moves, press the play button at the top. To see the motion again, press the reset button.
- Nothing is recorded or saved in this mode.
- You can turn the camera with the mouse, but **do not save the world** when Webots asks. Saving changes the camera
  for all future recordings.

## 6. Generate the videos

### Record the clips

```bash
python scripts/record_clips.py                          # all 11 clips
python scripts/record_clips.py happy_mild sad_strong    # only these clips
python scripts/record_clips.py --no-video               # only the logs, much faster
python scripts/record_clips.py --output /tmp/test       # save somewhere else
```

All clips together took about 3 minutes on our laptop, and about 10 seconds with `--no-video`. Webots runs on a hidden
screen, so no window opens. Four clips are recorded at the same time.

| Result | Content |
|---|---|
| `output/clips/<clip>.mp4` | the video: 8 seconds, 1280 x 720, no sound, no label |
| `output/logs/<clip>.csv` | the measured motion |
| `output/logs/<clip>_webots.txt` | messages from Webots, useful when something fails |

**New recordings replace the old files.** Use `--output` to try something without losing the current clips.
The same settings always give the same motion, because the noise is created from a fixed seed.

### Measure and draw the motions

```bash
python scripts/motion_features.py
```

This writes `output/motion_features.csv` and two figures in `output/figures/`: the paths seen from above and the speed
over time. Run it after every recording, because the analysis uses the table.

### Make the side-by-side video

```bash
python scripts/make_showreel.py
```

This joins the eight emotion clips into `output/all_motions.mp4` (top row mild, bottom row strong). The labels give the
answers away, so use it **only in the presentation, never in the survey**.

## 7. Change a motion

All numbers are in `simulation/controllers/bb8_emotion/emotion_config.py`. No other file has to be changed.

1. Open the file, find the clip and change **one** number.
2. Watch it live (section 5).
3. When it looks right, record it and update the results:

```bash
python scripts/record_clips.py angry_strong
python scripts/motion_features.py
python scripts/make_showreel.py
```

| Setting | Meaning | Unit |
|---|---|---|
| `speed_base` | normal speed, or the speed of a charge | m/s |
| `speed_wave` | how much the speed rises and falls | m/s |
| `speed_frequency` | how often it rises and falls | per second |
| `speed_phase` | where in the wave the clip starts | degrees |
| `burst_time` | length of one charge, 0 = no charges | s |
| `stop_time` | length of the stop before each charge | s |
| `max_acceleration` | low = gentle, high = abrupt | m/s² |
| `direction` | 0 = towards the viewer, 90 = to the viewer's right, 180 = away | degrees |
| `direction_wave` | how far the direction swings | degrees |
| `direction_frequency` | how often it swings | per second |
| `direction_phase` | where in the swing the clip starts | degrees |
| `loop_rate` | full turns per second, makes loops | turns/s |
| `max_turn_speed` | how fast BB-8 and its head may turn | degrees/s |
| `head_angle` | where the head looks (same directions as above) | degrees |
| `head_wave` | how far the head swings | degrees |
| `head_frequency` | how often the head swings | per second |
| `noise_amount` | size of the small random movements | degrees |
| `noise_frequency` | high = jittery, low = soft | per second |

Without charges the speed is `speed_base + speed_wave * sin(2 * pi * speed_frequency * time + speed_phase)`. This is
equation (1) of the proposal with a start phase added.

| Problem | Try this |
|---|---|
| Angry waits too long between charges | lower `stop_time` |
| Sad is too fast | lower `speed_base` |
| Happy should look around more | raise `head_wave` |
| Calm should swing wider | raise `speed_wave` |

- After every change, check that BB-8 stays in the picture. `angry_strong` already ends close to the camera.
- Very high speeds have little effect, because the motor of BB-8 has a limit.
- **Do not change motions after the real study has started.** Everybody must see the same clips.

**Adding a completely new clip** needs more than the config file. Its name must also be added to `VERSIONS` in
`motion_features.py`, to `CLIP_NAMES` in `app.py`, and to `CLIPS` and `CLIPS_PER_PERSON` in the analysis scripts.

## 8. Run the survey

### On this computer

```bash
python survey/app.py
```

Open http://127.0.0.1:5000 in a browser. Stop the survey with `Ctrl + C`.

A participant sees: consent, practice clip, 10 clips in random order, final questions, debrief. For each clip they
choose an emotion, rate valence and arousal on the 9-point SAM pictures and give their confidence. One random clip
(number 4 to 8) also has the attention check.

| File | Content |
|---|---|
| `data/answers.csv` | one row per clip and person |
| `data/participants.csv` | one row per person who finished |

The files are created with the first answer. No names, e-mail or IP addresses are saved in them.

### Pilot

Save the pilot answers in their own folder, so they never mix with the real ones:

```bash
SURVEY_DATA=data/pilot python survey/app.py
```

### Change a question

- Questions and answer options: `survey/survey_questions.py`
- Page texts (consent, debrief, last page): `survey/templates/`

Run `python survey/test_survey.py` afterwards. It plays five participants in a temporary folder and does not touch the
real answers.

### Put it online

This is **not done yet**. GitHub stores the project, but it cannot run the survey: GitHub Pages only shows fixed pages,
and the survey needs Python to save the answers. So the code comes from GitHub and runs on
[PythonAnywhere](https://eu.pythonanywhere.com), which has a free account and a server system in the EU.

Replace `USERNAME` with your PythonAnywhere name everywhere.

1. Make a free account on https://eu.pythonanywhere.com.
2. Open **Consoles > Bash** and run these lines. The last one prints a secret text; copy it.

   ```bash
   git clone --depth 1 https://github.com/IAMHAADICOOL/HRI_FINAL_PROJECT.git
   mkvirtualenv --python=/usr/bin/python3.13 survey
   pip install flask
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

3. Open **Web > Add a new web app > Manual configuration** and choose Python 3.13.
4. In the section **Virtualenv**, enter `survey`.
5. Click the link of the **WSGI configuration file**, delete everything in it and paste this:

   ```python
   import os
   import sys

   os.environ["SURVEY_KEY"] = "PASTE-THE-SECRET-TEXT-HERE"
   sys.path.insert(0, "/home/USERNAME/HRI_FINAL_PROJECT/survey")

   from app import app as application
   ```

6. Save, go back to **Web**, switch on **Force HTTPS** and press **Reload**.
7. Open `https://USERNAME.eu.pythonanywhere.com` on a laptop and on a phone, and do the survey once.
8. Delete your own test answers before the real study: `rm ~/HRI_FINAL_PROJECT/data/*.csv`

**During the study**

- The answers are on the server in `HRI_FINAL_PROJECT/data/`. Download both files every day with the **Files** page.
- For the analysis, put them into the folder `data/` on your computer.
- Never upload answers to GitHub. The file `.gitignore` blocks the folder `data/`.
- The free web app stops after one month unless it is extended on the **Web** page.
- The free account serves one request at a time and has little computing time per day. Send the link to small groups,
  not to 30 people at the same moment.

**Update the survey after a change** (only before the study starts): push the change to GitHub, then run
`cd ~/HRI_FINAL_PROJECT && git pull` in the Bash console and press **Reload**.

**Other servers:** on your own Linux server, `gunicorn` works too. Set `SURVEY_KEY` first and keep one worker, because
the protection against mixed-up rows only works inside one worker:

```bash
gunicorn --chdir survey --workers 1 --threads 8 --bind 127.0.0.1:8000 app:app
```

## 9. Run the analysis

First try it with invented answers:

```bash
python analysis/make_test_data.py
python analysis/analyse.py --test
```

Then, after the study, with the real answers in `data/`:

```bash
python analysis/analyse.py
```

| Step | Question | Method |
|---|---|---|
| Exclusion | Which people are removed? | rules below |
| RQ1 / H1 | Is each emotion recognised above 25%? | exact binomial test, 95% confidence interval |
| - | Which emotions are mixed up? | confusion matrix |
| RQ2 / H2, H3 | Do speed, acceleration and approach change the ratings? | linear mixed models, random intercept per person |
| Scales | How alive and likeable is BB-8? | mean, SD and Cronbach's alpha |
| Bias | Do people who know BB-8 recognise more? | Spearman correlation |

**A person is removed** when the survey was not finished, the attention check failed, or more than half of the answers
took less than 8 seconds (the length of a clip). The script prints who was removed and why.

| Result in `output/results/` | Content |
|---|---|
| `recognition.csv` | hit rate, confidence interval and p-value per emotion |
| `confusion_matrix.png` | emotion shown against emotion chosen |
| `ratings.csv` | mean and SD of the ratings per clip |
| `feature_effects.csv` | effects of the motion features |

With `--test` the results go to `output/results_test/`. If the script prints that a model did not converge, do not report
the numbers of that model.

## 10. What is in each file

```text
Final_Project/
├── README.md                          this file
├── PIPELINE.md                        the project phases and design decisions
├── requirements.txt                   list of Python packages
├── .gitignore                         files that are never uploaded to GitHub
├── HRI_Proposal_Document_final.pdf    proposal
├── Can a Faceless Robot ... .pptx     proposal slides
├── simulation/
│   ├── worlds/bb8_emotions.wbt        scene
│   ├── webots_settings/               graphics settings for recording
│   └── controllers/bb8_emotion/
│       ├── emotion_config.py          all numbers of all motions
│       ├── motion_design.py           numbers -> speed, direction, head angle
│       └── bb8_emotion.py             moves BB-8, logs, records
├── scripts/
│   ├── record_clips.py                runs Webots for every clip
│   ├── motion_features.py             measures and draws the motions
│   └── make_showreel.py               side-by-side video
├── survey/
│   ├── app.py                         the survey website
│   ├── survey_questions.py            questions and answer options
│   ├── test_survey.py                 automatic check
│   ├── templates/                     the pages
│   └── static/                        design and SAM pictures
├── analysis/
│   ├── make_test_data.py              invented answers
│   └── analyse.py                     statistics
├── data/                              answers, only on your computer, not on GitHub
└── output/                            videos, logs, figures, results
```

**Simulation**

| File | What it does |
|---|---|
| `bb8_emotions.wbt` | The scene: floor, light, camera and BB-8 at its start position. The same for all clips. |
| `emotion_config.py` | One block of numbers per clip, plus the clip length and video size. |
| `motion_design.py` | Calculates the wanted speed, direction and head angle for a moment in time. Contains the Perlin noise and the function that limits sudden changes. |
| `bb8_emotion.py` | The Webots controller. Webots starts it automatically; do not run it with Python yourself. It also keeps BB-8 stable, because the weight inside the ball swings after each speed change. |
| `Webots-R2027a.conf` | Shadows on, anti-aliasing on, sound off. Every recording uses a temporary copy. |

**Scripts**

| File | What it does |
|---|---|
| `record_clips.py` | Starts Webots once per clip on a hidden screen, four at a time, and reports `OK` or `FAILED`. |
| `motion_features.py` | Reads the logs, calculates the features and draws the two figures. |
| `make_showreel.py` | Joins the eight emotion clips into one labelled video with ffmpeg. |

**Survey**

| File | What it does |
|---|---|
| `app.py` | Shows the pages, makes the random order, checks the answers and saves them. The video address contains only a number, so it does not give the emotion away. |
| `survey_questions.py` | Emotions, rating scales, Godspeed items and attention check. |
| `test_survey.py` | Checks the complete survey, including wrong answers, double clicks and people under 18. |
| `templates/base.html` | The frame around every page. |
| `templates/consent.html` | Information and consent. |
| `templates/clip.html` | Video and questions, also used for the practice clip. |
| `templates/final.html` | Godspeed scales, BB-8 familiarity and age. |
| `templates/debrief.html` | Thank you and explanation of the study. |
| `static/style.css` | Colours and layout. |
| `static/sam/` | 18 SAM pictures with source and licence. |

**Analysis**

| File | What it does |
|---|---|
| `make_test_data.py` | Invents 30 people, two of them "bad" on purpose to test the exclusion rules. |
| `analyse.py` | All tests and models from the proposal. |

## 11. What is in the data tables

**`output/logs/<clip>.csv`**: one row every 0.008 seconds

| Column | Meaning |
|---|---|
| `time` | seconds since the start of the clip |
| `x`, `y` | position in metres: x grows towards the viewer, y to the viewer's right |
| `target_speed`, `speed` | wanted and measured speed (m/s), negative = backwards |
| `target_direction`, `direction` | wanted and measured direction (degrees) |
| `target_head`, `head` | wanted and measured head angle (degrees) |
| `tilt` | how far the robot leans (degrees) |

**`output/motion_features.csv`**: one row per clip

| Column | Meaning |
|---|---|
| `mean_speed`, `max_speed` | measured speed without sign (m/s) |
| `mean_acceleration`, `max_acceleration` | measured acceleration without sign (m/s²) |
| `approach` | distance towards the viewer (m), negative = away |
| `head_to_viewer` | 1 = head looks at the viewer, -1 = looks away |

**`data/answers.csv`**: one row per clip and person

| Column | Meaning |
|---|---|
| `participant` | random code |
| `position` | place of the clip in the random order (1 to 10) |
| `clip` | clip shown |
| `emotion` | emotion chosen |
| `valence`, `arousal`, `confidence` | ratings from 1 to 9 |
| `seconds` | time from opening the page to the saved answer |
| `attention` | `passed`, `failed` or empty when this clip had no check |

**`data/participants.csv`**: one row per person with the code, age, familiarity with BB-8 (1 to 5), six animacy items and
five likeability items (1 to 5).

## 12. Problems and solutions

| Problem | Solution |
|---|---|
| `Webots was not found` | Install Webots in `~/webots` or set `WEBOTS` (section 4). |
| `Unknown clip` | Check the spelling. The names are in section 3. |
| A clip shows `FAILED` | Read `output/logs/<clip>_webots.txt`. The error is near the end. |
| `FAILED` directly after changing the config | Usually a missing comma or bracket in `emotion_config.py`. |
| BB-8 is missing in the scene | The model could not be downloaded. Check the internet connection and start again. |
| "Port is already in use" in the Webots messages | Harmless. Webots takes another port. |
| "System below the minimal requirements" | Webots found no fast graphics card. The motion stays correct, only slower to draw. |
| `ModuleNotFoundError` | Run `source .venv/bin/activate` first. |
| pip reports conflicts with ROS packages | Harmless for this project. It appears when ROS is loaded in the terminal. |
| The survey shows no video | `output/clips/` is missing or incomplete. Record the clips. |
| "Address already in use" | The survey is still running in another terminal. Stop it with `Ctrl + C`. |
| `No answers found` | There are no real answers yet. Use `--test` to try the analysis. |
| The disk is full | The videos and logs need about 70 MB (GitHub history doubles this), `.venv` up to 500 MB and Webots about 460 MB. |

## 13. Points for the report

1. **Lighter robot.** Ball, head and inner weight are 1, 0.3 and 10 kg instead of the standard 5, 1 and 20 kg. With the
   standard masses the motor is too weak for the angry charges. BB-8 still moves only with its three motors.
2. **Angry does not stop perfectly.** After a charge BB-8 rolls back a little, because the inner weight swings.
3. **Features overlap.** Acceleration and approach correlate at 0.67 over the ten clips, so H2 and H3 cannot be separated
   completely. Without `neutral_towards` it was 0.84.
4. **Neutral clips have no correct answer.** They are not part of the recognition test, only of the confusion matrix and
   the rating models.
5. **Repeated answers.** Each person sees every emotion twice, so the answers in the binomial test are not fully
   independent.
6. **Simulated video** is less realistic than a live robot, as already written in the proposal.

## 14. Sources and licences

- **Webots** and the BB-8 model: Cyberbotics. The BB-8 model may only be used with Webots.
- **SAM pictures:** Lang (1980); Bradley and Lang (1994). Vector versions from
  [cwi-dis/self-assessment-manikins-svg](https://github.com/cwi-dis/self-assessment-manikins-svg), BSD 2-Clause licence.
- **Godspeed questionnaire:** Bartneck, Kulić, Croft and Zoghbi (2009).
- All other references are in the proposal.
