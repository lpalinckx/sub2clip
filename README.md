# Sub2Clip
[![Tag sub2clip](https://github.com/lpalinckx/sub2clip/actions/workflows/tag-sub2clip.yml/badge.svg)](https://github.com/lpalinckx/sub2clip/actions/workflows/tag-sub2clip.yml)

## Usage

### Requirements
- Python 3.10 or newer
- `ffmpeg` and `ffprobe` on your `PATH`
- An FFmpeg build with the `subtitles` filter (libass), used to render subtitles and captions

### Installation
Two packages exist in this project:
- sub2clip
- sub2clip-ui

`sub2clip-ui` is a GUI wrapper for the core package `sub2clip` created using PyQt5.

To only install the core package with the clip generation logic:
```bash
pip install -e packages/sub2clip
```

To run the user interface:
```bash
pip install -e packages/sub2clip-ui
sub2clip
```

### Run the tests
```bash
pip install -e "packages/sub2clip[dev]"
pytest packages/sub2clip/tests
```

### Extract subtitles from a video

```python
from pathlib import Path
from sub2clip.sub2clip import extract_subs

video = Path('input.mkv')
subs = extract_subs(video).unwrap()

# `subs` is a list of Subtitles — you can inspect entries like:
for sub in subs:
	print(sub.start, sub.end, sub.text)
```

`extract_subs` reads the first subtitle track by default. To select a track by language instead, pass language codes in order of preference:

```python
from sub2clip.sub2clip import extract_subs_by_language

subs = extract_subs_by_language(video, ['eng', 'fre']).unwrap()
```

Codes must match the language tag in the file exactly (`fre` does not match `fra`). Tracks whose title marks them as SDH, CC or hearing impaired are skipped.

### Generate a GIF/WEBP/MP4 clip using `ClipSettings`

```python
from pathlib import Path
from sub2clip.sub2clip import generate
from sub2clip.generation import ClipSettings, VideoFormat
from sub2clip.subtitles import Subtitle
from returns.result import Success, Failure

video = Path('input.mp4')
Path('output').mkdir(exist_ok=True)

# Example: use a single subtitle timing to build a clip
sub = Subtitle(start=10000, end=13000, text='Hello world', delay=0)

clip_settings = ClipSettings(
	input_path=video,
	output_path=Path('output/clip.webp'),
	output_format=VideoFormat.WEBP,
	start=sub.start,
	end=sub.end,
	fps=20,
	resolution=480,
)

match generate(clip_settings, subtitles=[sub]):
    case Failure(error):
        print(error)
    case Success(_):
        print('Generated:', clip_settings.output_path)
```

### Captions and styling

- Pass `caption=Subtitle(...)` to `generate` to add a caption above the clip.
- Set `subtitle_style` and `caption_style` on `ClipSettings` using `TextStyle` (from `sub2clip.generation`). `TextStyle.default_caption()` gives a starting point for captions.
- `crop=True` makes a square clip, `boomerang=True` appends the clip in reverse, and `hd_gif=True` gives better GIF colors at a much larger file size.

A larger example can be found at `examples/example.py`.

Notes:
- Use `VideoFormat.MP4` for MP4 output and set suitable `output_path` file extension.
- `extract_subs`, `extract_subs_by_language` and `generate` return a `Result`: `Success` with the value, or `Failure` with a human-readable error message.
- `ClipSettings` raises `ValueError` for invalid settings.

## GUI Usage
- `sub2clip` opens the GUI.
- `sub2clip --video=/path/to/video` autoloads the given video.
- `sub2clip --directory=/path/to/directory` autoloads the given directory.

1. Load a video (or a directory of videos) that has a subtitle track
2. Search for a specific phrase or click on one of the shown subtitles
3. Adjust the various settings to your liking: FPS, subtitle string, resolution or font (size)
4. Click the 'Generate GIF' button, a preview will appear below after creating the gif
5. The created gif (and the original clip in .mp4) appears in the `./output` directory