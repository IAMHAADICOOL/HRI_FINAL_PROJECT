"""Turns the parameters of a clip into target speed, direction and head angle."""

import math
import random


def make_noise_table(seed):
    random_generator = random.Random(seed)
    table = []
    for index in range(256):
        slope = random_generator.uniform(-1.0, 1.0)
        table.append(slope)
    return table


def perlin_noise(position, table):
    # Perlin noise: every whole number has a random slope. Between two whole
    # numbers we follow both slopes and blend them with the smooth curve
    # 6t^5 - 15t^4 + 10t^3, so the result is random but has no jumps.
    left = math.floor(position)
    distance = position - left
    left_slope = table[left % 256]
    right_slope = table[(left + 1) % 256]
    left_value = left_slope * distance
    right_value = right_slope * (distance - 1.0)
    blend = 6 * distance ** 5 - 15 * distance ** 4 + 10 * distance ** 3
    mixed_value = left_value + blend * (right_value - left_value)
    # One-dimensional Perlin noise stays within -0.5 and 0.5, so we double it
    noise = 2.0 * mixed_value
    return noise


def wave(size, frequency, phase_degrees, time):
    phase = math.radians(phase_degrees)
    angle = 2.0 * math.pi * frequency * time + phase
    value = size * math.sin(angle)
    return value


def get_target_speed(clip, time):
    if clip["burst_time"] > 0:
        # Charges: the time is cut into cycles of "stop, then charge".
        # The rest of the division tells us where we are in the current cycle.
        cycle_time = clip["burst_time"] + clip["stop_time"]
        time_in_cycle = time % cycle_time
        if time_in_cycle < clip["stop_time"]:
            speed = 0.0
        else:
            speed = clip["speed_base"]
    else:
        speed_change = wave(clip["speed_wave"], clip["speed_frequency"], clip["speed_phase"], time)
        speed = clip["speed_base"] + speed_change
    return speed


def get_target_direction(clip, time, noise_table):
    swing = wave(clip["direction_wave"], clip["direction_frequency"], clip["direction_phase"], time)
    loop_angle = 360.0 * clip["loop_rate"] * time
    # The path only gets a small part of the noise, most of it goes to the head
    noise = perlin_noise(time * clip["noise_frequency"] + 50.0, noise_table)
    path_noise = 0.3 * clip["noise_amount"] * noise
    direction = clip["direction"] + swing + loop_angle + path_noise
    return direction


def get_target_head_angle(clip, time, noise_table):
    swing = wave(clip["head_wave"], clip["head_frequency"], 0, time)
    noise = perlin_noise(time * clip["noise_frequency"], noise_table)
    head_noise = clip["noise_amount"] * noise
    head_angle = clip["head_angle"] + swing + head_noise
    return head_angle


def move_towards(current, target, max_step):
    # Go from the current value to the target, but never more than max_step.
    # This is how the limits on acceleration and turning speed are applied.
    difference = target - current
    if difference > max_step:
        difference = max_step
    if difference < -max_step:
        difference = -max_step
    new_value = current + difference
    return new_value
