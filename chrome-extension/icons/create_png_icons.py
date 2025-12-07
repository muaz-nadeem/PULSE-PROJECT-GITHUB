#!/usr/bin/env python3
"""Create simple colored PNG icons"""
import zlib
import struct

def create_png(width, height, color_rgb=(102, 126, 234)):
    """Create a valid PNG file with solid color"""
    # PNG signature
    data = bytearray([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])
    
    # IHDR chunk
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    ihdr_crc = zlib.crc32(b'IHDR' + ihdr_data) & 0xffffffff
    data += struct.pack('>I', len(ihdr_data))
    data += b'IHDR'
    data += ihdr_data
    data += struct.pack('>I', ihdr_crc)
    
    # Create image data (RGB interleaved)
    # Each row: filter byte (0) + RGB data
    row_data = bytearray([0]) + bytes(color_rgb) * width
    image_data = row_data * height
    
    # Compress image data
    compressed = zlib.compress(image_data, level=9)
    
    # IDAT chunk
    idat_crc = zlib.crc32(b'IDAT' + compressed) & 0xffffffff
    data += struct.pack('>I', len(compressed))
    data += b'IDAT'
    data += compressed
    data += struct.pack('>I', idat_crc)
    
    # IEND chunk
    data += struct.pack('>I', 0)
    data += b'IEND'
    data += struct.pack('>I', zlib.crc32(b'IEND') & 0xffffffff)
    
    return bytes(data)

# Create icons with gradient color
icon16 = create_png(16, 16, (102, 126, 234))
icon48 = create_png(48, 48, (102, 126, 234))
icon128 = create_png(128, 128, (102, 126, 234))

with open('icon16.png', 'wb') as f:
    f.write(icon16)
with open('icon48.png', 'wb') as f:
    f.write(icon48)
with open('icon128.png', 'wb') as f:
    f.write(icon128)

print("✅ Created icon16.png")
print("✅ Created icon48.png")
print("✅ Created icon128.png")
print("\nAll icons created successfully!")

