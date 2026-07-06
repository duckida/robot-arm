# robot-arm

## what?
This is a Gemini Robotics-controlled robot arm prototype using a pan-tilt kit. It uses a camera to scan the area and output a list of objects, which you can choose the arm to move to. 

My next step for this project would be to add a servo claw to be able to pick objects! I also am trying to add a local AI using Ultralytics YOLO models.

Through the project, I learned about classes, especially abstract base classes!

## how?
The whole thing is run in a Python script, which takes a picture, sends it to the Gemini API for processing (which outputs coordinates), converts the coordinates to an angle, and moves the pan-tilt kit there.

## required parts
- Raspberry Pi
- RPi Camera
- Servo pan-tilt kit

## setup instructions
1. Connect the pan-tilt kit to the Pi (tilt servo on GPIO 6, pan on GPIO 26)
2. Connect the camera to the Pi
3. Plug in the Pi, log in and download the code: `git clone https://github.com/duckida/robot-arm`
4. Get a Gemini API key from AI Studio and put it in .env under `GEMINI_API_KEY`
5. Run the code with `uv run main.py`

## ai declaration
AI was used to write the function to convert Gemini coordinates to pan-tilt angles, as well as for general debugging and learning.
