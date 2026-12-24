"""Webots controller: plays one clip on BB-8, logs the motion and records a video.

The clip is chosen with environment variables (scripts/record_clips.py sets them):
BB8_CLIP    name of the clip, for example happy_strong
BB8_OUTPUT  folder for the logs and videos (empty = only play the motion)
BB8_VIDEO   1 = also record the video
"""

import csv
import math
import os

from controller import Supervisor

import emotion_config
import motion_design

# How strongly the yaw motors correct an angle error
YAW_GAIN = 30.0
# How strongly the roll motor calms down the swinging of the inner weight
BALANCE_GAIN = 4.0


def get_yaw(node):
    # The orientation is a 3x3 matrix stored as 9 numbers. Numbers 0 and 3 say
    # where the front of the robot points on the floor.
    matrix = node.getOrientation()
    yaw = math.atan2(matrix[3], matrix[0])
    return yaw


def get_ball_direction(ball_node):
    # The ball rolls around its own y axis, so its front (x axis) keeps turning
    # over. The y axis stays level, and the travel direction is 90 degrees to
    # the right of it. Numbers 1 and 4 of the matrix are the y axis on the floor.
    matrix = ball_node.getOrientation()
    direction = math.atan2(-matrix[1], matrix[4])
    return direction


def get_tilt(node):
    # Number 8 is the cosine of the angle between the robot and "straight up"
    matrix = node.getOrientation()
    cosine = matrix[8]
    cosine = min(1.0, cosine)
    cosine = max(-1.0, cosine)
    angle = math.acos(cosine)
    tilt = math.degrees(angle)
    return tilt


def get_forward_lean(node, direction):
    # Numbers 2 and 5 say how far the top of the robot leans along the floor.
    # We only want the part that points in the direction of travel.
    matrix = node.getOrientation()
    lean_x = matrix[2] * math.cos(direction)
    lean_y = matrix[5] * math.sin(direction)
    lean_amount = lean_x + lean_y
    lean_amount = min(1.0, lean_amount)
    lean_amount = max(-1.0, lean_amount)
    lean = math.asin(lean_amount)
    return lean


def unwrap(new_angle, old_angle):
    # atan2 jumps from +180 to -180 degrees. We add or remove full turns so the
    # angle keeps counting smoothly.
    full_turn = 2.0 * math.pi
    while new_angle - old_angle > math.pi:
        new_angle = new_angle - full_turn
    while new_angle - old_angle < -math.pi:
        new_angle = new_angle + full_turn
    return new_angle


