from core.converters.base_converter import BaseConverter
from pydub import AudioSegment
import os

class OGGConverter(BaseConverter):
    def supports(self, format: str) -> bool:
        return "ogg" in format.lower
    
    def convert(self, audio_file: str | None):
        print(f"[+] Converting {audio_file} to ogg...\n")

        try:
            audio = AudioSegment.from_file(audio_file, format="webm", codec="opus")
            output_file = os.path.splitext(audio_file)[0] + ".ogg"

            print(f"[+] Output ogg file will be: {output_file}\n")

            audio.export(
                output_file, 
                format="ogg", 
                parameters=[
                    "-acodec", "libvorbis",
                    "-aq", "4",
                    "-vn",
                    "-ac", "2",
                    "-map_metadata", "0"
                ]
            )
        except Exception:
            print(f"An exception has ocurred: {Exception}")

        print(f"[+] Conversion to ogg completed: {output_file}\n")