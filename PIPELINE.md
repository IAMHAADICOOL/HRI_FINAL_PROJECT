# Project pipeline: Can a Faceless Robot Show How It Feels?

BB-8 shows happy, angry, sad and calm in Webots using motion only. People watch the clips and
tell us what they see. This file is the plan, the current state and the instructions for each phase.

| Phase | What we do | Main file | Result | State |
|---|---|---|---|---|
| 1. Scene | Fixed camera, floor, light and start pose | `simulation/worlds/bb8_emotions.wbt` | Webots world | done |
| 2. Motion | Emotion parameters and motor controller | `simulation/controllers/bb8_emotion/` | 10 motions + 1 practice | done, team review needed |
| 3. Clips | Record videos, measure and draw the motions | `scripts/` | `output/` | done |
| 4. Survey | Consent, practice, 10 random clips, scales, debrief | `survey/app.py` | `data/*.csv` | works on this computer, not online yet |
| 5. Analysis | Binomial tests, confusion matrix, mixed models | `analysis/analyse.py` | `output/results/` | tested with invented data |
| 6. Pilot | 3 people, then fix the motions (4 Jan) | - | final clips | to do by the team |
| 7. Study | About 30 people (11-18 Jan) | - | real answers | to do by the team |
| 8. Report | Real results, report, video, slides (1 Feb) | - | report | to do by the team |

Set-up, all commands, every file and the progress by date are explained in [README.md](README.md).

## Phase 1 and 2: scene and motion

See one motion live in Webots:

```bash
BB8_CLIP=happy_strong ~/webots/webots simulation/worlds/bb8_emotions.wbt
```

- `emotion_config.py`: every number of every motion, with an explanation. **Change motions only here.**
- `motion_design.py`: turns these numbers into speed, direction and head angle. Contains the Perlin noise.
- `bb8_emotion.py`: sends them to the three motors, writes the log and records the video.

| Emotion | Speed | Path | Head |
|---|---|---|---|
| Happy | fast, rises and falls smoothly | loops that move towards the viewer | looks around |
| Angry | sudden charges, stops in between | straight at the viewer | locked on the viewer, jitters |
| Sad | slow, gentle | turns its back, drifts away | turned away |
| Calm | slow, very smooth | wide arcs from side to side | slow sweep |
| Neutral | constant | straight across the view, or straight towards the viewer | looks forward |

Changes to the standard BB-8 model: the ball, head and inner weight are lighter (1, 0.3 and 10 kg instead of
5, 1 and 20 kg). With the standard masses the motor is too weak for the angry charges. The robot still moves
only with its three motors. After a charge it rolls back a little, because the inner weight swings.

## Phase 3: clips

```bash
python3 scripts/record_clips.py --no-video --output /tmp/test   # quick check of the motion
python3 scripts/record_clips.py                                 # record all clips
python3 scripts/motion_features.py                              # features and figures
python3 scripts/make_showreel.py                                # labelled video for the presentation
```

Run `motion_features.py` again after every new recording, because the statistics use its table.

## Phase 4: survey

```bash
python3 survey/test_survey.py    # automatic check
python3 survey/app.py            # open http://127.0.0.1:5000
```

To put it online, run it on a server that supports Flask and set `SURVEY_KEY` to a long secret text.

## Phase 5: analysis

```bash
python analysis/make_test_data.py       # invented answers, only to test the scripts
python analysis/analyse.py --test       # results in output/results_test/
python analysis/analyse.py              # real answers, results in output/results/
```

Exclusion rules, fixed before the study: survey not finished, attention check failed, or more than half of
the answers faster than 8 seconds (the length of a clip).

## Design decisions

1. **Neutral clips.** `neutral_slow` rolls across the view and `neutral_towards` rolls smoothly towards the viewer.
   Without the second one, acceleration and approach correlated at 0.84 over the clips; now it is 0.67. Report this
   correlation, because the two effects can still not be separated perfectly.
2. **Four answers.** People choose from happy, angry, sad and calm, as in the proposal, so pure guessing gives 25%.
   The slides (10 and 11) still show a fifth answer "none" and must be corrected. The neutral clips have no correct
   answer: they are not part of the recognition test, only of the confusion matrix and the rating models.
3. **SAM pictures.** The survey shows the 9-point Self-Assessment Manikin for valence and arousal. Source and licence
   are in `survey/static/sam/`.
4. **Repeated answers.** Each person sees every emotion twice (mild and strong), so the answers in the binomial
   test are not fully independent. Mention this in the report.
