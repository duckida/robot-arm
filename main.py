import json
import time
from os import system

from gpiozero import AngularServo

from geminiprovider import GeminiProvider

# GPIO setup
tilt = AngularServo(
    6, min_angle=-60, max_angle=60, min_pulse_width=0.001, max_pulse_width=0.002
)
pan = AngularServo(
    26, min_angle=-80, max_angle=80, min_pulse_width=0.001, max_pulse_width=0.002
)


# AI setup
ai = GeminiProvider()


def move_pan(angle):
    pan.angle = angle
    time.sleep(0.4)
    pan.detach()


def move_tilt(angle):
    tilt.angle = angle
    time.sleep(0.4)
    tilt.detach()


def move_to_object(
    dictionary, target
):  # moves to object `target` from `dictionary` of objects
    object_position_in_array = 9999  # dummy value for not found

    while object_position_in_array == 9999:
        for i in range(len(dictionary)):
            if dictionary[i]["label"] == target:
                object_position_in_array = i

    pan_angle, tilt_angle = ai.normalize_to_pantilt(
        dictionary[object_position_in_array]["point"]
    )
    move_pan(pan_angle)
    time.sleep(1)
    move_tilt(tilt_angle)


def test_servo():
    print("Going to 80...")
    pan.angle = 80
    time.sleep(2)

    print("Going to -80...")
    pan.angle = -80
    time.sleep(2)

    pan.detach()
    print("Done!")


def ask_and_move():
    system("rpicam-jpeg --output image.png --timeout -1")  # take photo
    analysis = ai.classify_objects("image.png")
    print(analysis)

    target = input("Which object to go to?")
    move_to_object(analysis, target)


def main():
    move_pan(0)
    while True:
        ask_and_move()


if __name__ == "__main__":
    main()
