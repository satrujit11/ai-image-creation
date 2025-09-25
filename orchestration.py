import tempfile
import boto3
from gemini import GeminiImageGenerator
from quote import GeminiQuoteGenerator
from composer import NanoBananaComposer
import os
import shutil


class DreamBoardService:
    def __init__(self, api_key: str, s3_bucket: str, s3_client=None, output_dir="output"):
        try:
            self.image_generator = GeminiImageGenerator(api_key)
            self.quote_generator = GeminiQuoteGenerator(api_key)
            self.composer = NanoBananaComposer()
            self.s3_bucket = s3_bucket
            self.s3_client = s3_client or boto3.client("s3")

            # self.output_dir = output_dir
            # os.makedirs(self.output_dir, exist_ok=True)
        except Exception as e:
            print(f"❌ Error: {e}")
            return None

    def create_dream_board(self, person_url: str, name: str, gender: str, profession: str) -> str:
        try:
            # 1. Generate nano-banana image
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp_image:
                self.image_generator.generate_character(
                    person_image_path_or_url=person_url,
                    title=f"Future {profession.title()}",
                    profession=profession,
                    gender=gender,
                    output_path=tmp_image.name
                )
                nano_image_path = tmp_image.name

            # 2. Generate quote
            quote = self.quote_generator.generate_quote(profession)

            # 3. Compose final poster with *single image*
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp_output:
                final_path = self.composer.process(
                    nano_image_path=nano_image_path,
                    profession=f"Future {profession}",
                    name=name,
                    quote=quote,
                    output_path=tmp_output.name
                )

            # # 3a. Copy final image to output_dir for local testing
            # local_copy_path = os.path.join(self.output_dir, f"{name}_{profession}.png")
            # shutil.copy(final_path, local_copy_path)

            # 4. Upload to S3
            key = f"dream_boards/{name}_{profession}.png"
            self.s3_client.upload_file(final_path, self.s3_bucket, key, ExtraArgs={"ContentType": "image/png"})

            return f"https://{self.s3_bucket}.s3.amazonaws.com/{key}"
        except Exception as e:
            print(f"❌ Error: {e}")
            return None

