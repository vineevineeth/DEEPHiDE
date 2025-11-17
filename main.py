import sys
from PIL import Image

BANNER = r"""
██████╗ ███████╗███████╗██████╗ ██╗  ██╗██╗██████╗ ███████╗
██╔══██╗██╔════╝██╔════╝██╔══██╗██║  ██║██║██╔══██╗██╔════╝
██║  ██║█████╗  █████╗  ██████╔╝███████║██║██║  ██║█████╗  
██║  ██║██╔══╝  ██╔══╝  ██╔═══╝ ██╔══██║██║██║  ██║██╔══╝  
██████╔╝███████╗███████╗██║     ██║  ██║██║██████╔╝███████╗
╚═════╝ ╚══════╝╚══════╝╚═╝     ╚═╝  ╚═╝╚═╝╚═════╝ ╚══════╝
"""

USAGE = '''
DEEPHiDE: Multi-type steganography tool (image/audio/text)
Usage:
    python main.py [FLAG] [OPTIONS]

Flags:
    --image     : Image steganography
    --audio     : Audio steganography
    --text      : Text steganography
    --help      : Show this help message

Examples:
    python main.py --image
    python main.py --audio
    python main.py --text
'''

def main_menu():
    print(BANNER)
    print("DEEPHiDE: Multi-type steganography tool - Hide and Extract secrets easily!\n")
    print("Choose an option:")
    print("  1. Image steganography")
    print("  2. Audio steganography")
    print("  3. Text steganography")
    print("  4. Help / Usage")
    print("  0. Exit\n")

def help_menu():
    print(USAGE)

def image_menu():
    while True:
        print("\n[Image Steganography]")
        print("  1. Hide secret in image")
        print("  2. Extract secret from image")
        print("  0. Back to main menu")
        choice = input("Choose option: ").strip()
        if choice == "1":
            image_hide_secret()
        elif choice == "2":
            image_extract_secret()
        elif choice == "0":
            break
        else:
            print("Invalid option. Please choose again.\n")

def audio_menu():
    print("\n[Audio Steganography]")
    print("  1. Hide secret in audio (coming soon)")
    print("  2. Extract secret from audio (coming soon)")
    print("  0. Back to main menu")
    input("Press Enter to return…\n")

def text_menu():
    print("\n[Text Steganography]")
    print("  1. Hide secret in text (coming soon)")
    print("  2. Extract secret from text (coming soon)")
    print("  0. Back to main menu")
    input("Press Enter to return…\n")

def image_hide_secret():
    print("\n[Hide Secret in Image]")
    cover_path = input("Enter path to source image (PNG): ").strip()
    secret = input("Enter secret message to hide: ").strip()
    out_path = input("Enter output image file name (PNG): ").strip()
    try:
        encode_image_lsb(cover_path, secret, out_path)
        print(f"Success! Secret hidden. Output saved as: {out_path}\n")
    except Exception as e:
        print(f"[!] Error: {e}\n")

def image_extract_secret():
    print("\n[Extract Secret from Image]")
    stego_path = input("Enter path to image with hidden secret (PNG): ").strip()
    try:
        message = decode_image_lsb(stego_path)
        print("Extracted Secret Message:\n" + "-"*30)
        print(message)
        print("-"*30 + "\n")
    except Exception as e:
        print(f"[!] Error: {e}\n")

def encode_image_lsb(img_path, secret, out_path):
    img = Image.open(img_path)
    if img.mode != 'RGB':
        img = img.convert('RGB')
    data = list(img.getdata())
    secret += chr(0)
    secret_bin = ''.join([format(ord(c), '08b') for c in secret])
    if len(secret_bin) > len(data) * 3:
        raise ValueError("Secret too long for this image size.")
    data_out = []
    secret_idx = 0
    for pixel in data:
        r, g, b = pixel
        lst = [r, g, b]
        for n in range(3):
            if secret_idx < len(secret_bin):
                lst[n] = (lst[n] & ~1) | int(secret_bin[secret_idx])
                secret_idx += 1
        data_out.append(tuple(lst))
    img_out = Image.new(img.mode, img.size)
    img_out.putdata(data_out)
    img_out.save(out_path, "PNG")

def decode_image_lsb(img_path):
    img = Image.open(img_path)
    data = list(img.getdata())
    binstr = ''
    for pixel in data:
        for val in pixel[:3]:
            binstr += str(val & 1)
    chars = []
    for i in range(0, len(binstr), 8):
        byte = binstr[i:i+8]
        ch = chr(int(byte, 2))
        if ch == chr(0):
            break
        chars.append(ch)
    return ''.join(chars)

def parse_flag_mode():
    args = sys.argv[1:]
    if not args or '--help' in args or '-h' in args:
        help_menu()
        return
    if '--image' in args:
        image_menu()
        return
    if '--audio' in args:
        audio_menu()
        return
    if '--text' in args:
        text_menu()
        return
    print("[!] Unknown flag or wrong usage.\n")
    help_menu()

def cli_menu_mode():
    while True:
        main_menu()
        choice = input("Select option: ").strip()
        if choice == "1":
            image_menu()
        elif choice == "2":
            audio_menu()
        elif choice == "3":
            text_menu()
        elif choice == "4":
            help_menu()
            input("Press Enter to return to main menu…")
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.\n")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        parse_flag_mode()
    else:
        cli_menu_mode()
