from unittest.mock import patch

import ffmpeg
import pytest

from app.model.file_manager import FileManager


@pytest.mark.parametrize(
    "offset, expected_offset",
    [(None, "00:00:00.000"), ("00:00:02.500", "00:00:02.500")],
)
def test_file_manager_loads_mp4_and_srt_with_or_without_offset(
    tmp_path, offset, expected_offset
):
    input_dir = tmp_path / "input"
    output_dir = tmp_path / "output"
    media_dir = input_dir / "sample"
    media_dir.mkdir(parents=True)
    output_dir.mkdir()
    video = media_dir / "sample.mp4"
    video.touch()
    (media_dir / "sample.srt").write_text(
        "1\n00:00:01,000 --> 00:00:02,000\nTest\n", encoding="utf-8"
    )
    if offset is not None:
        (media_dir / "sample.offset").write_text(offset + "\n", encoding="utf-8")

    with patch(
        "app.model.content.video_content.ffmpeg.input", wraps=ffmpeg.input
    ) as ffmpeg_input:
        manager = FileManager(str(input_dir), str(output_dir))
        ffmpeg_input.assert_called_with(str(video), ss=expected_offset)

    assert manager.get_video_by_name("sample").get_subtitles() == str(
        media_dir / "sample.vtt"
    )


def test_parses_final_cue_in_ffmpeg_output(tmp_path):
    media_dir = tmp_path / "input" / "sample"
    media_dir.mkdir(parents=True)
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    (media_dir / "sample.mp4").touch()
    (media_dir / "sample.srt").write_text(
        "1\n00:00:01,000 --> 00:00:02,000\nTest\n", encoding="utf-8"
    )

    manager = FileManager(str(media_dir.parent), str(output_dir))
    cues = manager.get_video_by_name("sample").parse_file()

    assert [cue.sentence for cue in cues] == ["Test"]
