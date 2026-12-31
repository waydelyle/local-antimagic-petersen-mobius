"""Publication diagram generator with full witness verification and atomic output guards.

Requires Pillow and Arial or DejaVu Sans.
"""
import sys

sys.dont_write_bytecode = True

import hashlib
import io
import math
import struct
import tempfile
import zlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
VERIFIER_DIR = REPO_ROOT / "verifier"
if str(VERIFIER_DIR) not in sys.path:
    sys.path.insert(0, str(VERIFIER_DIR))

from release_guard import (
    CANONICAL_FIGURE_NAME,
    CANONICAL_FIGURE_REL,
    CANONICAL_FIGURE_SHA256,
    is_git_component,
    parse_strict_csv_bytes,
    parse_strict_int_token,
    prepare_output_target,
    publish_bytes_atomically,
    read_regular_file_bytes,
    require,
    require_bool,
    require_int,
    require_str,
    resolve_safe_path,
    validate_png_bytes,
)
from verify import check

WITNESS_DIR = REPO_ROOT / "witnesses"
NAVY = "#122941"
SLATE = "#435970"

PANELS = (
    ("P", 5, 2, 4, "small_5_4.csv", "Petersen   P(5,2)", None),
    ("P", 6, 2, 4, "small_6_4.csv", "D\u00fcrer   P(6,2)", None),
    ("M", 8, 0, 3, "M8_0.csv", "M\u00f6bius ladder   M", "16"),
)


def load_font(sz: object, bold: object = False) -> ImageFont.FreeTypeFont:
    """Load Arial or DejaVu Sans at exact integer point size."""
    size_int = require_int(sz, "font_size", lo=6, hi=400)
    is_bold = require_bool(bold, "bold")
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial" + (" Bold" if is_bold else "") + ".ttf",
        "DejaVuSans" + ("-Bold" if is_bold else "") + ".ttf",
    ]
    for name in candidates:
        try:
            return ImageFont.truetype(name, size_int)
        except OSError:
            pass
    raise ValueError("required font (Arial or DejaVu Sans) not found")


def polar(x: float, y: float, r: float, i: object, n: object) -> tuple[float, float]:
    """Compute polar vertex coordinates on a circle centered at (x, y)."""
    i_int = require_int(i, "i", lo=0, hi=100_000)
    n_int = require_int(n, "n", lo=1, hi=100_000)
    a = 2 * math.pi * i_int / n_int - math.pi / 2
    return (x + r * math.cos(a), y + r * math.sin(a))


def verify_figure_witnesses(
    witness_dir: object = None,
    *,
    bytes_cache: dict[Path, bytes] | None = None,
) -> list[tuple[tuple[str, int, int, int, str, str, str | None], list[tuple[int, int, int]], list[int]]]:
    """Mathematically verify all three panel witness CSVs before rendering."""
    wdir = (
        resolve_safe_path(WITNESS_DIR, expect_dir=True, must_exist=True)
        if witness_dir is None
        else resolve_safe_path(witness_dir, expect_dir=True, must_exist=True)
    )
    cache = bytes_cache if bytes_cache is not None else {}
    verified: list[
        tuple[tuple[str, int, int, int, str, str, str | None], list[tuple[int, int, int]], list[int]]
    ] = []
    for panel in PANELS:
        fam, n, k, expected_q, fname, _, _ = panel
        wpath = wdir / fname
        sums = check(fam, n, k, expected_q, str(wpath), bytes_cache=cache, quiet=True)
        _, raw = read_regular_file_bytes(wpath, bytes_cache=cache)
        rows = parse_strict_csv_bytes(raw, allow_crlf=False)
        edges = [
            (
                parse_strict_int_token(r[0], "u", lo=0, hi=2 * n - 1, max_digits=9),
                parse_strict_int_token(r[1], "v", lo=0, hi=2 * n - 1, max_digits=9),
                parse_strict_int_token(r[2], "label", lo=1, hi=3 * n, max_digits=9),
            )
            for r in rows[1:]
        ]
        verified.append((panel, edges, sums))
    return verified


