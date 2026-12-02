from core.converters.base_converter import BaseConverter
from pydub import AudioSegment
import os

class OGGConverter(BaseConverter):
    def supports(self, format: str) -> bool:
        return "ogg" in format.lower()
    
    def convert(self, audio_file: str): # type: ignore
        print(f"[+] Converting {audio_file} to ogg...\n")

        try:
            audio = AudioSegment.from_file(audio_file)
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

            print(f"[+] Conversion to ogg completed: {output_file}\n")
        except Exception as e:
            print(f"An exception has ocurred: {e}")
