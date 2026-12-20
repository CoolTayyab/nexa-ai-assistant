import subprocess
import webbrowser
import os
import threading
import time
import asyncio
import yt_dlp
import pyautogui
import pyperclip
from pathlib import Path
from livekit.agents import function_tool


class JarvisMediaController:
    def __init__(self, download_folder=None):
        if download_folder is None:
            base_dir = Path.home()
            music_dir = base_dir / "Music"
            self.download_folder = music_dir / "JarvisDownloads"
        else:
            self.download_folder = Path(download_folder)
        self.download_folder.mkdir(parents=True, exist_ok=True)
        # Fallback URL used only if search fails / no query given
        self.default_url = "https://www.youtube.com/watch?si=ZMwl-IuuX73YT-vx&v=Qhwafoo7Pnc&feature=youtu.be"
        # Tracks the last song that was played, so download/share work on it
        self.current_url = self.default_url
        self.current_title = "your last played song"
        print(f"🎵 Jarvis Media Controller initialized. Downloads: {self.download_folder}")

    def search_song(self, query: str):
        """Search YouTube for a song and return (url, title) of the top result."""
        try:
            ydl_opts = {
                "quiet": True,
                "no_warnings": True,
                "default_search": "ytsearch1",
                "noplaylist": True,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(query, download=False)
                if "entries" in info and info["entries"]:
                    entry = info["entries"][0]
                else:
                    entry = info
                video_id = entry.get("id")
                title = entry.get("title", query)
                url = f"https://www.youtube.com/watch?v={video_id}"
                return url, title
        except Exception as e:
            print(f"❌ YouTube search error: {e}")
            return None, None

    def play_youtube(self, query: str = None, mode="big"):
        if query:
            url, title = self.search_song(query)
            if not url:
                url, title = self.default_url, "your favourite song"
        else:
            url, title = self.default_url, "your favourite song"

        self.current_url = url
        self.current_title = title

        if mode == "small":
            play_url = f"{url}&autoplay=1"
        else:
            play_url = f"{url}&autoplay=1&disablekb=1"

        chrome_exe = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")
        try:
            if chrome_exe.exists():
                subprocess.Popen([str(chrome_exe), "--new-window", "--start-maximized", play_url])
            else:
                webbrowser.open(play_url)
        except Exception:
            webbrowser.open(play_url)
        print(f"🎥 Playing '{title}' in {mode} screen mode")
        return title

    def download_song(self):
        """Download the last played (or default) YouTube song as high quality MP3"""
        try:
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': f'{self.download_folder}/%(title)s.%(ext)s',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '0',
                }],
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([self.current_url])
            print(f"✅ Song downloaded to: {self.download_folder}")
        except Exception as e:
            print(f"❌ Download error: {str(e)}")

    def share_whatsapp(self, contact_name="Friend"):
        """Share the last played song link on WhatsApp"""
        message = f"🎵 Check out this awesome song! {self.current_url}"
        webbrowser.open('https://web.whatsapp.com/')
        time.sleep(3)
        pyperclip.copy(message)
        print(f"📱 WhatsApp opened. Paste message to '{contact_name}' and press Enter.")
        print("💡 Manual step: Search contact, Ctrl+V, Enter")


media_controller = JarvisMediaController()


@function_tool
async def play_song(song_name: str = None, mode: str = "big"):
    """
    Play a YouTube song. If a song name/artist is given, searches YouTube and
    plays the top result. If no song name is given, plays the user's default
    favourite song.

    Args:
        song_name: Name of the song/artist to search and play (e.g. "295 Sidhu Moose Wala").
        mode: "big" for maximized screen, "small" for mini player.
    """
    if mode not in ("big", "small"):
        mode = "big"
    loop = asyncio.get_event_loop()
    title = await loop.run_in_executor(None, media_controller.play_youtube, song_name, mode)
    return f"Playing '{title}' in {mode} screen mode."


@function_tool
async def download_favourite_song():
    """
    Download the last played (or default) YouTube song as high quality audio.
    """
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, media_controller.download_song)
    return f"Song downloaded to: {media_controller.download_folder}"


@function_tool
async def share_favourite_song_whatsapp(contact_name: str = "Friend"):
    """
    Open WhatsApp Web ready to share the last played song link.

    Args:
        contact_name: Name of the contact to mention in the log message.
    """
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, media_controller.share_whatsapp, contact_name)
    return f"WhatsApp opened to share song with {contact_name}."