"""
Main Author: Rakesh Lakshmanan
Noisy Text CAPTCHA Generator Module
Generates noisy text-based CAPTCHA images with randomized parameters
"""
import os
import random
import io
from PIL import Image, ImageDraw, ImageFont, ImageFilter


def generate_noisy_text_captcha(
        text="How many cars are shown in the video?",
        width=None,  # Will be randomized
        height=None,  # Will be randomized
        font_size=None  # Will be randomized
):
    """
    Generate a noisy CAPTCHA image with randomized parameters
    All visual aspects are randomized to prevent pattern recognition
    """

    # ==========================================
    # RANDOMIZE ALL PARAMETERS
    # ==========================================

    # Random image dimensions (keeping reasonable bounds for readability)
    if width is None:
        width = random.randint(500, 700)
    if height is None:
        height = random.randint(150, 250)

    # Random font size (based on image size)
    if font_size is None:
        font_size = random.randint(22, 36)

    # Random background color (light colors for contrast)
    bg_colors = [
        (245, 245, 250),  # Light blue-gray
        (250, 248, 245),  # Warm white
        (245, 250, 245),  # Light green tint
        (255, 250, 245),  # Cream
        (248, 248, 255),  # Ghost white
        (250, 245, 255),  # Lavender
        (255, 248, 248),  # Snow
    ]
    bg_color = random.choice(bg_colors)

    # Random text color (dark colors for visibility)
    text_colors = [
        (20, 20, 40),  # Dark blue-black
        (40, 20, 20),  # Dark red-black
        (20, 40, 20),  # Dark green-black
        (30, 30, 30),  # Very dark gray
        (50, 25, 0),  # Dark brown
        (0, 30, 50),  # Dark blue
        (40, 0, 40),  # Dark purple
    ]
    text_color = random.choice(text_colors)

    # Random shadow color (medium gray tones)
    shadow_colors = [
        (180, 180, 180),
        (160, 170, 180),
        (190, 180, 170),
        (170, 180, 190),
        (175, 175, 185),
    ]
    shadow_color = random.choice(shadow_colors)

    # Random shadow offset
    shadow_offset_x = random.randint(1, 4)
    shadow_offset_y = random.randint(1, 4)

    # ==========================================
    # CREATE IMAGE
    # ==========================================

    image = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(image)

    # ==========================================
    # RANDOMIZE FONT SELECTION
    # ==========================================

    font_options = [
        "arial.ttf",
        "Arial.ttf",
        "arialbd.ttf",  # Arial Bold
        "times.ttf",
        "timesbd.ttf",  # Times Bold
        "calibri.ttf",
        "calibrib.ttf",  # Calibri Bold
        "verdana.ttf",
        "verdanab.ttf",  # Verdana Bold
        "georgia.ttf",
        "georgiab.ttf",  # Georgia Bold
        "comic.ttf",
        "comicbd.ttf",  # Comic Sans Bold
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf",
        "C:\\Windows\\Fonts\\times.ttf",
        "C:\\Windows\\Fonts\\calibri.ttf",
        "C:\\Windows\\Fonts\\verdana.ttf",
        "C:\\Windows\\Fonts\\georgia.ttf",
    ]

    # Shuffle and try fonts randomly
    random.shuffle(font_options)

    font = None
    for font_path in font_options:
        try:
            font = ImageFont.truetype(font_path, font_size)
            break
        except:
            continue

    if font is None:
        font = ImageFont.load_default()

    # ==========================================
    # TEXT RENDERING WITH WORD WRAP
    # ==========================================

    words = text.split()
    lines = []
    current_line = []

    padding = random.randint(30, 60)  # Random padding

    for word in words:
        test_line = ' '.join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] - bbox[0] < width - padding:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]

    if current_line:
        lines.append(' '.join(current_line))

    # Random line spacing
    line_spacing = random.randint(5, 15)
    line_height = font_size + line_spacing
    total_height = len(lines) * line_height
    start_y = (height - total_height) // 2

    # Draw text with shadow
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        text_width = bbox[2] - bbox[0]
        x = (width - text_width) // 2
        y = start_y + (i * line_height)

        # Draw shadow
        draw.text((x + shadow_offset_x, y + shadow_offset_y), line, font=font, fill=shadow_color)
        # Draw main text
        draw.text((x, y), line, font=font, fill=text_color)

    # ==========================================
    # RANDOMIZED NOISE GENERATION
    # ==========================================

    # Random number of straight noise lines
    num_lines = random.randint(10, 18)
    for _ in range(num_lines):
        line_color = (
            random.randint(140, 210),
            random.randint(140, 210),
            random.randint(140, 210)
        )
        draw.line(
            (random.randint(0, width), random.randint(0, height),
             random.randint(0, width), random.randint(0, height)),
            fill=line_color,
            width=random.randint(1, 3)
        )

    # Random number of noise points
    num_points = random.randint(150, 300)
    for _ in range(num_points):
        draw.point(
            (random.randint(0, width), random.randint(0, height)),
            fill=(random.randint(140, 240), random.randint(140, 240), random.randint(140, 240))
        )

    # Random curved noise lines
    num_curves = random.randint(4, 10)
    for _ in range(num_curves):
        start_x = random.randint(0, width)
        start_y = random.randint(0, height)
        points = [(start_x, start_y)]
        num_segments = random.randint(3, 6)
        for j in range(num_segments):
            points.append((
                points[-1][0] + random.randint(-60, 60),
                points[-1][1] + random.randint(-40, 40)
            ))
        curve_color = (
            random.randint(150, 210),
            random.randint(150, 210),
            random.randint(150, 210)
        )
        draw.line(points, fill=curve_color, width=random.randint(1, 2))

    # ==========================================
    # RANDOM TRANSFORMATIONS
    # ==========================================

    # Random affine transformation (skew/rotation)
    transform_strength = random.uniform(0.05, 0.12)
    image = image.transform(
        (width, height),
        Image.AFFINE,
        (1, random.uniform(-transform_strength, transform_strength), 0,
         random.uniform(-transform_strength, transform_strength), 1, 0),
        resample=Image.BILINEAR,
    )

    # Random blur intensity
    blur_radius = random.uniform(0.3, 1.0)
    image = image.filter(ImageFilter.GaussianBlur(radius=blur_radius))

    # Randomly apply additional effects
    if random.random() > 0.5:
        # Add slight noise texture
        image = image.filter(ImageFilter.SHARPEN)

    if random.random() > 0.6:
        # Add edge enhancement occasionally
        image = image.filter(ImageFilter.EDGE_ENHANCE)

    # ==========================================
    # CONVERT TO BYTES
    # ==========================================

    output = io.BytesIO()
    image.save(output, format="PNG")
    output.seek(0)

    return text, output.getvalue()