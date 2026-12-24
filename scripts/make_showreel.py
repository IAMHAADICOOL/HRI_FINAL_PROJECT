"""Phase 3: joins the clips into one labelled video to show the motions.

The labels give the emotions away, so use this video only in the presentation
and never in the survey. Writes output/all_motions.mp4
"""

import os
import subprocess

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIP_FOLDER = os.path.join(PROJECT_FOLDER, "output", "clips")
OUTPUT_FILE = os.path.join(PROJECT_FOLDER, "output", "all_motions.mp4")

# Top row: mild versions. Bottom row: strong versions.
GRID = ["happy_mild", "angry_mild", "sad_mild", "calm_mild",
        "happy_strong", "angry_strong", "sad_strong", "calm_strong"]
WIDTH = 640
HEIGHT = 360


def main():
    command = ["ffmpeg", "-v", "error", "-y"]
    filters = ""
    video_names = ""
    layout_parts = []
    for index in range(len(GRID)):
        clip_name = GRID[index]
        clip_file = os.path.join(CLIP_FOLDER, clip_name + ".mp4")
        command = command + ["-i", clip_file]

        # Make each clip smaller and write its name in the corner
        label = clip_name.replace("_", " ")
        filters = filters + "[" + str(index) + ":v]scale=" + str(WIDTH) + ":" + str(HEIGHT)
        filters = filters + ",drawtext=text='" + label + "':x=16:y=12:fontsize=30"
        filters = filters + ":fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=8"
        filters = filters + "[v" + str(index) + "];"
        video_names = video_names + "[v" + str(index) + "]"

        # Position in the grid of 4 columns and 2 rows
        column = index % 4
        row = index // 4
        position = str(column * WIDTH) + "_" + str(row * HEIGHT)
        layout_parts.append(position)

    layout = "|".join(layout_parts)
    filters = filters + video_names + "xstack=inputs=" + str(len(GRID)) + ":layout=" + layout + "[out]"
    command = command + ["-filter_complex", filters, "-map", "[out]", "-pix_fmt", "yuv420p", OUTPUT_FILE]
    subprocess.run(command, check=True)
    print("Saved", OUTPUT_FILE)


main()
