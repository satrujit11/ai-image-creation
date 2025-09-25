import os
import requests
from io import BytesIO
from PIL import Image
from google import genai
import tempfile


class GeminiImageGenerator:
    def __init__(self, api_key: str, examples_dir: str = "assets/examples/images"):
        try:
            """
            Initialize the Gemini Image Generator
            :param api_key: Your Gemini API key
            :param examples_dir: Folder containing example/reference images
            """
            self.client = genai.Client(api_key=api_key)
            self.examples_dir = examples_dir
            self.example_images = self._load_example_images()
        except Exception as e:
            print(f"❌ Error: {e}")
            return None

    def _load_example_images(self):
        try:
            """Load all example images from examples_dir"""
            images = []
            if os.path.exists(self.examples_dir):
                for file in os.listdir(self.examples_dir):
                    if file.lower().endswith((".png", ".jpg", ".jpeg")):
                        img_path = os.path.join(self.examples_dir, file)
                        images.append(Image.open(img_path))
            return images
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
        profession: str = "Badminton Player",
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
            Generate an image for “indian {profession}” with gender {gender}, following the style of the attached example images and use the face of the first image and imagine how that person will look when they growup to make it more realistic.
            Design & Formatting Requirements:
            Composition, layout, and overall feel should match the attached example images.
            And characters should be from waist up only.
            Image should be {width}x{height}.
            The generated person should be at the left-most side.
            Person width shouldn't exceed {person_max_width}px and height shouldn't exceed {person_max_height}px.
            Fill the negative space with appropeiate background in same design system and style as character, don't leave any negative space .
            """

            contents = [person_image] + self.example_images + [prompt]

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

