from core.converters.base_converter import BaseConverter
from pydub import AudioSegment
import os

class MP3Converter(BaseConverter):
    def supports(self, format: str) -> bool:
        return "mp3" in format.lower
    
    def convert(self, audio_file: str | None):
        print(f"[+] Converting {audio_file} to MP3...\n")

        try:
            audio = AudioSegment.from_file(audio_file, format="webm", codec="opus")
            output_file = os.path.splitext(audio_file)[0] + ".mp3"

            print(f"[+] Output MP3 file will be: {output_file}\n")

            audio.export(
                output_file, 
                format="mp3", 
                parameters=[
                    "-c:a", "libmp3lame",
                    "-q:a", "2"
                ]
            )
        except Exception:
            print(f"An exception has ocurred: {Exception}")

        print(f"[+] Conversion to MP3 completed: {output_file}\n")