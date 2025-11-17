# DEEPHiDE

**DEEPHiDE** is a powerful command-line steganography toolkit for images, audio (WAV), and text files, with optional AES encryption. Hide and extract secret messages inside files with ease!

## Features

- Image steganography (PNG, BMP) with LSB method
- Audio steganography for WAV files
- Text steganography using invisible whitespace
- AES password encryption support for all types
- User-friendly CLI menu and flag-driven interface
- Progress indicators for large files
- Robust error handling and validation

## Installation

1. Make sure you have Python 3 installed.
2. Install required libraries:

pip install -r requirements.txt

## Usage

### Interactive Menu
Run without arguments for menu mode:
python main.py

### CLI Flags
Example: Hide a secret in an image (encrypted)
python main.py --image --hide --file input.png --out stego.png --secret "My secret message" --enc

Example: Extract from stego image (encrypted)
python main.py --image --extract --file stego.png --enc

Use `--help` to see all options.

### Supported Types
- Images: PNG, BMP
- Audio: WAV (PCM 16bit)
- Text: TXT

## Disclaimer

For educational and research use only.

---

By [Vineevineeth]