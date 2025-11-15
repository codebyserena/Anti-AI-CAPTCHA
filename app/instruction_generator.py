import os
import random
import string
import io
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import os, random, io
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from flask import current_app


def generate_noisy_text_captcha(
        text="How many cars are shown in the video?",
        width=380,
        height=120,
        font_size=22
    ):




    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)


    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()


    draw.text(
        (10, 10),
        text,
        font=font,
        fill="black"
    )


    for _ in range(8):
        draw.line(
            (random.randint(0, width), random.randint(0, height),
             random.randint(0, width), random.randint(0, height)),
            fill=(150, 150, 150),
            width=1
        )

    for _ in range(120):
        draw.point(
            (random.randint(0, width), random.randint(0, height)),
            fill=(random.randint(120,255), random.randint(120,255), random.randint(120,255))
        )


    image = image.transform(
        (width, height),
        Image.AFFINE,
        (1, random.uniform(-0.1, 0.1), 0,
         random.uniform(-0.05, 0.05), 1, 0),
        resample=Image.BILINEAR,
    )


    output = io.BytesIO()
    image.save(output, format="PNG")
    output.seek(0)

    return text, output.getvalue()
