import os
import requests
from io import BytesIO
from PIL import Image
from google import genai
import tempfile


class GeminiImageGenerator:
    def __init__(self, api_key: str, examples_dir: str = "assets/examples"):
        try:
            """
            Initialize the Gemini Image Generator
            :param api_key: Your Gemini API key
            :param examples_dir: Folder containing example/reference images
            """
            self.client = genai.Client(api_key=api_key)
            self.examples_dir = examples_dir
            # self.example_image = self._load_example_image()
        except Exception as e:
            print(f"❌ Error: {e}")
            return None

    def _load_example_image(self, profession: str, gender: str):
        """
        Load a single example image matching '{title}-{gender}.png' from examples_dir
        """
        try:
            filename = f"{profession.lower()}-{gender.lower()}.png"
            img_path = os.path.join(self.examples_dir, filename)

            if os.path.exists(img_path):
                return Image.open(img_path)
            else:
                print(f"❌ Example image not found: {img_path}")
                return None
        except Exception as e:
            print(f"❌ Error: {e}")
            return None

    def _load_person_image(self, image_path_or_url: str):
        try:
            """Load an image from local path or URL"""
            if image_path_or_url.startswith("http://") or image_path_or_url.startswith("https://"):
                # Download image from URL to temporary file
                response = requests.get(image_path_or_url)
                response.raise_for_status()
                return Image.open(BytesIO(response.content))
            else:
                # Local file
                return Image.open(image_path_or_url)
        except Exception as e:
            print(f"❌ Error: {e}")
            return None

    def generate_character(
        self,
        person_image_path_or_url: str,
        title: str = "Future Badminton Player",
        profession: str = "badminton player",
        gender: str = "male",
        output_path: str = "badminton_player.png",
        width: int = 1024,
        height: int = 1024,
        person_max_width: int = 330,
        person_max_height: int = 800,
    ):
        try:
            """
            Generate a badminton player image
            :param person_image_path_or_url: Local path or URL for the person image
            :param output_path: Where to save the generated image
            :param width: Output image width
            :param height: Output image height
            :param person_max_width: Max width for the person in the composition
            :param person_max_height: Max height for the person
            """
            person_image = self._load_person_image(person_image_path_or_url)

            prompt = f"""
            Instructions:
            1. Use the first image as the person image.
            2. Use the second image as the example image.

            Design & Formatting Requirements:
            - Add color to character accordinhg to color of the person and make face look same.
            - Don't chnage any color of anything or layout placement of any other items except the person's face.
            - Don't place any watermark from person's image to on the generated image.
            - Replace the face in the example image with the person's face from the first image.
            - Ensure the generated image fills the entire canvas of {width}x{height}.
            - Expand the background, gradients, and decorative elements to fill all negative space while keeping composition visually balanced.
            - The person should be positioned on the left, similar to the example image.
            - Person width should not exceed {person_max_width}px and height should not exceed {person_max_height}px.
            - Maintain sharpness, high-quality resolution, and a professional look.
            - Ensure overall composition looks natural, dynamic, and visually appealing.

            Notes:
            - Background elements can extend beyond the original example to fill the space.
            - Avoid cutting off key elements or leaving large empty areas.
            """
            example_image = self._load_example_image(profession, gender)

            contents = [person_image] + [example_image] + [prompt]

            response = self.client.models.generate_content(
                model="gemini-2.5-flash-image-preview",
                contents=contents
            )

            image_parts = [
                part.inline_data.data
                for part in response.candidates[0].content.parts
                if part.inline_data
            ]

            if image_parts:
                generated_image = Image.open(BytesIO(image_parts[0]))
                generated_image.save(output_path)
                print(f"✅ Generated image saved at: {output_path}")
                return generated_image
            else:
                raise RuntimeError("No image returned from Gemini API.")
        except Exception as e:
            print(f"❌ Error: {e}")
            return None

