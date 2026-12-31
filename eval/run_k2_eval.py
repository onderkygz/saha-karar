"""Altın pano setinde çevrimdışı kalite kontrolü ve isteğe bağlı K2 değerlendirmesi."""
import argparse
import asyncio
import base64
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
BACKEND = str(ROOT / "backend")
if BACKEND not in sys.path:
    sys.path.insert(0, BACKEND)

from nvidia_vision import analyze_photo_with_nvidia, get_nvidia_config, prepare_ocr_data_url
from training.sanitizer import sanitize_image_for_training

FIELDS = ("main_breaker", "rcd_present", "rcd_rating_ma", "rcd_type", "mcb_ratings",
          "grounding_bar_visible", "cabling_condition", "burn_or_heat_marks")


def validate_manifest_entry(entry):
    if not isinstance(entry, dict):
        return False
    for key in ("id", "filename", "photo_type", "facility_class", "earthing_system"):
        if not isinstance(entry.get(key), str) or not entry[key].strip():
            return False
    name = entry["filename"]
    if name in (".", "..") or any(c in name for c in "/\\\0"):
        return False
    expected = entry.get("expected_k2")
    if not isinstance(entry.get("notes"), str) or not isinstance(expected, dict) or set(expected) != set(FIELDS):
        return False
    if entry.get("status") == "template_unannotated":
        return entry.get("annotation_required") is True and all(v is None for v in expected.values())
    return (entry.get("status") == "annotated" and entry.get("annotation_required") is False
            and any(v is not None for v in expected.values()))


def _unknown(value):
    return value is None or isinstance(value, str) and value.strip().lower() in ("", "unreadable")


def compute_unreadable_ratio(payload):
    values = [v for k, v in payload.items() if k not in ("photo_path", "photo_sha256")]
    return sum(map(_unknown, values)) / len(values) if values else 0.0


def _scores(counts):
    tp, fp, fn = (counts[k] for k in ("tp", "fp", "fn"))
    return dict(tp=tp, fp=fp, fn=fn, precision=tp / (tp + fp or 1),
                recall=tp / (tp + fn or 1), f1=2 * tp / (2 * tp + fp + fn or 1))


def compute_field_metrics(expected, predicted):
    per_field = {}
    total = Counter()
    for key, target in expected.items():
        if _unknown(target):
            continue
        value = predicted.get(key)
        match = json.dumps(target, sort_keys=True) == json.dumps(value, sort_keys=True)
        counts = Counter(tp=int(match), fp=int(not match and not _unknown(value)), fn=int(not match))
        total.update(counts)
        per_field[key] = _scores(counts)
    return dict(_scores(total), per_field=per_field)


def compute_p95_latency_ms(latencies):
    return sorted(latencies)[math.ceil(len(latencies) * .95) - 1] if latencies else 0.0


def _manifest(path):
    entries = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(entries, list) or not entries or not all(map(validate_manifest_entry, entries)):
        raise ValueError("Geçersiz K2 manifesti")
    for key in ("id", "filename"):
        if len({e[key] for e in entries}) != len(entries):
            raise ValueError(f"Tekrarlanan {key}")
    return entries


def _prepare(entry, directory):
    path = Path(directory) / entry["filename"]
    if path.is_symlink() or not path.is_file():
        return {"reason": "missing_file"}
    return sanitize_image_for_training(path.read_bytes())


async def _evaluate(manifest_path, images_dir, live):
    entries = _manifest(manifest_path)
    reasons = Counter()
    edges, sizes, originals = [], [], []
    times, ratios = [], []
    totals = defaultdict(Counter)
    results = []
    for entry in entries:
        image = _prepare(entry, images_dir)
        row = {"id": entry["id"], "reason": image["reason"].lower()}
        results.append(row)
        if not image.get("accepted"):
            reasons[row["reason"]] += 1
            continue
        encoded = base64.b64encode(image["clean_bytes"]).decode("ascii")
        url = "data:image/jpeg;base64," + encoded
        edges.append(image["edge_std"])
        originals.append(len(encoded))
        sizes.append(len(prepare_ocr_data_url(url).split(",", 1)[1]))
        row.update(edge_std=edges[-1], clean_b64_bytes=originals[-1], ocr_b64_bytes=sizes[-1])
        if not live:
            continue

        directive = {
            "ai_vision_steps": [f"{entry['facility_class']} {entry['earthing_system']} "
                                f"{entry['photo_type']} görselindeki K2 alanlarını çıkar.",
                                "Ana kesiciyi ve sigortaları kodlarıyla, RCD akımını mA olarak yaz. "
                                "Varlık ve görünürlük için boolean, sigortalar için liste kullan."],
            "strict_anti_hallucination_rules": ["Okunamayan alanı null bırak."],
            "json_template_to_submit": dict.fromkeys(FIELDS),
        }
        start = time.perf_counter()
        try:
            response = await analyze_photo_with_nvidia(url, directive, image["clean_sha256"], entry["filename"])
            payload = response["vision_payload"]
            if not isinstance(payload, dict):
                raise ValueError("JSON nesnesi bekleniyor")
            json.dumps(payload, allow_nan=False)
        except Exception:
            row["json_valid"] = False
            payload = {}
        else:
            row["json_valid"] = True
        finally:
            times.append((time.perf_counter() - start) * 1000)
            row["latency_ms"] = times[-1]
        prediction = {key: payload.get(key) for key in FIELDS}
        if row["json_valid"]:
            ratios.append(compute_unreadable_ratio(prediction))
            row["unreadable_ratio"] = ratios[-1]
        if not entry["annotation_required"]:
            metrics = compute_field_metrics(entry["expected_k2"], prediction)
            row["field_metrics"] = metrics
            for key, scores in metrics["per_field"].items():
                totals[key].update({k: scores[k] for k in ("tp", "fp", "fn")})

    summary = dict(total=len(entries), accepted=len(edges), rejected=sum(reasons.values()),
                   rejection_reasons=dict(reasons), avg_edge_std=mean(edges or [0]),
                   avg_clean_b64_bytes=mean(originals or [0]), avg_ocr_b64_bytes=mean(sizes or [0]),
                   results=results)
    if live:
        summary.update(json_valid_rate=len(ratios) / len(times) if times else None,
                       unreadable_ratio=mean(ratios) if ratios else None,
                       p95_latency_ms=compute_p95_latency_ms(times),
                       field_metrics={k: _scores(v) for k, v in totals.items()})
    return summary


def run_dry_eval(manifest_path, images_dir):
    return asyncio.run(_evaluate(manifest_path, images_dir, False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).with_name("golden_manifest.json"))
    parser.add_argument("--images-dir", type=Path, default=ROOT / "STOK GORSEL")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--live", action="store_true", help="API kredisi harcar")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.live:
        config = get_nvidia_config()
        if not (config["primary_configured"] or config["secondary_configured"]):
            parser.error("NVIDIA yapılandırması eksik. NVIDIA_PRIMARY_API_KEY tanımlayın.")
    try:
        report = asyncio.run(_evaluate(args.manifest, args.images_dir, args.live))
        data = json.dumps(report, ensure_ascii=False, indent=2)
        if args.output:
            with args.output.open("x", encoding="utf-8") as out:
                print(data, file=out)
        print(data)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
