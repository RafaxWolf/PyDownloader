from core.converters.base_converter import BaseConverter
from pydub import AudioSegment
import os

class MP3Converter(BaseConverter):
    def supports(self, format: str) -> bool:
        return "mp3" in format.lower()
    
    def convert(self, audio_file: str):
        print(f"[+] Converting {audio_file} to MP3...\n")

        try:
            audio = AudioSegment.from_file(audio_file)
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

            print(f"[+] Conversion to MP3 completed: {output_file}\n")

        except Exception as e:
            raise RuntimeError(f"An exception has occurred during MP3 conversion: {e}") 
