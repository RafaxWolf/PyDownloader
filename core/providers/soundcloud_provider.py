from core.providers.base_provider import BaseProvider
import yt_dlp

class SoundCloudProvider(BaseProvider):
    def supports(self, url:str) -> bool:
        return "soundcloud.com" in url

    def download(self, url: str, path: str, audio_format: str = "mp3"):
        print(f"[+] Downloading SoundCloud audio from: {url}")

        options = {
            "format": "bestaudio/best",
            "outtmpl": f"{path}/%(title)s.%(ext)s",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": audio_format,
                "preferredquality": "192",
            }],
        }

        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])

        print("[+] SoundCloud Download Completed.")

    def search(self, url: str):
        options = {
            "quiet": True,
            "skip_download": True,
        }

        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=False)

        print("[+] Soundcloud search results:")
        print(" - Title:", info.get("title"))
        print(" - Uploader:", info.get("uploader"))
        print(" - Duration:", info.get("duration"))