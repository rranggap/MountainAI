import ffmpeg
import os
import logging

logger = logging.getLogger(__name__)

FFPROBE_PATH = os.path.abspath("ffmpeg/bin/ffprobe.exe")

def analyze_video_metadata(video_path):
    logger.info(f"FFMPEG MODULE: {ffmpeg.__file__}")
    logger.info(f"HAS PROBE: {hasattr(ffmpeg, 'probe')}")

    probe = ffmpeg.probe(
    video_path,
    cmd=FFPROBE_PATH
)
    logger.info("=" * 50)
    logger.info(f"FFPROBE FILE : {probe['format']['filename']}")
    logger.info(f"DURATION     : {probe['format']['duration']}")
    print("=" * 50)
    
    video_stream = next(
        stream for stream in probe["streams"]
        if stream["codec_type"] == "video"
    )

    print("=" * 50)
    logger.info(f"FILE : {video_path}")
    logger.info(f"FORMAT DURATION : {probe['format']['duration']}")
    logger.info(f"AVG FPS : {video_stream['avg_frame_rate']}")
    logger.info(f"NB FRAMES : {video_stream.get('nb_frames')}")
    print("=" * 50)

    duration = float(probe["format"]["duration"])

    num, den = map(int, video_stream["avg_frame_rate"].split("/"))
    fps = num / den if den else 0

    width = int(video_stream["width"])
    height = int(video_stream["height"])

    size = os.path.getsize(video_path) / (1024 * 1024)

    return {
        "duration": duration,
        "fps": fps,
        "resolution": f"{width}x{height}",
        "size": size
    }