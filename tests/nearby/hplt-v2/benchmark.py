"""Run HPLT v2.0 English-to-Icelandic with the native Marian CPU decoder."""
import argparse
from collections import Counter
from hashlib import file_digest
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import re
import resource
import statistics
from time import perf_counter

MODEL = "HPLT/translate-en-is-v2.0-hplt_opus"
REVISION = "9195d5c2c83740ac82ebfadedb31b41e757e4f2b"
WEIGHTS = "model.npz.best-chrf.npz"
VOCAB = "model.en-is.spm"
HASHES = {
    WEIGHTS: "630dea0d94f552a8817ea6ba1387989db37cc56451ca652248f7e0a94f944824",
    VOCAB: "609859020fe1e24103b2ae743fd7b0890aecd80cb9af85e2a9648928b51e2b34",
}
SAMPLES = Path(__file__).with_name("samples.jsonl")
NUMBER = re.compile(r"\d+(?:[:.,]\d+)?")
EURO = re.compile(r"€|\bEUR\b|\bevr[auó]\w*\b", re.IGNORECASE)


def read_samples():
    cases = [json.loads(line) for line in SAMPLES.read_text(encoding="utf-8").splitlines()]
    if len(cases) != 20 or len({case["id"] for case in cases}) != 20:
        raise ValueError("Expected 20 unique samples")
    if any(not case["source"].strip() or any(
        name.casefold() not in case["source"].casefold() for name in case["anchors"]
    ) for case in cases):
        raise ValueError("Expected a source and matching anchor names in every sample")
    return cases


def number_tokens(text):
    return Counter(token.replace(",", ".") for token in NUMBER.findall(text))


def checks(case, output):
    original = number_tokens(case["source"])
    actual = number_tokens(output)
    return {
        "missing_numeric_tokens": list((original - actual).elements()),
        "extra_numeric_tokens": list((actual - original).elements()),
        "missing_literal_anchors": [
            name for name in case["anchors"] if name.casefold() not in output.casefold()
        ],
        "euro_mentions_match": len(EURO.findall(case["source"])) == len(EURO.findall(output)),
    }


def translate(decoder, source):
    start = perf_counter()
    translations = decoder.translate([source])
    duration = perf_counter() - start
    if len(translations) != 1 or not translations[0].strip():
        raise RuntimeError("Marian returned no single nonempty translation")
    return translations[0], duration


def emit(record):
    print(json.dumps(record, ensure_ascii=False), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, required=True)
    args = parser.parse_args()
    cases = read_samples()
    sizes = {}
    for name, expected in HASHES.items():
        path = args.model_dir / name
        with path.open("rb") as file:
            if file_digest(file, "sha256").hexdigest() != expected:
                parser.error(f"Unexpected SHA-256 for {name}")
        sizes[name] = path.stat().st_size

    os.environ["OMP_NUM_THREADS"] = "2"
    os.environ["OPENBLAS_NUM_THREADS"] = "2"
    from pymarian import Translator

    start = perf_counter()
    decoder = Translator(
        "--cpu-threads 2 --beam-size 6 --mini-batch 1 --maxi-batch 1 "
        "--max-length 512 --max-length-factor 3 --quiet --quiet-translation",
        models=[str(args.model_dir / WEIGHTS)],
        vocabs=[str(args.model_dir / VOCAB)] * 2,
    )
    load_seconds = perf_counter() - start
    _, warmup_seconds = translate(decoder, "The tour starts at the station.")
    emit({
        "type": "environment", "model": MODEL, "revision": REVISION, "bytes": sizes,
        "python": platform.python_version(), "platform": platform.platform(),
        "pymarian": version("pymarian"), "cpu_threads": 2, "beam_size": 6,
        "load_seconds": load_seconds, "warmup_seconds": warmup_seconds,
    })
    durations = []
    for case in cases:
        output, duration = translate(decoder, case["source"])
        durations.append(duration)
        emit({
            "type": "translation", **case, "translation": output, "seconds": duration,
            "automatic_checks": checks(case, output),
        })
    emit({
        "type": "summary", "samples": len(durations), "total_seconds": sum(durations),
        "median_seconds": statistics.median(durations), "min_seconds": min(durations),
        "max_seconds": max(durations), "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    })


if __name__ == "__main__":
    main()
