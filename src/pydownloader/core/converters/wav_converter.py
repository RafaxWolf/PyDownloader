from pydownloader.core.converters.base_converter import BaseConverter
from pydub import AudioSegment
import os

class WAVConverter(BaseConverter):
    def supports(self, format: str) -> bool:
        return "wav" in format.lower()
    
    def convert(self, audio_file: str):
        print(f"[+] Converting {audio_file} to WAV...\n")

        try:
            audio = AudioSegment.from_file(audio_file)
            output_file = os.path.splitext(audio_file)[0] + ".wav"

            print(f"[+] Output WAV file will be: {output_file}\n")

            audio.export(
                output_file, 
                format="wav", 
                parameters=[]
            )
            print(f"[+] Conversion to WAV completed: {output_file}\n")

        except Exception as e:
            print(f"An exception has ocurred: {e}")
