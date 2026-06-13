# servocontroller.py
from gpiozero import AngularServo

tilt = AngularServo(
    6, min_angle=-60, max_angle=60, min_pulse_width=0.001, max_pulse_width=0.002
)
pan = AngularServo(
    26, min_angle=-80, max_angle=80, min_pulse_width=0.001, max_pulse_width=0.002
)
claw = AngularServo(
    5, min_angle=-80, max_angle=80, min_pulse_width=0.001, max_pulse_width=0.002
)


def set_pan(angle):  # -60 to 60º
    pan.angle = angle
    # pan.detach()


def set_tilt(angle):  # -80 to 80º
    tilt.angle = angle
    # tilt.detach()


def set_claw(angle):  # -60 to 60º
    claw.angle = angle
    # claw.detach()
