import os
import re
from PIL import Image, ImageDraw, ImageFont


class NanoBananaComposer:
    def __init__(
        self,
        layers_dir="assets/layers",
        fonts_dir="assets/fonts",
        output_dir="outputs",
        font_file="font.otf",
        target_size=(1024, 1024),
        crop_margin=20
    ):
        self.layers_dir = layers_dir
        self.fonts_dir = fonts_dir
        self.output_dir = output_dir
        self.font_file = os.path.join(fonts_dir, font_file)
        self.target_size = target_size
        self.crop_margin = crop_margin

        os.makedirs(self.output_dir, exist_ok=True)

        # Load layers
        self.layer1 = Image.open(os.path.join(layers_dir, "layer1.png")).convert("RGBA")

        # Load fonts
        self.title_font = ImageFont.truetype(self.font_file, 24)
        self.profession_font = ImageFont.truetype(self.font_file, 24)
        self.name_font = ImageFont.truetype(self.font_file, 24)

        # Colors
        self.text_color = (255, 255, 255, 255)
        self.outline_color = (255, 255, 255, 255)

    # ---------------------------
    # Helpers
    # ---------------------------
    def draw_text_outline(self, draw, position, text, font):
        x, y = position
        # thinner offsets (diagonals + slight left/right)
        for dx, dy in [(-0.5, 0), (0.5, 0), (0, -0.5), (0, 0.5)]:
            draw.text((x + dx, y + dy), text, font=font, fill=self.outline_color)
        draw.text((x, y), text, font=font, fill=self.text_color)

    def draw_wrapped_text(self, draw, position, text, font, max_pixel_width, line_spacing=5):
        x, y = position

        paragraphs = text.split("\n")

        for para in paragraphs:
            if not para.strip():
                y += font.size + line_spacing
                continue

            # --- tokenize text into (word, is_bold) tuples ---
            tokens = re.split(r'(<\/?b>)', para)
            words_with_bold = []
            bold = False
            for token in tokens:
                if token == "<b>":
                    bold = True
                elif token == "</b>":
                    bold = False
                elif token.strip():
                    for w in token.split():
                        words_with_bold.append((w, bold))

            # --- wrap and draw line by line ---
            line_words = []
            line_width = 0

            for word, is_bold in words_with_bold:
                word_width = font.getlength(word + " ") if hasattr(font, "getlength") else font.getbbox(word + " ")[2]

                if line_width + word_width <= max_pixel_width:
                    line_words.append((word, is_bold))
                    line_width += word_width
                else:
                    # Draw the line
                    offset_x = x
                    for w, b in line_words:
                        if b:
                            self.draw_text_outline(draw, (offset_x, y), w + " ", font)
                        else:
                            draw.text((offset_x, y), w + " ", font=font, fill=self.text_color)
                        offset_x += font.getlength(w + " ") if hasattr(font, "getlength") else font.getbbox(w + " ")[2]

                    y += font.size + line_spacing
                    line_words = [(word, is_bold)]
                    line_width = word_width

            # Draw leftover words
            if line_words:
                offset_x = x
                for w, b in line_words:
                    if b:
                        self.draw_text_outline(draw, (offset_x, y), w + " ", font)
                    else:
                        draw.text((offset_x, y), w + " ", font=font, fill=self.text_color)
                    offset_x += font.getlength(w + " ") if hasattr(font, "getlength") else font.getbbox(w + " ")[2]
                y += font.size + line_spacing


    def draw_bottom_centered_text(self, draw, text, font, image_width, bottom_y, line_spacing=5):
        lines = text.split("\n")
        y = bottom_y - sum([font.getbbox(line)[3] - font.getbbox(line)[1] + line_spacing for line in lines])
        for line in lines:
            line_width = font.getlength(line) if hasattr(font, "getlength") else font.getbbox(line)[2]
            x = (image_width - line_width) / 2
            self.draw_text_outline(draw, (x, y), line, font)
            y += font.getbbox(line)[3] - font.getbbox(line)[1] + line_spacing

    def get_wrapped_text_height(self, text, font, max_pixel_width, line_spacing=5):
        """
        Calculate the total height of the wrapped text.
        """
        paragraphs = text.split("\n")
        total_height = 0

        for para in paragraphs:
            if not para.strip():
                total_height += font.size + line_spacing
                continue

            # tokenize <b> tags (bold words)
            tokens = re.split(r'(<\/?b>)', para)
            words_with_bold = []
            bold = False
            for token in tokens:
                if token == "<b>":
                    bold = True
                elif token == "</b>":
                    bold = False
                elif token.strip():
                    for w in token.split():
                        words_with_bold.append((w, bold))

            # wrap words
            line_width = 0
            lines = 1  # at least one line per paragraph
            for word, _ in words_with_bold:
                word_width = font.getlength(word + " ") if hasattr(font, "getlength") else font.getbbox(word + " ")[2]
                if line_width + word_width <= max_pixel_width:
                    line_width += word_width
                else:
                    lines += 1
                    line_width = word_width

            total_height += lines * (font.size + line_spacing)

        return total_height


    # ---------------------------
    # Main composer (single image)
    # ---------------------------
    def process(self, nano_image_path, profession="Future Professor", name="Ayush", quote=None, output_path=None):
        nano_image = Image.open(nano_image_path).convert("RGBA")

        # Make white (or near-white) pixels fully transparent
        datas = nano_image.getdata()
        new_data = []
        for item in datas:
            # item = (R, G, B, A)
            if item[0] > 220 and item[1] > 230 and item[2] > 240:  # almost white
                new_data.append((255, 255, 255, 0))  # transparent
            else:
                new_data.append(item)
        nano_image.putdata(new_data)

        scale_factor = 1

        # Maintain aspect ratio
        nano_ratio = nano_image.width / nano_image.height
        target_ratio = self.target_size[0] / self.target_size[1]

        if nano_ratio > target_ratio:
            new_width = self.target_size[0]
            new_height = int(self.target_size[0] / nano_ratio)
        else:
            new_height = self.target_size[1]
            new_width = int(self.target_size[1] * nano_ratio)

        nano_resized = nano_image.resize((int(new_width * scale_factor) , int(new_height* scale_factor)), Image.LANCZOS)

        # Blank canvas
        base = Image.new("RGBA", self.target_size, (255, 255, 255, 255))

        # Paste bottom-left aligned
        paste_x = -50
        paste_y = self.target_size[1] - nano_resized.height + 100
        base.paste(nano_resized, (paste_x, paste_y), nano_resized)

        # Resize and composite layers
        layer1_resized = self.layer1.resize(self.target_size, Image.LANCZOS)
        base = Image.alpha_composite(base, layer1_resized)

        draw = ImageDraw.Draw(base)

        # Quote text
        quote_height = 0
        quote_position = (550, 570)
        if quote:
            self.draw_wrapped_text(draw, quote_position, quote, self.title_font, max_pixel_width=440)
            quote_height = self.get_wrapped_text_height(quote, self.title_font, max_pixel_width=440)

        line_y = quote_position[1] + quote_height + 15  # 10 pixels gap
        line_start_x = 650
        line_end_x = 650 + 200  # same as max_pixel_width
        draw.line((line_start_x, line_y, line_end_x, line_y), fill=self.text_color, width=2)

        # bottom-text
        bottom_text = f"Shining {profession.title()} <b>{name.title()}</b>, just like I wished. \n\n-<b>Maa</b>"
        bottom_title_position = (600, line_y + 15)
        self.draw_wrapped_text(draw, bottom_title_position, bottom_text , self.title_font, max_pixel_width=380)
        # Crop
        base = base.crop((
            self.crop_margin,
            self.crop_margin,
            self.target_size[0] - self.crop_margin,
            self.target_size[1] - self.crop_margin
        ))

        # Save
        if not output_path:
            output_path = os.path.join(self.output_dir, f"final_{os.path.basename(nano_image_path)}")
        base.save(output_path)
        print(f"✅ Saved: {output_path}")
        return output_path
