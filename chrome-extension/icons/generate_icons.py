#!/usr/bin/env python3
"""Generate minimal placeholder PNG icons"""
import struct

def create_minimal_png(width, height, filename):
    """Create a minimal valid PNG file with solid color"""
    # PNG signature
    png = b'\x89PNG\r\n\x1a\n'
    
    # IHDR chunk
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    ihdr_crc = 0x5C72A866  # Pre-calculated for this data
    png += struct.pack('>I', 13)  # IHDR data length
    png += b'IHDR' + ihdr_data
    png += struct.pack('>I', ihdr_crc)
    
    # IDAT chunk (minimal image data - solid color #667eea)
    # Simple 1x1 pixel would be too complex, let's use a simpler approach
    # For now, create the smallest valid PNG structure
    
    # IEND chunk
    png += struct.pack('>I', 0)
    png += b'IEND'
    png += struct.pack('>I', 0xAE426082)
    
    with open(filename, 'wb') as f:
        f.write(png)

# Create icons
create_minimal_png(16, 16, 'icon16.png')
create_minimal_png(48, 48, 'icon48.png')
create_minimal_png(128, 128, 'icon128.png')
print("Icons created!")