def render_diagnostic_png_bytes(
    witness_dir: object = None,
    *,
    bytes_cache: dict[Path, bytes] | None = None,
) -> bytes:
    """Verify witnesses mathematically, render the diagnostic diagram, and validate PNG bytes."""
    verified_panels = verify_figure_witnesses(witness_dir, bytes_cache=bytes_cache)

    im = Image.new("RGB", (3360, 1560), "white")
    d = ImageDraw.Draw(im)

    def draw_text(x: float, y: float, s: object, z: int, b: bool = False, c: str = NAVY, anchor: str = "mm") -> None:
        d.text((x, y), str(s), font=load_font(z, b), fill=c, anchor=anchor)

    def draw_circle(x: float, y: float, r: float, c: str) -> None:
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)

    def draw_line(a: tuple[float, float], b: tuple[float, float], col: str = "#75869A", width: int = 5) -> None:
        d.line([a, b], fill=col, width=width)

    def draw_title_with_sub(cx: float, cy: float, prefix: str, sub: str, size: int = 48) -> None:
        f_main = load_font(size, True)
        f_sub = load_font(int(size * 0.65), True)
        w_main = d.textlength(prefix, font=f_main)
        w_sub = d.textlength(sub, font=f_sub)
        x0 = cx - (w_main + w_sub) / 2
        d.text((x0, cy), prefix, font=f_main, fill=NAVY, anchor="lm")
        d.text((x0 + w_main + 1, cy + size * 0.22), sub, font=f_sub, fill=NAVY, anchor="lm")

    draw_text(85, 91, "Exact local antimagic labelings of three cubic graphs", 70, True, anchor="lm")
    draw_text(
        85,
        178,
        "Edge labels run from 1 to |E|. Each colored vertex displays the sum of its three incident edge labels.",
        40,
        False,
        SLATE,
        "lm",
    )
    draw_line((85, 244), (3275, 244), NAVY, 4)

    palette = ["#18588E", "#03766D", "#AA4717", "#754583"]
    for j, (panel, edges, sums) in enumerate(verified_panels):
        _, n, _, _, _, title, sub = panel
        x, y = 580 + j * 1100, 828
        if j:
            draw_line((x - 550, 295), (x - 550, 1420), "#DDE4E9", 3)
        weights = sorted(set(sums))
        require(len(weights) <= len(palette), "weight count exceeds figure palette")
        colors = dict(zip(weights, palette))
        if sub is None:
            draw_text(x, 315, title, 48, True)
        else:
            draw_title_with_sub(x, 315, title, sub, 48)
        pts = [
            polar(x, y, 415, i, 2 * n) if j == 2 else polar(x, y, 415 if i < n else 225, i % n, n)
            for i in range(2 * n)
        ]
        for a, b, _ in edges:
            draw_line(pts[a], pts[b])
        for a, b, w in edges:
            t = 0.5
            if j == 2 and b - a == n:
                t = 0.245
            if j != 2 and a >= n:
                t = 0.5
            u, v = [(1 - t) * p + t * q for p, q in zip(pts[a], pts[b])]
            draw_circle(u, v, 28, "white")
            draw_text(u, v, w, 36, True)
        for i, (u, v) in enumerate(pts):
            draw_circle(u, v, 42, "white")
            draw_circle(u, v, 37, colors[sums[i]])
            draw_text(u, v, sums[i], 36, True, "white")
        draw_text(x, 1350, f"{len(weights)} weights   /   {len(edges)} edges", 40, True)
        draw_text(
            x,
            1413,
            "Counts by weight     " + "     ".join(f"{s} \u00d7 {sums.count(s)}" for s in weights),
            32,
            False,
            SLATE,
        )

    draw_line((85, 1475), (3275, 1475), "#DDE4E9", 3)
    draw_text(
        85,
        1517,
        "Exact edge-only local antimagic certificates (witnesses/small_5_4.csv, small_6_4.csv, M8_0.csv)",
        28,
        True,
        SLATE,
        "lm",
    )
    draw_text(3275, 1517, "Crossings without a colored vertex are not incidences.", 28, False, SLATE, "rm")

    buf = io.BytesIO()
    im.save(buf, format="PNG", dpi=(300, 300))
    rendered = buf.getvalue()
    validate_png_bytes(rendered, require_pillow=True)
    return rendered


