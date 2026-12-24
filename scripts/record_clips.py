"""Phase 3: runs Webots once per clip and saves the logs and videos.

python3 scripts/record_clips.py                      record all clips
python3 scripts/record_clips.py happy_mild sad_mild  record only these clips
python3 scripts/record_clips.py --no-video           only the motion logs (faster)
python3 scripts/record_clips.py --output /some/dir   save somewhere else
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIMULATION_FOLDER = os.path.join(PROJECT_FOLDER, "simulation")
sys.path.append(os.path.join(SIMULATION_FOLDER, "controllers", "bb8_emotion"))

import emotion_config

SETTINGS_FOLDER = os.path.join(SIMULATION_FOLDER, "webots_settings")
WORLD_FILE = os.path.join(SIMULATION_FOLDER, "worlds", "bb8_emotions.wbt")
DEFAULT_WEBOTS = os.path.expanduser("~/webots/webots")
WEBOTS = os.environ.get("WEBOTS", DEFAULT_WEBOTS)
FIRST_PORT = 1300
CLIPS_AT_THE_SAME_TIME = 4
MAX_SECONDS = 120


def read_arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("clips", nargs="*")
    parser.add_argument("--no-video", action="store_true")
    parser.add_argument("--output", default=os.path.join(PROJECT_FOLDER, "output"))
    arguments = parser.parse_args()
    return arguments


def start_webots(clip_name, port, output_folder, with_video):
    environment = os.environ.copy()
    environment["BB8_CLIP"] = clip_name
    environment["BB8_OUTPUT"] = output_folder
    # Every clip uses the same settings (shadows, quality). Webots writes into
    # its settings folder, so each run gets a temporary copy.
    temporary_settings = tempfile.mkdtemp()
    shutil.copytree(SETTINGS_FOLDER, temporary_settings, dirs_exist_ok=True)
    environment["XDG_CONFIG_HOME"] = temporary_settings

    # xvfb-run gives Webots a hidden screen, so no windows pop up
    command = ["xvfb-run", "-a", "-s", "-screen 0 1600x1000x24", WEBOTS,
               "--batch", "--mode=fast", "--stdout", "--stderr", "--port=" + str(port)]
    if with_video:
        environment["BB8_VIDEO"] = "1"
    else:
        environment["BB8_VIDEO"] = "0"
        command.append("--no-rendering")
    command.append(WORLD_FILE)

    message_name = os.path.join(output_folder, "logs", clip_name + "_webots.txt")
    message_file = open(message_name, "w")
    process = subprocess.Popen(command, env=environment, stdout=message_file,
                               stderr=subprocess.STDOUT, start_new_session=True)
    run = {"clip": clip_name, "process": process, "messages": message_name,
           "file": message_file, "start": time.time(),
           "settings": temporary_settings}
    return run


def controller_crashed(run):
    with open(run["messages"], errors="ignore") as message_file:
        messages = message_file.read()
    crashed = "exited with status" in messages
    return crashed


def finish_run(run):
    # Returns None while the clip is still running, then True or False
    process = run["process"]
    result = None
    exit_code = process.poll()
    if exit_code is not None:
        result = exit_code == 0
    elif controller_crashed(run) or time.time() - run["start"] > MAX_SECONDS:
        # Webots keeps running when a controller crashes, so we close the whole
        # process group (hidden screen + Webots) ourselves
        os.killpg(process.pid, 15)
        process.wait()
        result = False
    if result is not None:
        run["file"].close()
        shutil.rmtree(run["settings"], ignore_errors=True)
    return result


def main():
    arguments = read_arguments()
    with_video = not arguments.no_video
    output_folder = os.path.abspath(arguments.output)
    waiting_clips = arguments.clips
    if len(waiting_clips) == 0:
        waiting_clips = list(emotion_config.CLIPS.keys())
    for clip_name in waiting_clips:
        if clip_name not in emotion_config.CLIPS:
            print("Unknown clip:", clip_name)
            sys.exit(1)
    if shutil.which(WEBOTS) is None:
        print("Webots was not found at", WEBOTS)
        sys.exit(1)
    os.makedirs(os.path.join(output_folder, "logs"), exist_ok=True)
    os.makedirs(os.path.join(output_folder, "clips"), exist_ok=True)

    # Keep a few Webots windows busy: whenever one clip is finished, start the
    # next one from the waiting list, until both lists are empty.
    active_runs = []
    failed_clips = []
    port = FIRST_PORT
    while len(waiting_clips) > 0 or len(active_runs) > 0:
        while len(waiting_clips) > 0 and len(active_runs) < CLIPS_AT_THE_SAME_TIME:
            clip_name = waiting_clips[0]
            waiting_clips = waiting_clips[1:]
            port = port + 1
            new_run = start_webots(clip_name, port, output_folder, with_video)
            active_runs.append(new_run)

        still_active = []
        for run in active_runs:
            result = finish_run(run)
            if result is None:
                still_active.append(run)
            elif result:
                print("OK     ", run["clip"])
            else:
                print("FAILED ", run["clip"], "- see", run["messages"])
                failed_clips.append(run["clip"])
        active_runs = still_active
        time.sleep(0.3)

    if len(failed_clips) > 0:
        sys.exit(1)


main()
