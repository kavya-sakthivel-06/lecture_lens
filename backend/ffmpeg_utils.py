
import subprocess
from pathlib import Path


def extract_audio(video_path, output_path):
    video_path = Path(video_path)
    output_path = Path(output_path)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    command = [
        "ffmpeg",
        "-y",
        "-i", str(video_path),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",
        str(output_path)
    ]

    subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True
    )

    return str(output_path)


def extract_video_frames(video_path, output_dir, interval=5):
    video_path = Path(video_path)
    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    output_pattern = output_dir / "frame_%04d.jpg"

    command = [
        "ffmpeg",
        "-y",
        "-i", str(video_path),
        "-vf", f"fps=1/{interval}",
        "-q:v", "2",
        str(output_pattern)
    ]

    subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True
    )

    frames = sorted(output_dir.glob("frame_*.jpg"))

    return [
        {
            "frame_path": str(frame),
            "frame_number": index + 1,
            "timestamp": index * interval
        }
        for index, frame in enumerate(frames)
    ]