def _parse_cli_args(argv: list[str]) -> dict[str, object]:
    check_only = False
    selftest = False
    raw_output_dir: str | None = None
    raw_output_path: str | None = None
    raw_witness_dir: str | None = None

    idx = 0
    while idx < len(argv):
        arg = argv[idx]
        require_str(arg, "cli_arg", non_empty=True, max_len=4096)
        if arg == "--check-only":
            require(not check_only, "duplicate --check-only flag")
            check_only = True
            idx += 1
        elif arg == "--selftest":
            require(not selftest, "duplicate --selftest flag")
            selftest = True
            idx += 1
        elif arg == "--output-dir":
            require(raw_output_dir is None, "duplicate --output-dir flag")
            require(idx + 1 < len(argv), "--output-dir requires a directory argument")
            raw_output_dir = argv[idx + 1]
            idx += 2
        elif arg.startswith("--output-dir="):
            require(raw_output_dir is None, "duplicate --output-dir flag")
            raw_output_dir = arg[len("--output-dir=") :]
            idx += 1
        elif arg in ("-o", "--output"):
            require(raw_output_path is None, "duplicate -o/--output flag")
            require(idx + 1 < len(argv), f"{arg} requires a file path argument")
            raw_output_path = argv[idx + 1]
            idx += 2
        elif arg.startswith("--output="):
            require(raw_output_path is None, "duplicate --output flag")
            raw_output_path = arg[len("--output=") :]
            idx += 1
        elif arg == "--witness-dir":
            require(raw_witness_dir is None, "duplicate --witness-dir flag")
            require(idx + 1 < len(argv), "--witness-dir requires a directory argument")
            raw_witness_dir = argv[idx + 1]
            idx += 2
        elif arg.startswith("--witness-dir="):
            require(raw_witness_dir is None, "duplicate --witness-dir flag")
            raw_witness_dir = arg[len("--witness-dir=") :]
            idx += 1
        else:
            raise ValueError(f"unknown argument: {arg}")

    if selftest:
        require(
            not check_only
            and raw_output_dir is None
            and raw_output_path is None
            and raw_witness_dir is None,
            "--selftest cannot be combined with other options",
        )
    if raw_output_dir is not None and raw_output_path is not None:
        raise ValueError("cannot specify both --output-dir and -o/--output")
    if check_only and (raw_output_dir is not None or raw_output_path is not None):
        raise ValueError("--check-only cannot be combined with --output-dir or -o/--output")

    return {
        "check_only": check_only,
        "selftest": selftest,
        "output_dir": raw_output_dir,
        "output_path": raw_output_path,
        "witness_dir": raw_witness_dir,
    }


