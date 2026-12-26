"""All motion parameters of the project are in this one file.

Directions are in degrees: 0 = towards the viewer, 90 = to the viewer's right,
180 = away from the viewer.

speed_base         v0 in v(t) = v0 + A * sin(2 * pi * f * t + phase)   [m/s]
speed_wave         A, how much the speed rises and falls               [m/s]
speed_frequency    f, how often the speed rises and falls              [Hz]
speed_phase        where in the wave the clip starts                   [degrees]
burst_time         length of one charge, 0 means "no charges"          [s]
stop_time          length of the full stop after each charge           [s]
max_acceleration   low = gentle, high = abrupt                         [m/s^2]
direction          main direction of travel                            [degrees]
direction_wave     how far the direction swings left and right         [degrees]
direction_frequency  how often the direction swings                    [Hz]
direction_phase    where in the swing the clip starts                  [degrees]
loop_rate          full turns per second, used to draw loops           [turns/s]
max_turn_speed     how fast the direction may change                   [degrees/s]
head_angle         where the head looks                                [degrees]
head_wave          how far the head swings                             [degrees]
head_frequency     how often the head swings                           [Hz]
noise_amount       size of the Perlin noise                            [degrees]
noise_frequency    speed of the Perlin noise (high = jittery)          [Hz]
"""

CLIP_SECONDS = 8.0
SETTLE_SECONDS = 1.0
BALL_RADIUS = 0.25
VIDEO_WIDTH = 1280
VIDEO_HEIGHT = 720

