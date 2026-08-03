from core.converters.base_converter import BaseConverter
from pydub import AudioSegment
import os

class FLACConverter(BaseConverter):
    def supports(self, format: str) -> bool:
        return "flac" in format.lower()
    
    def convert(self, audio_file: str):
        print(f"[+] Converting {audio_file} to FLAC...\n")

        try:
            audio = AudioSegment.from_file(audio_file)
            output_file = os.path.splitext(audio_file)[0] + ".flac"

            print(f"[+] Output FLAC file will be: {output_file}\n")

            audio.export(output_file, format="flac", 
                parameters=[
                    "-ar", "44100",
                    "-sample_fmt", "s16",
                    "-compression_level", "8"
                ]
            )

            print(f"[+] Conversion to FLAC completed: {output_file}\n")

        except Exception as e:
            print(f"An exception has ocurred: {e}")
        