def _prepare_figure_target(
    *,
    raw_output_dir: str | None,
    raw_output_path: str | None,
):
    if raw_output_dir is not None:
        require_str(raw_output_dir, "output_dir", non_empty=True, max_len=4096)
        resolved_dir = resolve_safe_path(
            raw_output_dir,
            expect_dir=True,
            must_exist=False,
            allow_os_leading_symlinks=True,
            forbid_trailing_slash=False,
            forbid_git_components=True,
        )
        for part in resolved_dir.parts:
            if is_git_component(part):
                raise ValueError("refusing to write inside a .git directory")
        target_raw = str(resolved_dir) + "/" + CANONICAL_FIGURE_NAME
        return prepare_output_target(
            target_raw,
            repo_root=REPO_ROOT,
            canonical_dir_rel="figures",
            canonical_filename=CANONICAL_FIGURE_NAME,
            allow_create_dirs=True,
        )

    if raw_output_path is not None:
        return prepare_output_target(
            raw_output_path,
            repo_root=REPO_ROOT,
            canonical_dir_rel="figures",
            canonical_filename=CANONICAL_FIGURE_NAME,
            allow_create_dirs=False,
        )

    return prepare_output_target(
        str(SCRIPT_DIR / CANONICAL_FIGURE_NAME),
        repo_root=REPO_ROOT,
        canonical_dir_rel="figures",
        canonical_filename=CANONICAL_FIGURE_NAME,
        allow_create_dirs=False,
    )


def _inject_unknown_critical_chunk(png_bytes: bytes) -> bytes:
    chunk_type = b"ABCD"
    payload = b"test"
    crc = zlib.crc32(chunk_type + payload) & 0xFFFFFFFF
    chunk = struct.pack(">I4s", len(payload), chunk_type) + payload + struct.pack(">I", crc)
    return png_bytes[:-12] + chunk + png_bytes[-12:]


def run_selftest() -> None:
    """Self-test figure verification, PNG validation, .git/containment guards, and atomic publish."""
    for bad_sz in (True, False, 0, "48"):
        try:
            load_font(bad_sz)
        except ValueError:
            pass
        else:
            raise ValueError(f"load_font accepted invalid size: {bad_sz!r}")

    cache: dict[Path, bytes] = {}
    rendered = render_diagnostic_png_bytes(WITNESS_DIR, bytes_cache=cache)
    validate_png_bytes(rendered, require_pillow=True)

    # Shipped canonical PNG must pass full validation and pinned SHA-256.
    _, shipped = read_regular_file_bytes(REPO_ROOT / CANONICAL_FIGURE_REL, bytes_cache=cache)
    require(
        hashlib.sha256(shipped).hexdigest() == CANONICAL_FIGURE_SHA256,
        "shipped canonical figure SHA-256 mismatch",
    )
    validate_png_bytes(shipped, require_pillow=True)

    # Unknown critical PNG chunk must be rejected.
    bad_png = _inject_unknown_critical_chunk(rendered)
    try:
        validate_png_bytes(bad_png, require_pillow=True)
    except ValueError:
        pass
    else:
        raise ValueError("unknown critical PNG chunk ABCD was accepted")

    with tempfile.TemporaryDirectory() as td:
        tmp_root = Path(td)
        # External atomic write via --output-dir and -o.
        out_dir = tmp_root / "out_dir"
        with _prepare_figure_target(raw_output_dir=str(out_dir), raw_output_path=None) as target:
            written = publish_bytes_atomically(target, rendered)
        _, check_raw = read_regular_file_bytes(written)
        require(check_raw == rendered, "published figure bytes mismatch")
        validate_png_bytes(check_raw, require_pillow=True)

        # Reject tampered external witness before rendering.
        bad_wdir = tmp_root / "bad_witnesses"
        bad_wdir.mkdir()
        for _, _, _, _, fname, _, _ in PANELS:
            data = (WITNESS_DIR / fname).read_bytes()
            if fname == "M8_0.csv":
                lines = data.decode("utf-8").split("\n")
                r1 = lines[1].split(",")
                r2 = lines[2].split(",")
                r1[2], r2[2] = r2[2], r1[2]
                lines[1], lines[2] = ",".join(r1), ",".join(r2)
                data = "\n".join(lines).encode("utf-8")
            (bad_wdir / fname).write_bytes(data)
        try:
            render_diagnostic_png_bytes(str(bad_wdir))
        except ValueError:
            pass
        else:
            raise ValueError("tampered external witness was accepted by figure.py")

        # Reject external .git/.GIT targets and trailing / or /.
        ext_git = tmp_root / "ext" / ".git"
        ext_git.mkdir(parents=True)
        for bad_out in (
            str(tmp_root / "ext" / ".git"),
            str(tmp_root / "ext" / ".GIT"),
            str(tmp_root / "ext" / ".git" / "diagnostic.png"),
            str(tmp_root / "ext" / ".GIT" / "diagnostic.png"),
            str(out_dir / "diagnostic.png") + "/",
            str(out_dir / "diagnostic.png") + "/.",
            str(SCRIPT_DIR / "other.png"),
        ):
            try:
                with _prepare_figure_target(raw_output_dir=None, raw_output_path=bad_out):
                    pass
            except ValueError:
                pass
            else:
                raise ValueError(f"forbidden output path accepted: {bad_out}")

        # Verify canonical mismatch protection refuses overwrite before publish.
        with _prepare_figure_target(
            raw_output_dir=None, raw_output_path=str(SCRIPT_DIR / "DIAGNOSTIC.PNG")
        ) as canon_target:
            require(canon_target.is_canonical, "mixed-case canonical alias not detected")
            require(canon_target.filename == CANONICAL_FIGURE_NAME, "canonical filename not normalized")
            if hashlib.sha256(rendered).hexdigest() != CANONICAL_FIGURE_SHA256:
                try:
                    publish_bytes_atomically(
                        canon_target,
                        rendered,
                        canonical_expected_sha256=CANONICAL_FIGURE_SHA256,
                    )
                except ValueError:
                    pass
                else:
                    raise ValueError("mismatched canonical PNG overwrite was not refused")


