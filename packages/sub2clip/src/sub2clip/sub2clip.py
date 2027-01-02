from pathlib import Path
from .ffmpeg_helpers import (run_ffmpeg, extract_subtitles, get_subtitle_lang_track, create_clip, create_thumbnail as thumbnail, get_dimensions)
from sub2clip.subtitles import Subtitle
from sub2clip.generation import (ClipSettings)
from tempfile import TemporaryDirectory
from returns.result import Result, Success, Failure
import pysubs2

def extract_subs(video_path: Path, subtitle_track: int = 0) -> Result[list[Subtitle], str]:
    """Extracts the subtitles from the given Path. Subtitle track can be specified.

    Args:
        video_path (Path): Input video
        subtitle_track (int, optional): Specific track to extract from the video, see FFmpeg for more details. Defaults to 0.

    Returns:
        Result[Success(list[Subtitle])|Failure(str)]
            - Success(list[Subtitle]) when subtitle extraction succeeded.
            - Failure(str) when subtitle extraction failed, str being the error message
    """
    with TemporaryDirectory() as tmp:
        output_path = Path(tmp) / 'subs.srt'

        res = extract_subtitles(video_path, output_path, subtitle_track)

        def to_subs(file: pysubs2.SSAFile) -> list[Subtitle]:
            subs = [Subtitle(
                start=ssa.start,
                end=ssa.end,
                text=ssa.text.replace("\\N", "\n")
            ) for ssa in file]

            for i, sub in enumerate(subs):
                sub.prv = subs[i-1] if i > 0 else None
                sub.nxt = subs[i+1] if i < len(subs)-1 else None

            return subs

        return res.map(to_subs)

def extract_subs_by_language(video_path: Path, languages: list[str], include_cc: bool = False) -> Result[list[Subtitle], str]:
    """Extracts subtitles from the given Path based on the given languages.
    Languages must be given as a ISO 639 language code.
    If no subtitles are found matching any of the given languages, an error is thrown.

    Args:
        video_path (Path): Input video
        languages (list[str]): List of languages, priotizes left to right. Must be ISO 639 language code.
        include_cc (bool, optional): Whether to include subtitles marked as Closed Captions, Hearing Impaired or similar. Defaults to False.

    Returns:
        Result[Success(list[Subtitle])|Failure(str)]
            - Success(list[Subtitle]) when subtitle extraction succeeded.
            - Failure(str) when subtitle extraction failed, str being the error message
    """
    return Result.do(
        extracted_subs
        for idx in get_subtitle_lang_track(video_path, languages, include_cc)
        for extracted_subs in extract_subs(video_path, idx)
    )

def extract_dimensions(video_path: Path) -> Result[(int, int), str]:
    return get_dimensions(video_path)

def create_thumbnail(input_path: Path, output_path: Path, start_s: float, width: int, height: int) -> Result[None, str]:
    return thumbnail(input_path, output_path, start_s, width, height)


def generate(clip_settings: ClipSettings, subtitles: list[Subtitle] | None, caption: Subtitle | None = None) -> Result[None, str]:
    """Generate a clip with the given clipsettings and subtitles. Caption is optional.

    Args:
        clip_settings (ClipSettings): ClipSettings to use. See ClipSettings for explanation
        subtitles (list[Subtitle]): List of subtitles to render in the clip.
        caption (Subtitle, optional): Caption to display above the clip, lasts for the entire clip. Defaults to None.

    Returns:
        Result[Success(None)|Failure(str)]:
            - Sucess(None) when generation succeeeded.
            - Failure(str), str is the error message.
    """
    err = create_clip(clip_settings)
    match err:
        case Failure(err):
            return Failure(err)

    with TemporaryDirectory() as tmp:
        vf_filters = clip_settings.build_clip_filters(tmp, subtitles, caption)
        vf = ",".join(vf_filters)

        err = run_ffmpeg(clip_settings.clip_path, clip_settings.output_path, vf)
        match err:
            case Failure(err):
                return Failure(err)

        if clip_settings.mp4_copy:
            ## TODO
            # err, ok =
            match err:
                case Failure(err):
                    return Failure(err)
        return Success(None)