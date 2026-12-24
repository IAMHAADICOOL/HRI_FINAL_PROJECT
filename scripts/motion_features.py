"""Phase 3: measures what each motion really looked like and draws it.

Reads   output/logs/<clip>.csv
Writes  output/motion_features.csv         (used later by the statistics)
        output/figures/motion_paths.png    (path of every clip from above)
        output/figures/motion_speed.png    (speed of every clip over time)
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_FOLDER = os.path.join(PROJECT_FOLDER, "output", "logs")
FIGURE_FOLDER = os.path.join(PROJECT_FOLDER, "output", "figures")
FEATURE_FILE = os.path.join(PROJECT_FOLDER, "output", "motion_features.csv")

EMOTIONS = ["happy", "angry", "sad", "calm", "neutral"]
VERSIONS = {
    "happy": ["happy_mild", "happy_strong"],
    "angry": ["angry_mild", "angry_strong"],
    "sad": ["sad_mild", "sad_strong"],
    "calm": ["calm_mild", "calm_strong"],
    "neutral": ["neutral_slow", "neutral_towards"],
}
# Same colours as in the presentation
COLORS = {"happy": "#d97706", "angry": "#b91c1c", "sad": "#2563eb",
          "calm": "#0f9488", "neutral": "#64748b"}


def read_log(clip_name):
    file_name = os.path.join(LOG_FOLDER, clip_name + ".csv")
    log = pd.read_csv(file_name)
    # Average over 13 steps (about 0.1 s) to remove tiny jumps of the physics
    window = log["speed"].rolling(13, center=True, min_periods=1)
    log["smooth_speed"] = window.mean()
    log["acceleration"] = np.gradient(log["smooth_speed"], log["time"])
    return log


def measure_features(clip_name, emotion):
    log = read_log(clip_name)
    absolute_speed = log["smooth_speed"].abs()
    absolute_acceleration = log["acceleration"].abs()
    first_x = log["x"].iloc[0]
    last_x = log["x"].iloc[-1]

    # A head angle of 0 degrees means "looks straight at the viewer". The cosine
    # is 1 when the head looks at the viewer and -1 when it looks away.
    head_radians = np.radians(log["head"])
    head_to_viewer = np.cos(head_radians)

    features = {
        "clip": clip_name,
        "emotion": emotion,
        "mean_speed": absolute_speed.mean(),
        "max_speed": absolute_speed.max(),
        "mean_acceleration": absolute_acceleration.mean(),
        "max_acceleration": absolute_acceleration.max(),
        "approach": last_x - first_x,
        "head_to_viewer": head_to_viewer.mean(),
    }
    return features


def draw_paths():
    figure, axes = plt.subplots(2, 5, figsize=(16, 7), sharex=True, sharey=True)
    for column in range(len(EMOTIONS)):
        emotion = EMOTIONS[column]
        for row in range(2):
            clip_name = VERSIONS[emotion][row]
            log = read_log(clip_name)
            axis = axes[row][column]
            # Seen from above, with the viewer at the bottom of the picture:
            # y goes to the right and x (towards the viewer) goes down.
            axis.plot(log["y"], -log["x"], color=COLORS[emotion], linewidth=2)
            axis.plot(log["y"].iloc[0], -log["x"].iloc[0], "o", color="black", markersize=6)
            axis.plot(log["y"].iloc[-1], -log["x"].iloc[-1], "s", color=COLORS[emotion], markersize=8)
            axis.set_title(clip_name.replace("_", " "))
            axis.set_aspect("equal")
            axis.grid(color="#e5e7eb", linewidth=0.7)
            axis.set_axisbelow(True)
    figure.suptitle("Paths seen from above (circle = start, square = end, viewer at the bottom)")
    figure.supxlabel("left / right [m]")
    figure.supylabel("away / towards the viewer [m]")
    figure.tight_layout()
    file_name = os.path.join(FIGURE_FOLDER, "motion_paths.png")
    figure.savefig(file_name, dpi=130)
    plt.close(figure)


def draw_speeds():
    figure, axes = plt.subplots(2, 5, figsize=(16, 5.5), sharex=True, sharey=True)
    for column in range(len(EMOTIONS)):
        emotion = EMOTIONS[column]
        for row in range(2):
            clip_name = VERSIONS[emotion][row]
            log = read_log(clip_name)
            axis = axes[row][column]
            axis.plot(log["time"], log["smooth_speed"], color=COLORS[emotion], linewidth=2)
            axis.axhline(0, color="#9ca3af", linewidth=0.8)
            axis.set_title(clip_name.replace("_", " "))
            axis.grid(color="#e5e7eb", linewidth=0.7)
            axis.set_axisbelow(True)
    figure.suptitle("Measured rolling speed (negative = rolling backwards)")
    figure.supxlabel("time [s]")
    figure.supylabel("speed [m/s]")
    figure.tight_layout()
    file_name = os.path.join(FIGURE_FOLDER, "motion_speed.png")
    figure.savefig(file_name, dpi=130)
    plt.close(figure)


def main():
    os.makedirs(FIGURE_FOLDER, exist_ok=True)
    rows = []
    for emotion in EMOTIONS:
        for clip_name in VERSIONS[emotion]:
            features = measure_features(clip_name, emotion)
            rows.append(features)
    table = pd.DataFrame(rows)
    table = table.round(3)
    table.to_csv(FEATURE_FILE, index=False)
    print(table.to_string(index=False))
    draw_paths()
    draw_speeds()


main()