def main(argv: list[str]) -> int:
    opts = _parse_cli_args(argv)
    if opts["selftest"]:
        run_selftest()
        print("figure.py selftest PASS")
        return 0

    bytes_cache: dict[Path, bytes] = {}
    witness_dir = opts["witness_dir"]

    if opts["check_only"]:
        rendered = render_diagnostic_png_bytes(witness_dir, bytes_cache=bytes_cache)
        rendered_sha = hashlib.sha256(rendered).hexdigest()
        if witness_dir is None:
            _, shipped = read_regular_file_bytes(
                REPO_ROOT / CANONICAL_FIGURE_REL, bytes_cache=bytes_cache
            )
            shipped_sha = hashlib.sha256(shipped).hexdigest()
            require(shipped_sha == CANONICAL_FIGURE_SHA256, "shipped canonical PNG digest mismatch")
            validate_png_bytes(shipped, require_pillow=True)
            print(
                f"CHECK PASS: 3 witnesses verified, shipped PNG verified ({shipped_sha}), "
                f"rendered PNG valid ({rendered_sha})"
            )
        else:
            print(f"CHECK PASS: 3 external witnesses verified, rendered PNG valid ({rendered_sha})")
        return 0

    # Bind output target dir_fd BEFORE verification and rendering.
    with _prepare_figure_target(
        raw_output_dir=opts["output_dir"],  # type: ignore[arg-type]
        raw_output_path=opts["output_path"],  # type: ignore[arg-type]
    ) as target:
        rendered = render_diagnostic_png_bytes(witness_dir, bytes_cache=bytes_cache)
        rendered_sha = hashlib.sha256(rendered).hexdigest()
        if target.is_canonical and rendered_sha != CANONICAL_FIGURE_SHA256:
            raise ValueError(
                "rendered PNG SHA-256 differs from pinned immutable figures/diagnostic.png; "
                "refusing to overwrite shipped canonical figure. "
                "Use --output-dir DIR or -o PATH outside the repository."
            )
        written = publish_bytes_atomically(
            target,
            rendered,
            canonical_expected_sha256=CANONICAL_FIGURE_SHA256 if target.is_canonical else None,
        )
    print(f"WROTE {written} sha256={rendered_sha}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (ValueError, OSError) as exc:
        raise SystemExit("ERROR: " + str(exc)) from None
