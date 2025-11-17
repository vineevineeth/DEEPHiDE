import sys
import os
import getpass
import time
from PIL import Image
from Crypto.Cipher import AES
from Crypto.Hash import SHA256
import wave
import numpy as np

BANNER = r"""
██████╗ ███████╗███████╗██████╗ ██╗  ██╗██╗██████╗ ███████╗
██╔══██╗██╔════╝██╔════╝██╔══██╗██║  ██║██║██╔══██╗██╔════╝
██║  ██║█████╗  █████╗  ██████╔╝███████║██║██║  ██║█████╗  
██║  ██║██╔══╝  ██╔══╝  ██╔═══╝ ██╔══██║██║██║  ██║██╔══╝  
██████╔╝███████╗███████╗██║     ██║  ██║██║██████╔╝███████╗
╚═════╝ ╚══════╝╚══════╝╚═╝     ╚═╝  ╚═╝╚═╝╚═════╝ ╚══════╝
"""

USAGE = '''
DEEPHiDE: Multi-type steganography toolkit (image/audio/text) with encryption.
Usage:
    python main.py [FLAG] [OPTIONS]

Flags:
    --image         : Image steganography
    --audio         : Audio steganography (WAV)
    --text          : Text steganography
    --hide          : Hide secret (must pass secret + file)
    --extract       : Extract secret (must pass file)
    --file [path]   : Carrier file to use
    --out [path]    : Output file name (hide mode)
    --secret [msg]  : Secret message (hide mode, optional)
    --enc           : Encrypt secret with password
    --help          : Show this help message

Examples:
    python main.py --image --hide --file example.png --out stego.png
    python main.py --image --extract --file stego.png
    python main.py --text --hide --file data.txt --out stego.txt --secret "My hidden msg" --enc
'''

def main_menu():
    print(BANNER)
    print("DEEPHiDE: Multi-type steganography toolkit - Hide and Extract secrets with encryption!\n")
    print("Choose an option:")
    print("  1. Image steganography")
    print("  2. Audio steganography")
    print("  3. Text steganography")
    print("  4. Help / Usage")
    print("  0. Exit\n")

def show_progress(label, current, total):
    bar_len = 30
    filled = int(bar_len * current / total)
    bar = '=' * filled + ' ' * (bar_len - filled)
    print(f"\r{label} [{bar}] {current}/{total}", end='')
    if current == total:
        print('')

def help_menu():
    print(USAGE)

# ----------- ENCRYPTION ----------
def encrypt_message(message, password):
    key = SHA256.new(password.encode()).digest()
    cipher = AES.new(key, AES.MODE_EAX)
    ciphertext, tag = cipher.encrypt_and_digest(message.encode())
    return cipher.nonce + tag + ciphertext

def decrypt_message(cipherdata, password):
    key = SHA256.new(password.encode()).digest()
    nonce = cipherdata[:16]
    tag = cipherdata[16:32]
    ciphertext = cipherdata[32:]
    cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
    try:
        return cipher.decrypt_and_verify(ciphertext, tag).decode()
    except Exception:
        raise ValueError("Incorrect password or corrupted data.")

# ----------- IMAGE STEGANOGRAPHY ----------
def image_menu():
    while True:
        print("\n[Image Steganography]")
        print("  1. Hide secret in image")
        print("  2. Extract secret from image")
        print("  0. Back to main menu")
        choice = input("Choose option: ").strip()
        if choice == "1":
            image_hide_secret_cli()
        elif choice == "2":
            image_extract_secret_cli()
        elif choice == "0":
            break
        else:
            print("Invalid option. Please choose again.\n")

def image_hide_secret_cli():
    cover_path = input("Source image (PNG/BMP): ").strip()
    if not os.path.isfile(cover_path) or not cover_path.lower().endswith(('.png', '.bmp')):
        print("[!] File not found or unsupported format.")
        return
    secret = input("Secret message to hide: ").strip()
    enc = input("Encrypt secret? (y/n): ").strip().lower() == 'y'
    out_path = input("Output stego image filename (PNG/BMP): ").strip()
    if enc:
        password = getpass.getpass("Enter password for encryption: ")
        secret = encrypt_message(secret, password).hex()
    try:
        encode_image_lsb(cover_path, secret, out_path)
        print(f"\nSuccess! Secret hidden. Output saved as: {out_path}\n")
    except Exception as e:
        print(f"[!] Error: {e}\n")

