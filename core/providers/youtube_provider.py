from core.providers.base_provider import BaseProvider

from pytubefix import YouTube
from pytubefix.cli import on_progress

class YouTubeProvider(BaseProvider):
    def supports(self, url: str) -> bool:
        return (
                "youtube.com" in url
                or "youtu.be" in url
                or "music.youtube.com" in url
            )
    
    def download(self, url: str, path: str):
        print(f"\n[+] Downloading YouTube audio from URL: {url}")

        yt = YouTube(url, client="WEB_MUSIC", on_progress_callback=on_progress)
        audio_stream = yt.streams.get_audio_only()

        if audio_stream is None:
            raise ValueError("\n[!] No audio stream found for this video.\n")
        
        downloaded_file = audio_stream.download(output_path=path)
        print(f"{downloaded_file}")

        print(f"\n[+] Download completed.")
        print(f"- Title: {yt.title}")
        print(f"- Author: {yt.author}")
        print(f"- Saved at: {downloaded_file}")
        #print(f"[+] Download finished, converting to {audio_format}...\n")
    
    def search(self, url: str):
        yt = YouTube(url, client="WEB_MUSIC", on_progress_callback=on_progress)
        audio_streams = yt.streams.filter(only_audio=True)

        if not audio_streams:
            raise ValueError("[!] No audio streams found for this video.\n")
        
        print(f"\n[+] Available audio streams for '{yt.title}':\n")
        for stream in audio_streams:
            print(f"- itag: {stream.itag}, mime_type: {stream.mime_type}, abr: {stream.abr}, type: {stream.type}")

    def get_filename(self, url: str) -> str:
        yt = YouTube(url, client="WEB_MUSIC", on_progress_callback=on_progress)
        audio_stream = yt.streams.get_audio_only()

        if audio_stream is None:
            raise ValueError("\n[!] No audio stream found for this video.\n")
        
        return audio_stream.default_filename