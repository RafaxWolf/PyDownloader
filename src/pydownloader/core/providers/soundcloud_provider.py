from core.providers.base_provider import BaseProvider
from core.services.path_service import sanitize_filename
import yt_dlp
import os

class SoundCloudProvider(BaseProvider):
    def supports(self, url:str) -> bool:
        return "soundcloud.com" in url

    def download(self, url: str, path: str, audio_format: str = "mp3"):
        print(f"[+] Downloading SoundCloud audio from: {url}")

        title = _track_title(url)
        safe_title = sanitize_filename(title)

        options = {
            "format": "bestaudio/best",
            "outtmpl": os.path.join(path, f"{safe_title}.%(ext)s"),
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": audio_format,
                "preferredquality": "192",
            }],
        }

        with yt_dlp.YoutubeDL(options) as ydl: # type: ignore
            ydl.download([url])

        print("[+] SoundCloud Download Completed.")

    def get_filename(self, url: str, audio_format: str = "mp3") -> str:
        return f"{sanitize_filename(_track_title(url))}.{audio_format}"

    def search(self, url: str):
        options = {
            "quiet": True,
            "skip_download": True,
        }

        with yt_dlp.YoutubeDL(options) as ydl: # type: ignore
            info = ydl.extract_info(url, download=False)

        print("[+] Soundcloud search results:")
        print(" - Title:", info.get("title"))
        print(" - Uploader:", info.get("uploader"))
        print(" - Duration:", info.get("duration"))

def _track_title(url: str) -> str:
    options = {
        "quiet": True,
        "skip_download": True,
    }

    with yt_dlp.YoutubeDL(options) as ydl: # type: ignore
        info = ydl.extract_info(url, download=False)

    return info.get("title", "track") # type: ignore