def image_extract_secret_cli():
    stego_path = input("Stego image (PNG/BMP): ").strip()
    enc = input("Extract encrypted? (y/n): ").strip().lower() == 'y'
    password = None
    if enc:
        password = getpass.getpass("Enter password for decryption: ")
    try:
        secret = decode_image_lsb(stego_path)
        if enc:
            secret_bytes = bytes.fromhex(secret)
            secret = decrypt_message(secret_bytes, password)
        print("\nExtracted Secret Message:\n" + "-"*30)
        print(secret)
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
    for i, pixel in enumerate(data):
        r, g, b = pixel
        lst = [r, g, b]
        for n in range(3):
            if secret_idx < len(secret_bin):
                lst[n] = (lst[n] & ~1) | int(secret_bin[secret_idx])
                secret_idx += 1
        data_out.append(tuple(lst))
        if i % 5000 == 0 or secret_idx == len(secret_bin):
            show_progress("Hiding in image", i+1, len(data))
    img_out = Image.new(img.mode, img.size)
    img_out.putdata(data_out)
    img_out.save(out_path)

def decode_image_lsb(img_path):
    img = Image.open(img_path)
    data = list(img.getdata())
    binstr = ''
    for i, pixel in enumerate(data):
        for val in pixel[:3]:
            binstr += str(val & 1)
        if i % 5000 == 0:
            show_progress("Extracting from image", i+1, len(data))
    chars = []
    for i in range(0, len(binstr), 8):
        byte = binstr[i:i+8]
        ch = chr(int(byte, 2))
        if ch == chr(0):
            break
        chars.append(ch)
    return ''.join(chars)

# ----------- AUDIO STEGANOGRAPHY (WAV only) -----------
def audio_menu():
    while True:
        print("\n[Audio Steganography]")
        print("  1. Hide secret in WAV audio")
        print("  2. Extract secret from WAV audio")
        print("  0. Back to main menu")
        choice = input("Choose option: ").strip()
        if choice == "1":
            audio_hide_secret_cli()
        elif choice == "2":
            audio_extract_secret_cli()
        elif choice == "0":
            break
        else:
            print("Invalid option. Please choose again.\n")

def audio_hide_secret_cli():
    wave_path = input("Source WAV file: ").strip()
    if not os.path.isfile(wave_path) or not wave_path.lower().endswith('.wav'):
        print("[!] File not found or unsupported format.")
        return
    secret = input("Secret message to hide: ").strip()
    enc = input("Encrypt secret? (y/n): ").strip().lower() == 'y'
    out_path = input("Output stego WAV filename: ").strip()
    if enc:
        password = getpass.getpass("Enter password for encryption: ")
        secret = encrypt_message(secret, password).hex()
    try:
        encode_audio_lsb(wave_path, secret, out_path)
        print(f"\nSuccess! Secret hidden. Output saved as: {out_path}\n")
    except Exception as e:
        print(f"[!] Error: {e}\n")

def audio_extract_secret_cli():
    stego_path = input("Stego WAV file: ").strip()
    enc = input("Extract encrypted? (y/n): ").strip().lower() == 'y'
    password = None
    if enc:
        password = getpass.getpass("Enter password for decryption: ")
    try:
        secret = decode_audio_lsb(stego_path)
        if enc:
            secret_bytes = bytes.fromhex(secret)
            secret = decrypt_message(secret_bytes, password)
        print("\nExtracted Secret Message:\n" + "-"*30)
        print(secret)
        print("-"*30 + "\n")
    except Exception as e:
        print(f"[!] Error: {e}\n")

def encode_audio_lsb(audio_path, secret, out_path):
    # Only supports PCM 16bit mono/stereo WAV
    with wave.open(audio_path, 'rb') as w:
        params = w.getparams()
        frames = w.readframes(params.nframes)
    samples = np.frombuffer(frames, dtype=np.int16)
    secret += chr(0)
    secret_bin = ''.join([format(ord(c), '08b') for c in secret])
    if len(secret_bin) > len(samples):
        raise ValueError("Secret too long for this audio file.")
    samples_mod = samples.copy()
    for i, bit in enumerate(secret_bin):
        samples_mod[i] = (samples_mod[i] & ~1) | int(bit)
        if i % 5000 == 0 or i == len(secret_bin)-1:
            show_progress("Hiding in audio", i+1, len(secret_bin))
    with wave.open(out_path, 'wb') as w:
        w.setparams(params)
        w.writeframes(samples_mod.tobytes())

