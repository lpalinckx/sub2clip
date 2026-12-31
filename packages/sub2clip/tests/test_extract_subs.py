from pathlib import Path
from unittest.mock import patch

from returns.result import Success
from sub2clip import ffmpeg_helpers, sub2clip


def test_extract_subs_by_language_ignores_trailing_audio_when_numbering_subtitles():
    video = Path("input.mkv")
    streams = (
        {"index": 0, "codec_type": "video"},
        {"index": 1, "codec_type": "subtitle", "tags": {"language": "fra"}},
        {"index": 2, "codec_type": "subtitle", "tags": {"language": "eng"}},
        {"index": 3, "codec_type": "audio"},
    )

    with (
        patch.object(ffmpeg_helpers, "_probe_streams", return_value=streams),
        patch.object(sub2clip, "extract_subs", return_value=Success([])) as extract,
    ):
        sub2clip.extract_subs_by_language(video, ["eng"])

    extract.assert_called_once_with(video, 1)
