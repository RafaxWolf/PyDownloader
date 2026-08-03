# Providers
import os

from core.providers.youtube_provider import YouTubeProvider
from core.providers.soundcloud_provider import SoundCloudProvider

# Converters
from core.converters.mp3_converter import MP3Converter
from core.converters.wav_converter import WAVConverter
from core.converters.flac_converter import FLACConverter
from core.converters.ogg_converter import OGGConverter

# Services
from core.services.provider_resolver import get_provider
from core.services.converter_resolver import get_converter
from core.services.path_service import verify_path, existing_path

import sys
import signal

providers = [
    YouTubeProvider(),
    SoundCloudProvider()
]

converters = [
    MP3Converter(),
    WAVConverter(),
    FLACConverter(),
    OGGConverter()
]

# Signal Handler for Graceful Exit
def signal_handler(sig, frame):
    print("\n[!] Search interrupted by user. Exiting...\n")
    sys.exit(0)

# CTRL+C
signal.signal(signal.SIGINT, signal_handler)

def menu_text():
    print()
    print("╔═════════════════════════════════════════════════════╗")
    print("║                     PyDownloader                    ║")
    print("║                   Made by RafaxWolf                 ║")
    print("║                     Version 3.0                     ║")
    print("╚═════════════════════════════════════════════════════╝")
    print()
    print("1) Download Audio")
    print("2) Search Audio Streams")
    print("3) Exit")
    print()

def main_menu():
    try:
        menu_text()
        opts = int(input("[+] Select an option: "))
    except ValueError:
        print("\n[!] Invalid input. Please enter a number corresponding to the options.\n")
        return main_menu()

    return opts


if __name__ == "__main__":
    while True:
        selct_opt = main_menu()
        match selct_opt:
            case 1:
                url = input("[+] Enter URL: ").strip()

                audio_format = input("[+] Format mp3/wav/flac: ").strip().lower() or "mp3"
                provider = get_provider(url, providers)
                provider.download(url, "Audio/")

                filename = provider.get_filename(url)
                converter = get_converter(audio_format, converters)
                converter.convert(f"Audio/{filename}")

                remove_original = input("[+] Remove original file? (y/n): ").strip().lower()
                if remove_original == "y":
                    try:
                        original_file = f"Audio/{filename}"
                        os.remove(original_file)
                        print(f"[+] Original file '{original_file}' removed.\n")
                    except Exception as e:
                        print(f"[!] Error removing original file: {e}\n")

                print("[+] Operation completed successfully.\n")

            case 2:
                url = input("[+] Enter URL: ").strip()
                provider = get_provider(url, providers)
                provider.search(url)

            case 3:
                print("\n[+] Exiting...\n")
                sys.exit(0)
