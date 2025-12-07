#!/usr/bin/env python3
"""Create simple placeholder icons for Chrome extension"""
from PIL import Image, ImageDraw
import os

# Create icons directory if it doesn't exist
os.makedirs("icons", exist_ok=True)

def create_icon(size, filename):
    """Create a simple gradient icon"""
    # Create image with gradient background
    img = Image.new('RGB', (size, size), color=(102, 126, 234))
    draw = ImageDraw.Draw(img)
    
    # Draw a simple pulse/activity icon
    center = size // 2
    
    # Draw a circle in the center
    circle_size = size // 3
    draw.ellipse(
        [center - circle_size, center - circle_size, 
         center + circle_size, center + circle_size],
        fill=(255, 255, 255, 200)
    )
    
    # Draw lines radiating outward (pulse effect)
    for i in range(4):
        angle = i * 90
        import math
        x1 = center + int(circle_size * 0.7 * math.cos(math.radians(angle)))
        y1 = center + int(circle_size * 0.7 * math.sin(math.radians(angle)))
        x2 = center + int(circle_size * 1.5 * math.cos(math.radians(angle)))
        y2 = center + int(circle_size * 1.5 * math.sin(math.radians(angle)))
        draw.line([x1, y1, x2, y2], fill=(255, 255, 255, 150), width=max(1, size//32))
    
    img.save(filename)
    print(f"Created {filename} ({size}x{size})")

# Create icons in different sizes
create_icon(16, "icons/icon16.png")
create_icon(48, "icons/icon48.png")
create_icon(128, "icons/icon128.png")

print("All icons created successfully!")

