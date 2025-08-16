import subprocess
import re

def get_video_duration(input_file):
    result = subprocess.run(
        ['ffmpeg', '-i', input_file],
        stderr=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True
    )
    duration = re.search(r'Duration: (\d+):(\d+):(\d+\.\d+)', result.stderr)
    if duration:
        hours = int(duration.group(1))
        minutes = int(duration.group(2))
        seconds = float(duration.group(3))
        total_seconds = hours * 3600 + minutes * 60 + seconds
        return total_seconds
    return None

def calculate_bitrate(target_size_mb, duration_sec):
    total_bits = target_size_mb * 8 * 1024 * 1024  # Convert MB to bits
    bitrate_kbps = (total_bits / duration_sec) / 1000  # bits/sec to kbps
    return int(bitrate_kbps)

def compress_video(input_file, output_file, target_bitrate, progress_callback):
    total_duration = get_video_duration(input_file)
    if not total_duration:
        raise Exception("Could not determine video duration.")
    
    command = [
        "ffmpeg",
        "-i", input_file,
        "-b:v", target_bitrate,
        "-bufsize", "1M",
        "-y",
        output_file
    ]
    
    process = subprocess.Popen(
        command,
        stderr=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True
    )
    
    duration_matcher = re.compile(r"time=(\d+):(\d+):(\d+\.\d+)")
    
    while True:
        output = process.stderr.readline()
        if output == '' and process.poll() is not None:
            break
        if "time=" in output:
            match = duration_matcher.search(output)
            if match:
                hours = int(match.group(1))
                minutes = int(match.group(2))
                seconds = float(match.group(3))
                processed_time = hours * 3600 + minutes * 60 + seconds
                percent = min(int(processed_time / total_duration * 100), 100)
                progress_callback(percent)
    process.wait()
    progress_callback(100)
    
    if process.returncode != 0:
        raise Exception("Compression failed")
