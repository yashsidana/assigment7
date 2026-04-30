import sys
import os
import glob
from yt_dlp import YoutubeDL
from pydub import AudioSegment

def main():
    if len(sys.argv) != 5:
        print("Usages: python <program.py> <SingerName> <NumberOfVideos> <AudioDuration> <OutputFileName>")
        print("Example: python 1015579.py \"Sharry Maan\" 20 20 1015579-output.mp3")
        sys.exit(1)

    singer_name = sys.argv[1]
    
    try:
        n_videos = int(sys.argv[2])
        if n_videos <= 10:
            print("Error: Number of videos must be greater than 10.")
            sys.exit(1)
    except ValueError:
        print("Error: NumberOfVideos must be an integer.")
        sys.exit(1)

    try:
        y_seconds = int(sys.argv[3])
        if y_seconds <= 20:
            print("Error: AudioDuration must be greater than 20.")
            sys.exit(1)
    except ValueError:
        print("Error: AudioDuration must be an integer.")
        sys.exit(1)

    output_file = sys.argv[4]

    # Create a temporary directory for downloads
    temp_dir = f"temp_downloads_{os.getpid()}"
    os.makedirs(temp_dir, exist_ok=True)

    print(f"Searching and downloading {n_videos} videos for '{singer_name}'...")
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': f'{temp_dir}/%(id)s.%(ext)s',
        'noplaylist': True,
        'quiet': False,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            # ytsearchN:query downloads the first N results
            ydl.download([f"ytsearch{n_videos}:{singer_name}"])
    except Exception as e:
        print(f"Error during download: {e}")
        sys.exit(1)

    print("Download and conversion to audio complete.")
    
    # Now process the audio files
    audio_files = glob.glob(f"{temp_dir}/*.mp3")
    if not audio_files:
        print("No audio files found after download.")
        sys.exit(1)

    print(f"Found {len(audio_files)} audio files. Cutting first {y_seconds} seconds and merging...")
    
    merged_audio = AudioSegment.empty()
    duration_ms = y_seconds * 1000

    for file in audio_files:
        try:
            audio = AudioSegment.from_mp3(file)
            # Cut first Y seconds
            cut_audio = audio[:duration_ms]
            merged_audio += cut_audio
        except Exception as e:
            print(f"Error processing file {file}: {e}")

    try:
        merged_audio.export(output_file, format="mp3")
        print(f"Successfully created mashup: {output_file}")
    except Exception as e:
        print(f"Error saving output file: {e}")
        sys.exit(1)

    # Cleanup temporary files
    for file in glob.glob(f"{temp_dir}/*"):
        try:
            os.remove(file)
        except:
            pass
    try:
        os.rmdir(temp_dir)
    except:
        pass

if __name__ == "__main__":
    main()
