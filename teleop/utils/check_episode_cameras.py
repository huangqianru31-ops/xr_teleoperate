import argparse
import json
from pathlib import Path


def infer_expected_keys(items):
    key_sets = [set((item.get("colors") or {}).keys()) for item in items]
    non_empty = [keys for keys in key_sets if keys]
    if not non_empty:
        return []
    expected = set()
    for keys in non_empty:
        if len(keys) > len(expected):
            expected = set(keys)
    return sorted(expected)


def contiguous_ranges(indices):
    if not indices:
        return []
    ranges = []
    start = prev = indices[0]
    for idx in indices[1:]:
        if idx == prev + 1:
            prev = idx
            continue
        ranges.append((start, prev))
        start = prev = idx
    ranges.append((start, prev))
    return ranges


def format_ranges(indices):
    ranges = contiguous_ranges(indices)
    if not ranges:
        return "none"
    parts = []
    for start, end in ranges[:10]:
        parts.append(str(start) if start == end else f"{start}-{end}")
    if len(ranges) > 10:
        parts.append("...")
    return ", ".join(parts)


def validate_episode(episode_dir, expected_keys):
    data_path = episode_dir / "data.json"
    with data_path.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    items = payload.get("data", [])
    if not expected_keys:
        expected_keys = infer_expected_keys(items)

    report = {
        "episode_dir": str(episode_dir),
        "data_path": str(data_path),
        "total_items": len(items),
        "expected_keys": expected_keys,
        "missing_by_camera": {key: [] for key in expected_keys},
        "missing_file_by_camera": {key: [] for key in expected_keys},
        "incomplete_items": [],
        "valid_items": [],
    }

    for pos, item in enumerate(items):
        colors = item.get("colors") or {}
        missing_any = False
        for key in expected_keys:
            rel_path = colors.get(key)
            if rel_path is None:
                report["missing_by_camera"][key].append(pos)
                missing_any = True
                continue
            abs_path = episode_dir / rel_path
            if not abs_path.exists():
                report["missing_file_by_camera"][key].append(pos)
                missing_any = True
        if missing_any:
            report["incomplete_items"].append(pos)
        else:
            report["valid_items"].append(item)

    return payload, report


def print_report(report):
    print(f"episode: {report['episode_dir']}")
    print(f"items: {report['total_items']}")
    print(f"expected cameras: {report['expected_keys']}")
    print(f"incomplete items: {len(report['incomplete_items'])}")
    print(f"incomplete item ranges: {format_ranges(report['incomplete_items'])}")
    for key in report["expected_keys"]:
        missing = report["missing_by_camera"][key]
        missing_file = report["missing_file_by_camera"][key]
        print(
            f"{key}: missing key={len(missing)} ({format_ranges(missing)}), "
            f"missing file={len(missing_file)} ({format_ranges(missing_file)})"
        )


def write_clean_json(payload, report, output_path):
    clean_payload = dict(payload)
    clean_payload["data"] = report["valid_items"]
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(clean_payload, f, ensure_ascii=False, indent=4)


def main():
    parser = argparse.ArgumentParser(
        description="Check camera completeness in an xr_teleoperate episode."
    )
    parser.add_argument("episode_dir", help="Path to episode_xxxx directory")
    parser.add_argument(
        "--expected-keys",
        nargs="*",
        default=None,
        help="Expected color keys, e.g. color_0 color_1 color_2",
    )
    parser.add_argument(
        "--write-clean-json",
        action="store_true",
        help="Write data.clean.json with incomplete frames removed",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Optional output path for cleaned JSON",
    )
    args = parser.parse_args()

    episode_dir = Path(args.episode_dir).expanduser().resolve()
    payload, report = validate_episode(episode_dir, args.expected_keys or [])
    print_report(report)

    if args.write_clean_json:
        output_path = (
            Path(args.output).expanduser().resolve()
            if args.output
            else episode_dir / "data.clean.json"
        )
        write_clean_json(payload, report, output_path)
        print(f"clean json written to: {output_path}")


if __name__ == "__main__":
    main()
