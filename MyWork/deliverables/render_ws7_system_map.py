from pathlib import Path
import subprocess


def main() -> None:
    base = Path(__file__).resolve().parent / "2026-04-06_WS7-systems-map-cycle-comparison"
    dot_path = base.with_suffix(".dot")
    svg_path = base.with_suffix(".svg")
    pdf_path = base.with_suffix(".pdf")

    for out_path, fmt in ((svg_path, "svg"), (pdf_path, "pdf")):
        result = subprocess.run(
            ["dot", f"-T{fmt}", str(dot_path)],
            check=True,
            capture_output=True,
        )
        out_path.write_bytes(result.stdout)

    print(f"Rendered {svg_path.name}")
    print(f"Rendered {pdf_path.name}")


if __name__ == "__main__":
    main()
