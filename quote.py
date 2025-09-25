from google import genai


class GeminiQuoteGenerator:
    def __init__(self, api_key: str):
        try:
            self.client = genai.Client(api_key=api_key)
        except Exception as e:
            print(f"❌ Error: {e}")
            return None

    def generate_quote(self, profession: str) -> str:
        try:
            prompt = f"""
            You are an expert content writer. You are writing an inspiration dream board content for children who mention their dream job.
            Generate a dream board content for "{profession}".

            Example1:
            User: Doctor
            System: Your kindness and care will heal people, bring hope to those in need and make the world a brighter place.

            Example2:
            User: Professor
            System: Your curiosity and wisdom will light up classrooms and hearts, shaping a world full of knowledge and wonder.

            Instructions:
            1. The content needs to be in second person.
            2. Limit the content wording less than 20 words.
            """

            response = self.client.models.generate_content(
                model="gemini-1.5-flash",  # use text-only model
                contents=[prompt]
            )

            return response.candidates[0].content.parts[0].text.strip()
        except Exception as e:
            print(f"❌ Error: {e}")
            return None

