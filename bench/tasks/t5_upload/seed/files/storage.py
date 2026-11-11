"""업로드 파일 저장소."""
from pathlib import Path

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"


def list_uploads() -> list[str]:
    return sorted(p.name for p in UPLOAD_DIR.iterdir() if p.is_file())
