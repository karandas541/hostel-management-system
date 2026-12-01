from PIL import Image, ImageDraw, ImageFont
import os

os.makedirs("assets", exist_ok=True)
os.makedirs("assets/icons", exist_ok=True)

size = (256, 256)
img = Image.new("RGBA", size, (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Rounded rectangle background with Indigo/Navy theme
bg_color = (15, 23, 42, 255)       # Slate 950
inner_color = (99, 102, 241, 255)   # Indigo 500
accent_gold = (245, 158, 11, 255)   # Amber 500
white = (255, 255, 255, 255)

# Outer card
draw.rounded_rectangle([(8, 8), (248, 248)], radius=48, fill=bg_color, outline=inner_color, width=4)

# Inner badge
draw.rounded_rectangle([(32, 32), (224, 224)], radius=36, fill=(30, 41, 59, 255))

# Roof / Building roof peak
draw.polygon([(128, 52), (60, 112), (196, 112)], fill=accent_gold)

# Pillar / Building body
draw.rectangle([(80, 112), (176, 204)], fill=inner_color)

# Central "H" emblem
draw.rectangle([(98, 128), (112, 190)], fill=white)
draw.rectangle([(144, 128), (158, 190)], fill=white)
draw.rectangle([(112, 152), (144, 166)], fill=white)

# Save master PNG
img.save("assets/icon.png", format="PNG")
img.save("assets/icons/icon.png", format="PNG")

# Save multi-size Windows ICO
icon_sizes = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]
img.save("assets/icon.ico", format="ICO", sizes=icon_sizes)
img.save("assets/icons/icon.ico", format="ICO", sizes=icon_sizes)

print("Application icon generated successfully at assets/icon.ico and assets/icon.png")