CLIPS = {
    # Happy: fast and smooth loops that travel towards the viewer
    "happy_mild": {
        "speed_base": 0.55, "speed_wave": 0.25, "speed_frequency": 0.3, "speed_phase": 90,
        "burst_time": 0.0, "stop_time": 0.0, "max_acceleration": 2.0,
        "direction": 0, "direction_wave": 0, "direction_frequency": 0.0, "direction_phase": 0,
        "loop_rate": 0.3, "max_turn_speed": 400,
        "head_angle": 0, "head_wave": 30, "head_frequency": 0.8,
        "noise_amount": 5, "noise_frequency": 1.5,
    },
    "happy_strong": {
        "speed_base": 0.85, "speed_wave": 0.45, "speed_frequency": 0.4, "speed_phase": 90,
        "burst_time": 0.0, "stop_time": 0.0, "max_acceleration": 3.0,
        "direction": 0, "direction_wave": 0, "direction_frequency": 0.0, "direction_phase": 0,
        "loop_rate": 0.4, "max_turn_speed": 400,
        "head_angle": 0, "head_wave": 50, "head_frequency": 1.1,
        "noise_amount": 10, "noise_frequency": 2.0,
    },
    # Angry: sudden charges at the viewer with full stops, head locked on
    "angry_mild": {
        "speed_base": 0.9, "speed_wave": 0.0, "speed_frequency": 0.0, "speed_phase": 0,
        "burst_time": 0.45, "stop_time": 1.15, "max_acceleration": 2.5,
        "direction": 0, "direction_wave": 0, "direction_frequency": 0.0, "direction_phase": 0,
        "loop_rate": 0.0, "max_turn_speed": 400,
        "head_angle": 0, "head_wave": 0, "head_frequency": 0.0,
        "noise_amount": 6, "noise_frequency": 6.0,
    },
    #Testing angry parameters
    "angry_mild_test": {
        "speed_base": 0.9, "speed_wave": 0.0, "speed_frequency": 0.0, "speed_phase": 0,
        "burst_time": 0.45, "stop_time": 0.8, "max_acceleration": 2.5,
        "direction": 0, "direction_wave": 45, "direction_frequency": 0.3125, "direction_phase": -84,
        "loop_rate": 0.0, "max_turn_speed": 400,
        "head_angle": 0, "head_wave": 0, "head_frequency": 0.0,
        "noise_amount": 6, "noise_frequency": 6.0,
    },
    "angry_strong": {
        "speed_base": 1.5, "speed_wave": 0.0, "speed_frequency": 0.0, "speed_phase": 0,
        "burst_time": 0.4, "stop_time": 1.4, "max_acceleration": 4.0,
        "direction": 0, "direction_wave": 0, "direction_frequency": 0.0, "direction_phase": 0,
        "loop_rate": 0.0, "max_turn_speed": 400,
        "head_angle": 0, "head_wave": 0, "head_frequency": 0.0,
        "noise_amount": 12, "noise_frequency": 8.0,
    },
    # Sad: turns its back on the viewer and slowly drifts away
    "sad_mild": {
        "speed_base": 0.35, "speed_wave": 0.05, "speed_frequency": 0.20, "speed_phase": 0,
        "burst_time": 0.0, "stop_time": 0.0, "max_acceleration": 0.3,
        "direction": 165, "direction_wave": 5, "direction_frequency": 0.10, "direction_phase": 0,
        "loop_rate": 0.0, "max_turn_speed": 70,
        "head_angle": 150, "head_wave": 0, "head_frequency": 0.0,
        "noise_amount": 1, "noise_frequency": 0.3,
    },
    "sad_strong": {
        "speed_base": 0.20, "speed_wave": 0.08, "speed_frequency": 0.25, "speed_phase": 0,
        "burst_time": 0.0, "stop_time": 0.0, "max_acceleration": 0.15,
        "direction": 170, "direction_wave": 8, "direction_frequency": 0.10, "direction_phase": 0,
        "loop_rate": 0.0, "max_turn_speed": 45,
        "head_angle": 215, "head_wave": 0, "head_frequency": 0.0,
        "noise_amount": 1, "noise_frequency": 0.3,
    },
    # Calm: slow wide arcs from side to side, head sweeps slowly
    "calm_mild": {
        "speed_base": 0.0, "speed_wave": 0.50, "speed_frequency": 0.125, "speed_phase": 50,
        "burst_time": 0.0, "stop_time": 0.0, "max_acceleration": 0.6,
        "direction": 90, "direction_wave": 20, "direction_frequency": 0.125, "direction_phase": -40,
        "loop_rate": 0.0, "max_turn_speed": 90,
        "head_angle": 0, "head_wave": 20, "head_frequency": 0.125,
        "noise_amount": 2, "noise_frequency": 0.4,
    },
    "calm_strong": {
        "speed_base": 0.0, "speed_wave": 0.75, "speed_frequency": 0.125, "speed_phase": 50,
        "burst_time": 0.0, "stop_time": 0.0, "max_acceleration": 0.8,
        "direction": 90, "direction_wave": 35, "direction_frequency": 0.125, "direction_phase": -40,
        "loop_rate": 0.0, "max_turn_speed": 90,
        "head_angle": 0, "head_wave": 40, "head_frequency": 0.125,
        "noise_amount": 3, "noise_frequency": 0.4,
    },
    # Neutral: constant speed in a straight line, no noise. One rolls across the
    # view, the other one towards the viewer. The second one is there because
    # otherwise only happy and angry come closer, and we could not tell the
    # effect of direction apart from the effect of acceleration.
    "neutral_slow": {
        "speed_base": 0.12, "speed_wave": 0.0, "speed_frequency": 0.0, "speed_phase": 0,
        "burst_time": 0.0, "stop_time": 0.0, "max_acceleration": 1.0,
        "direction": 90, "direction_wave": 0, "direction_frequency": 0.0, "direction_phase": 0,
        "loop_rate": 0.0, "max_turn_speed": 120,
        "head_angle": 90, "head_wave": 0, "head_frequency": 0.0,
        "noise_amount": 0, "noise_frequency": 0.0,
    },
    "neutral_towards": {
        "speed_base": 0.25, "speed_wave": 0.0, "speed_frequency": 0.0, "speed_phase": 0,
        "burst_time": 0.0, "stop_time": 0.0, "max_acceleration": 1.0,
        "direction": 0, "direction_wave": 0, "direction_frequency": 0.0, "direction_phase": 0,
        "loop_rate": 0.0, "max_turn_speed": 120,
        "head_angle": 0, "head_wave": 0, "head_frequency": 0.0,
        "noise_amount": 0, "noise_frequency": 0.0,
    },
    # Practice: only used to explain the survey, never analysed
    "practice": {
        "speed_base": 0.16, "speed_wave": 0.0, "speed_frequency": 0.0, "speed_phase": 0,
        "burst_time": 0.0, "stop_time": 0.0, "max_acceleration": 1.0,
        "direction": -90, "direction_wave": 0, "direction_frequency": 0.0, "direction_phase": 0,
        "loop_rate": 0.0, "max_turn_speed": 120,
        "head_angle": -90, "head_wave": 0, "head_frequency": 0.0,
        "noise_amount": 0, "noise_frequency": 0.0,
    },
}
