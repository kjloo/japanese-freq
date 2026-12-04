import os

import ffmpeg

from app.module.logging_module import logger


class VideoDownloader:
    def __init__(self, video_file: str, offset_file: str | None):
        offset = "00:00:00.000"
        if offset_file is not None:
            with open(offset_file) as f:
                offset = f.read().strip()
        self.video_file = video_file
        self.in_file = ffmpeg.input(self.video_file, ss=offset).audio

    def extract(self, start_time: str, end_time: str, output_file: str) -> str:
        try:
            final_output_file = output_file + ".mp3"
            if os.path.exists(final_output_file):
                return final_output_file
            logger.debug(
                "Extracting video segment to %s Start: %s End: %s",
                final_output_file,
                start_time,
                end_time,
            )
            (
                self.in_file.filter("atrim", start=start_time, end=end_time)
                .filter("asetpts", "PTS-STARTPTS")
                .output(final_output_file, format="mp3", acodec="libmp3lame")
                .run(overwrite_output=True)
            )
            logger.debug("Extracted video segment saved as %s", final_output_file)
            return final_output_file
        except ffmpeg.Error as e:
            logger.error(
                "Failed to extract video segment to %s: %s", output_file, e.stderr
            )
            return None
