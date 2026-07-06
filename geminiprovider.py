import json
from os import getenv

from dotenv import load_dotenv
from google import genai
from google.genai import types

from aiprovider import AIProvider


class GeminiProvider(AIProvider):
    PROMPT = """
              Point to no more than 10 items in the image. The label returned
              should be an identifying name for the object detected.
              The answer should follow the JSON format: [{"point": <point>,
              "label": <label1>}, ...]. The points are in [y, x] format
              normalized to 0-1000. Do not use markdown code fences. Output only the JSON.
            """

    def __init__(self):
        load_dotenv()  # Fetches API key from .env file
        api_key = getenv("GEMINI_API_KEY")
        self.client = genai.Client(api_key=api_key)

    def classify_objects(self, image_path):
        # Open the image
        with open(image_path, "rb") as f:
            image_bytes = f.read()

        # Get the response from AI
        response = self.client.models.generate_content(
            model="gemini-robotics-er-1.6-preview",
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/png",
                ),
                self.PROMPT,
            ],
            config=types.GenerateContentConfig(
                temperature=1.0, thinking_config=types.ThinkingConfig(thinking_budget=0)
            ),
        )

        return json.loads(response.text)  # return dictionary of response

    def normalize_to_pantilt(self, ai_point):
        # This function is written by Gemini AI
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