def decode_audio_lsb(audio_path):
    with wave.open(audio_path, 'rb') as w:
        frames = w.readframes(w.getnframes())
    samples = np.frombuffer(frames, dtype=np.int16)
    binstr = ''
    for i, s in enumerate(samples):
        binstr += str(s & 1)
        if i % 5000 == 0:
            show_progress("Extracting from audio", i+1, len(samples))
    chars = []
    for i in range(0, len(binstr), 8):
        byte = binstr[i:i+8]
        ch = chr(int(byte, 2))
        if ch == chr(0):
            break
        chars.append(ch)
    return ''.join(chars)

# ---------- TEXT STEGANOGRAPHY ----------
def text_menu():
    while True:
        print("\n[Text Steganography]")
        print("  1. Hide secret in text file (whitespace)")
        print("  2. Extract secret from text file")
        print("  0. Back to main menu")
        choice = input("Choose option: ").strip()
        if choice == "1":
            text_hide_secret_cli()
        elif choice == "2":
            text_extract_secret_cli()
        elif choice == "0":
            break
        else:
            print("Invalid option. Please choose again.\n")

def text_hide_secret_cli():
    text_path = input("Source text file: ").strip()
    if not os.path.isfile(text_path) or not text_path.lower().endswith('.txt'):
        print("[!] File not found or unsupported format.")
        return
    secret = input("Secret message to hide: ").strip()
    enc = input("Encrypt secret? (y/n): ").strip().lower() == 'y'
    out_path = input("Output stego text file: ").strip()
    if enc:
        password = getpass.getpass("Enter password for encryption: ")
        secret = encrypt_message(secret, password).hex()
    try:
        encode_text_whitespace(text_path, secret, out_path)
        print(f"\nSuccess! Secret hidden. Output saved as: {out_path}\n")
    except Exception as e:
        print(f"[!] Error: {e}\n")

def text_extract_secret_cli():
    stego_path = input("Stego text file: ").strip()
    enc = input("Extract encrypted? (y/n): ").strip().lower() == 'y'
    password = None
    if enc:
        password = getpass.getpass("Enter password for decryption: ")
    try:
        secret = decode_text_whitespace(stego_path)
        if enc:
            secret_bytes = bytes.fromhex(secret)
            secret = decrypt_message(secret_bytes, password)
        print("\nExtracted Secret Message:\n" + "-"*30)
        print(secret)
        print("-"*30 + "\n")
    except Exception as e:
        print(f"[!] Error: {e}\n")

def encode_text_whitespace(text_path, secret, out_path):
    with open(text_path, 'r', encoding='utf-8', errors='replace') as f:
        lines = f.readlines()
    secret += chr(0)
    secret_bin = ''.join([format(ord(c), '08b') for c in secret])
    # Hide bits in trailing whitespace (spaces = 0, tab = 1)
    out_lines = []
    idx = 0
    for line in lines:
        if idx < len(secret_bin):
            line = line.rstrip('\n') + (' ' if secret_bin[idx]=='0' else '\t') + '\n'
            idx += 1
        out_lines.append(line)
        if idx % 100 == 0 or idx == len(secret_bin)-1:
            show_progress("Hiding in text", idx, len(secret_bin))
    if idx < len(secret_bin):
        raise ValueError("Text file too short to hold secret.")
    with open(out_path, 'w', encoding='utf-8') as f:
        f.writelines(out_lines)

