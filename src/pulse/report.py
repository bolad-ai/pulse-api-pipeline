from .models import Quake


def to_markdown(quakes: list[Quake], skipped: int, top: int = 10) -> str:
    lines = [
        "# Earthquake summary",
        "",
        f"- Valid records: {len(quakes)}",
        f"- Skipped records: {skipped}",
        "",
        "| Magnitude | Place | Time (UTC) |",
        "|---|---|---|",
    ]
    for quake in quakes[:top]:
        p = quake.properties
        place = p.place.replace("|", "\\|")
        lines.append(f"| {p.mag:.1f} | {place} | {p.time:%Y-%m-%d %H:%M} |")
    return "\n".join(lines) + "\n"
