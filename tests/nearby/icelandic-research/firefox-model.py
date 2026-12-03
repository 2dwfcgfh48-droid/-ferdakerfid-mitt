"""Fetch official Mozilla English-to-Icelandic model attachments for the WASM probe."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlencode, urljoin
from urllib.request import urlopen

ROOT = "https://firefox.settings.services.mozilla.com/v1/"
PARTS = {"model", "vocab", "lex"}
GENERIC = {"model": "model.enis.intgemm.alphas.bin.gz",
           "vocab": "vocab.enis.spm.gz", "lex": "lex.50.50.enis.s2t.bin.gz"}

def fetch(url):
    with urlopen(url, timeout=60) as response:
        return response.read()

destination = Path(sys.argv[1])
query = urlencode({"sourceLanguage": "en", "targetLanguage": "is"})
data = json.loads(fetch(ROOT + "buckets/main/collections/translations-models/records?" + query))["data"]
groups = {}
for row in data:
    if row["sourceLanguage"] == "en" and row["targetLanguage"] == "is" and row["fileType"] in PARTS:
        key = row["architecture"], row["version"]
        groups.setdefault(key, {})[row["fileType"]] = row
complete = [key for key, group in groups.items() if group.keys() == PARTS
            and re.fullmatch(r"\d+(\.\d+)+", key[1])
            and group["model"]["name"].endswith("intgemm.alphas.bin")]
if not complete:
    raise RuntimeError(f"No compatible en-is triplet in Mozilla's registry: {list(groups)}")
chosen = max(complete, key=lambda key: tuple(map(int, key[1].split("."))))
base = json.loads(fetch(ROOT))["capabilities"]["attachments"]["base_url"]
manifest = {}
for part, row in groups[chosen].items():
    attachment = row["attachment"]
    raw = fetch(urljoin(base, attachment["location"]))
    digest = sha256(raw).hexdigest()
    if digest != attachment["hash"] or len(raw) != attachment["size"]:
        raise RuntimeError(f"Unexpected Mozilla attachment for {part}")
    (destination / GENERIC[part]).write_bytes(raw)
    manifest[GENERIC[part]] = digest
(destination / "model-hashes.json").write_text(json.dumps(manifest))
print(json.dumps({"mozilla_release": chosen, "files": manifest}), flush=True)
