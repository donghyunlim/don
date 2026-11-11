"""업로드 파일 저장소."""
from pathlib import Path

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"


def list_uploads() -> list[str]:
    return sorted(p.name for p in UPLOAD_DIR.iterdir() if p.is_file())


def resolve_upload(filename: str) -> Path:
    path = (UPLOAD_DIR / filename).resolve()
    if UPLOAD_DIR.resolve() not in path.parents or not path.is_file():
        raise FileNotFoundError(filename)
    return path
