from yt_dlp import YoutubeDL
import os
import uuid
import time


def download_media(url, platform, format_choice, download_folder):
    """
    Download media from various platforms
    Returns: (success: bool, result: str)
    - If success: result is the file path
    - If failure: result is the error message
    """
    try:
        # Generate unique filename
        unique_id = str(uuid.uuid4())[:8]
        filename = os.path.join(download_folder, f"{unique_id}.%(ext)s")

        # Base yt-dlp options
        ydl_opts = {
            "outtmpl": filename,
            "quiet": False,
            "no_warnings": False,
            "extract_flat": False,
        }

        # Format-specific options
        if format_choice == "mp3":
            ydl_opts.update({
                "format": "bestaudio/best",
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }],
            })
        else:  # mp4 or default video
            ydl_opts.update({
                "format": "best[ext=mp4]/best",
                "merge_output_format": "mp4",
            })

        # Platform-specific configurations
        if platform == "instagram":
            ydl_opts["http_headers"] = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
        elif platform == "tiktok":
            ydl_opts["http_headers"] = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }

        # Download the file
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            downloaded_file = ydl.prepare_filename(info)

        # Fix extension for mp3
        if format_choice == "mp3":
            mp3_file = os.path.splitext(downloaded_file)[0] + ".mp3"
            if os.path.exists(mp3_file):
                downloaded_file = mp3_file
            else:
                # Try to find the converted file
                for file in os.listdir(download_folder):
                    if file.startswith(unique_id) and file.endswith(".mp3"):
                        downloaded_file = os.path.join(download_folder, file)
                        break

        # Verify file exists
        if not os.path.exists(downloaded_file):
            return False, "❌ Download failed: File not found after processing"

        return True, downloaded_file

    except Exception as e:
        error_message = str(e)
        
        # Provide user-friendly error messages
        if "Unsupported URL" in error_message or "No video" in error_message:
            return False, "❌ Invalid URL or unsupported platform"
        elif "Private video" in error_message or "not available" in error_message:
            return False, "❌ Video is private or not available"
        elif "HTTP Error 429" in error_message:
            return False, "❌ Too many requests. Please try again later"
        elif "ffmpeg" in error_message.lower():
            return False, "❌ FFmpeg not installed. Required for audio conversion"
        else:
            return False, f"❌ Error: {error_message}"


def cleanup_old_files(download_folder, max_age_hours=1):
    """
    Remove files older than max_age_hours from the download folder
    """
    try:
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600

        for filename in os.listdir(download_folder):
            file_path = os.path.join(download_folder, filename)
            
            # Skip directories
            if os.path.isdir(file_path):
                continue
            
            # Check file age
            file_age = current_time - os.path.getmtime(file_path)
            
            if file_age > max_age_seconds:
                try:
                    os.remove(file_path)
                    print(f"Cleaned up old file: {filename}")
                except Exception as e:
                    print(f"Could not delete {filename}: {e}")
                    
    except Exception as e:
        print(f"Cleanup error: {e}") 