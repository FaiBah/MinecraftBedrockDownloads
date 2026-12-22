import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SOURCES = {
    "mcpelife": "https://mcpelife.com/download/",
    "mcpedl": "https://mcpedl.org/downloading/",
}

SECTIONS = {
    "release": "🟢 Release",
    "beta": "🔵 Beta",
}


def size(n) -> str:
    if isinstance(n, bool) or not isinstance(n, (int, float)) or n < 0:
        return "Unknown"

    value = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024:
            return f"{value:.2f} {unit} ({int(n):,} bytes)"
        value /= 1024

    return f"{value:.2f} PB ({int(n):,} bytes)"


def generate(source: str) -> None:
    data_path = ROOT / "data" / f"{source}.json"
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"Skipping {source}: {exc}")
        return

    lines = [
        "# 🎮 Minecraft Downloads",
        "",
        "> Latest **Minecraft Release & Beta** download links.",
        "",
    ]

    for kind, title in SECTIONS.items():
        section = data.get(kind) or {}
        version = (section.get("version") or "").strip() or "Not found"
        files = section.get("files") or []

        lines += [
            f"## {title}",
            "",
            f"### `{version}`",
            "",
        ]

        if not files:
            lines += ["> ⚠️ **No files found.**", ""]
        else:
            for file in files:
                name = file.get("name", "Unknown")
                url = file.get("url")

                if file.get("status") == "ok" and url:
                    lines += [
                        f"> 📦 **{name}**  ",
                        f"> **Size:** `{size(file.get('size'))}`  ",
                        f"> [Download](<{url}>)",
                        "",
                    ]
                else:
                    error = file.get("error") or (
                        "Missing download URL"
                        if file.get("status") == "ok"
                        else "Unknown error"
                    )
                    lines += [
                        f"> ⚠️ **{name}**  ",
                        f"> **Status:** {error}",
                        "",
                    ]

    lines += [
        "## 🌐 Source",
        "",
        f"[{source.upper()}]({SOURCES[source]})",
        "",
    ]

    (ROOT / f"DOWNLOAD-{source.upper()}.md").write_text(
        "\n".join(lines),
        encoding="utf-8",
    )


if __name__ == "__main__":
    for source in SOURCES:
        generate(source)
