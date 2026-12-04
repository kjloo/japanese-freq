from pathlib import Path


def get_unique_path(
    directory, mode="clone", name=None, lang=None, base_filename=None, suffix=".mp3"
):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)

    if not base_filename or base_filename.strip() in ["", "output.wav", "output.mp3"]:
        speaker = name if (mode == "clone" and name) else "Design"
        language = lang if lang else "Auto"
        stem = f"{speaker}_{language}"
    else:
        stem = Path(base_filename).stem
        if name:
            # Prefix the chosen filename with the speaker name.
            stem = f"{name}_{stem}"

    # Always index the file, starting at _01 (e.g. Fiora_hello_01.mp3).
    counter = 1
    while True:
        new_path = directory / f"{stem}_{counter:02d}{suffix}"
        if not new_path.exists():
            return new_path
        counter += 1