def decode_text_whitespace(text_path):
    with open(text_path, 'r', encoding='utf-8', errors='replace') as f:
        lines = f.readlines()
    binstr = ''
    for line in lines:
        if line.endswith(' \n'):
            binstr += '0'
        elif line.endswith('\t\n'):
            binstr += '1'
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

    # Defaults
    stype = None
    hide = False
    extract = False
    fpath = None
    outpath = None
    secret = None
    enc = False

    i = 0
    while i < len(args):
        # Flags
        if args[i] == '--image':
            stype = 'image'
        elif args[i] == '--audio':
            stype = 'audio'
        elif args[i] == '--text':
            stype = 'text'
        elif args[i] == '--hide':
            hide = True
        elif args[i] == '--extract':
            extract = True
        elif args[i] == '--file' and i+1 < len(args):
            fpath = args[i+1]
            i += 1
        elif args[i] == '--out' and i+1 < len(args):
            outpath = args[i+1]
            i += 1
        elif args[i] == '--secret' and i+1 < len(args):
            secret = args[i+1]
            i += 1
        elif args[i] == '--enc':
            enc = True
        i += 1

    # Validate
    if not stype:
        print("[!] Missing type flag (--image/--audio/--text).")
        help_menu()
        return
    if hide and not fpath:
        print("[!] Missing source file (--file [path]).")
        help_menu()
        return
    if hide and not outpath:
        print("[!] Missing --out [path] for output.")
        help_menu()
        return
    if extract and not fpath:
        print("[!] Missing stego file (--file [path]).")
        help_menu()
        return

    # Hide/extract logic
    if stype == 'image':
        if hide:
            # Hide secret in image
            if enc and not secret:
                secret = input("Secret message to hide: ").strip()
                password = getpass.getpass("Enter password for encryption: ")
                secret = encrypt_message(secret, password).hex()
            elif enc and secret:
                password = getpass.getpass("Enter password for encryption: ")
                secret = encrypt_message(secret, password).hex()
            elif not enc and not secret:
                secret = input("Secret message to hide: ").strip()
            try:
                encode_image_lsb(fpath, secret, outpath)
                print(f"\nSuccess! Secret hidden. Output saved as: {outpath}\n")
            except Exception as e:
                print(f"[!] Error: {e}\n")
        elif extract:
            enc_in = enc
            if enc_in:
                password = getpass.getpass("Enter password for decryption: ")
            try:
                secret = decode_image_lsb(fpath)
                if enc_in:
                    secret_bytes = bytes.fromhex(secret)
                    secret = decrypt_message(secret_bytes, password)
                print("\nExtracted Secret Message:\n" + "-"*30)
                print(secret)
                print("-"*30 + "\n")
            except Exception as e:
                print(f"[!] Error: {e}\n")
    elif stype == 'audio':
        if hide:
            if enc and not secret:
                secret = input("Secret message to hide: ").strip()
                password = getpass.getpass("Enter password for encryption: ")
                secret = encrypt_message(secret, password).hex()
            elif enc and secret:
                password = getpass.getpass("Enter password for encryption: ")
                secret = encrypt_message(secret, password).hex()
            elif not enc and not secret:
                secret = input("Secret message to hide: ").strip()
            try:
                encode_audio_lsb(fpath, secret, outpath)
                print(f"\nSuccess! Secret hidden. Output saved as: {outpath}\n")
            except Exception as e:
                print(f"[!] Error: {e}\n")
        elif extract:
            enc_in = enc
            if enc_in:
                password = getpass.getpass("Enter password for decryption: ")
            try:
                secret = decode_audio_lsb(fpath)
                if enc_in:
                    secret_bytes = bytes.fromhex(secret)
                    secret = decrypt_message(secret_bytes, password)
                print("\nExtracted Secret Message:\n" + "-"*30)
                print(secret)
                print("-"*30 + "\n")
            except Exception as e:
                print(f"[!] Error: {e}\n")
    elif stype == 'text':
        if hide:
            if enc and not secret:
                secret = input("Secret message to hide: ").strip()
                password = getpass.getpass("Enter password for encryption: ")
                secret = encrypt_message(secret, password).hex()
            elif enc and secret:
                password = getpass.getpass("Enter password for encryption: ")
                secret = encrypt_message(secret, password).hex()
            elif not enc and not secret:
                secret = input("Secret message to hide: ").strip()
            try:
                encode_text_whitespace(fpath, secret, outpath)
                print(f"\nSuccess! Secret hidden. Output saved as: {outpath}\n")
            except Exception as e:
                print(f"[!] Error: {e}\n")
        elif extract:
            enc_in = enc
            if enc_in:
                password = getpass.getpass("Enter password for decryption: ")
            try:
                secret = decode_text_whitespace(fpath)
                if enc_in:
                    secret_bytes = bytes.fromhex(secret)
                    secret = decrypt_message(secret_bytes, password)
                print("\nExtracted Secret Message:\n" + "-"*30)
                print(secret)
                print("-"*30 + "\n")
            except Exception as e:
                print(f"[!] Error: {e}\n")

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
    # Check requirements for cryptography/numpy
    try:
        import numpy, Crypto
    except ImportError:
        print("[!] Some libraries missing. Run: pip install pillow numpy pycryptodome")
        sys.exit(1)
    if len(sys.argv) > 1:
        parse_flag_mode()
    else:
        cli_menu_mode()
    