def save_log(file_name, rows):
    header = ["time", "x", "y", "target_speed", "speed",
              "target_direction", "direction",
              "target_head", "head", "tilt"]
    with open(file_name, "w", newline="") as log_file:
        writer = csv.writer(log_file)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    robot = Supervisor()
    time_step = int(robot.getBasicTimeStep())
    step_seconds = time_step / 1000.0

    clip_name = os.environ.get("BB8_CLIP", "happy_strong")
    output_folder = os.environ.get("BB8_OUTPUT", "")
    record_video = os.environ.get("BB8_VIDEO", "0")
    clip = emotion_config.CLIPS[clip_name]
    noise_table = motion_design.make_noise_table(7)
    print("Playing clip:", clip_name)

    pitch_motor = robot.getDevice("body pitch motor")
    pitch_motor.setPosition(float("inf"))
    pitch_motor.setVelocity(0.0)
    yaw_motor = robot.getDevice("body yaw motor")
    head_motor = robot.getDevice("head yaw motor")
    yaw_motor.setControlPID(YAW_GAIN, 0.0, 0.0)
    head_motor.setControlPID(YAW_GAIN, 0.0, 0.0)

    # The gyros are fixed to the ball and to the head, so their parents are the
    # two parts we want to measure
    robot_node = robot.getSelf()
    ball_gyro = robot.getDevice("body gyro")
    head_gyro = robot.getDevice("head gyro")
    ball_gyro_node = robot.getFromDevice(ball_gyro._tag)
    head_gyro_node = robot.getFromDevice(head_gyro._tag)
    ball_node = ball_gyro_node.getParentNode()
    head_node = head_gyro_node.getParentNode()

    # Let the robot settle on the floor before the clip starts
    settle_steps = int(emotion_config.SETTLE_SECONDS / step_seconds)
    for step in range(settle_steps):
        robot.step(time_step)

    video_file = os.path.join(output_folder, "clips", clip_name + ".mp4")
    if record_video == "1":
        robot.movieStartRecording(video_file, emotion_config.VIDEO_WIDTH,
                                  emotion_config.VIDEO_HEIGHT, 0, 95, 1, False)

    speed = 0.0
    direction = 0.0
    head_angle = 0.0
    inner_yaw = 0.0
    ball_direction = 0.0
    head_direction = 0.0
    measured_speed = 0.0
    old_position = ball_node.getPosition()
    rows = []
    clip_steps = int(emotion_config.CLIP_SECONDS / step_seconds)
    for step in range(clip_steps):
        time = step * step_seconds

        # 1. What do we want?
        target_speed = motion_design.get_target_speed(clip, time)
        target_direction = motion_design.get_target_direction(clip, time, noise_table)
        target_head = motion_design.get_target_head_angle(clip, time, noise_table)

        # 2. Respect the limits on acceleration and turning speed
        speed_step = clip["max_acceleration"] * step_seconds
        turn_step = clip["max_turn_speed"] * step_seconds
        speed = motion_design.move_towards(speed, target_speed, speed_step)
        direction = motion_design.move_towards(direction, target_direction, turn_step)
        head_angle = motion_design.move_towards(head_angle, target_head, turn_step)

        # 3. Send it to the motors. Both yaw motors sit on the hidden weight
        #    inside the ball, and that weight turns when the ball turns. So we
        #    subtract the yaw of the weight to get the angle seen from outside.
        measured_yaw = get_yaw(robot_node)
        inner_yaw = unwrap(measured_yaw, inner_yaw)
        yaw_command = math.radians(direction) - inner_yaw
        head_command = math.radians(head_angle) - inner_yaw
        yaw_motor.setPosition(yaw_command)
        head_motor.setPosition(head_command)

        # BB-8 rolls by swinging a weight inside the ball, and this weight
        # behaves like a pendulum: after every speed change it keeps swinging.
        # Adding a bit of speed towards the side the robot leans to makes the
        # swinging die out.
        lean = get_forward_lean(robot_node, ball_direction)
        rolling_speed = speed / emotion_config.BALL_RADIUS
        pitch_command = rolling_speed + BALANCE_GAIN * lean
        pitch_motor.setVelocity(pitch_command)

        robot.step(time_step)

        # 4. Measure what really happened. The speed is the distance rolled
        #    along the ball's own direction, so rolling backwards is negative.
        position = ball_node.getPosition()
        new_ball_direction = get_ball_direction(ball_node)
        ball_direction = unwrap(new_ball_direction, ball_direction)
        new_head_direction = get_yaw(head_node)
        head_direction = unwrap(new_head_direction, head_direction)
        move_x = position[0] - old_position[0]
        move_y = position[1] - old_position[1]
        forward_distance = move_x * math.cos(ball_direction) + move_y * math.sin(ball_direction)
        measured_speed = forward_distance / step_seconds
        old_position = position
        tilt = get_tilt(robot_node)

        row = [time, position[0], position[1], speed, measured_speed,
               direction, math.degrees(ball_direction),
               head_angle, math.degrees(head_direction), tilt]
        rows.append(row)

    if output_folder != "":
        log_file = os.path.join(output_folder, "logs", clip_name + ".csv")
        save_log(log_file, rows)

    if record_video == "1":
        robot.movieStopRecording()
        while not robot.movieIsReady():
            robot.step(time_step)
        if robot.movieFailed():
            print("The video could not be saved:", video_file)

    if output_folder != "":
        robot.simulationQuit(0)
        robot.step(time_step)


main()
