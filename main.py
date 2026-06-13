import json
import time
from os import getenv, system

from dotenv import load_dotenv
from google import genai
from google.genai import types
from gpiozero import AngularServo

# GPIO setup
tilt = AngularServo(
    6, min_angle=-60, max_angle=60, min_pulse_width=0.001, max_pulse_width=0.002
)
pan = AngularServo(
    26, min_angle=-80, max_angle=80, min_pulse_width=0.001, max_pulse_width=0.002
)


# AI setup
PROMPT = """
          Point to no more than 10 items in the image. The label returned
          should be an identifying name for the object detected.
          The answer should follow the JSON format: [{"point": <point>,
          "label": <label1>}, ...]. The points are in [y, x] format
          normalized to 0-1000. Do not use markdown code fences. Output only the JSON.
        """

load_dotenv()
api_key = getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)


def analyze():
    system("rpicam-jpeg --output image.png --timeout -1")
    with open("image.png", "rb") as f:
        image_bytes = f.read()

    response = client.models.generate_content(
        model="gemini-robotics-er-1.6-preview",
        contents=[
            types.Part.from_bytes(
                data=image_bytes,
                mime_type="image/png",
            ),
            PROMPT,
        ],
        config=types.GenerateContentConfig(
            temperature=1.0, thinking_config=types.ThinkingConfig(thinking_budget=0)
        ),
    )

    return json.loads(response.text)


def map_point_to_pantilt(ai_point):  # This function is written by Gemini AI
    """
    Maps Gemini [y, x] (0-1000) directly to a pan-tilt kit
    with limits: Pan (-80 to +80), Tilt (-60 to +60).
    """
    target_y, target_x = ai_point[0], ai_point[1]

    # 1. Normalize the coordinates relative to the center (-1.0 to 1.0 range)
    # Right is positive, Left is negative
    norm_x = (500 - target_x) / 500.0

    # Up is positive, Down is negative (inverting Y axis)
    norm_y = (500 - target_y) / 500.0

    # 2. Scale up to your kit's physical degree limitations
    pan_angle = norm_x * 80.0
    tilt_angle = norm_y * 60.0

    # 3. Guard constraints to guarantee you stay within safety boundaries
    pan_angle = max(-80.0, min(80.0, pan_angle))
    tilt_angle = max(-60.0, min(60.0, tilt_angle))

    return round(pan_angle, 2), round(tilt_angle, 2)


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

    pan_angle, tilt_angle = map_point_to_pantilt(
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
    analysis = analyze()
    print(analysis)
    target = input("Which object to go to?")
    move_to_object(analysis, target)


def main():
    move_pan(0)
    while True:
        ask_and_move()


if __name__ == "__main__":
    main()
