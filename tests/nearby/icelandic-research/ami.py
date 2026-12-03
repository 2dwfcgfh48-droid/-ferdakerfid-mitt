"""Compare a translation-specific adapter on three previously published test inputs."""
import json
from pathlib import Path
from time import monotonic

from huggingface_hub import model_info
from peft import PeftModel
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE = "arnastofnun/Qwen3-4B-wmt26-AMI-en-is"
ADAPTER = BASE + "-lora"
TOKENIZER = "Qwen/Qwen3-4B-Instruct-2507"
INPUTS = Path(__file__).parents[1] / "hplt-v2" / "samples.jsonl"
IDS = {"T02", "G03", "M02"}

torch.set_num_threads(4)
base_sha = model_info(BASE).sha
adapter_info = model_info(ADAPTER)
adapter_sha = adapter_info.sha
has_tokenizer = any(file.rfilename == "tokenizer.json" for file in adapter_info.siblings)
tokenizer_id = ADAPTER if has_tokenizer else TOKENIZER
tokenizer_sha = adapter_sha if has_tokenizer else model_info(TOKENIZER).sha
print(json.dumps({"base_revision": base_sha, "adapter_revision": adapter_sha,
                  "tokenizer": tokenizer_id, "tokenizer_revision": tokenizer_sha}), flush=True)
start = monotonic()
tokenizer = AutoTokenizer.from_pretrained(tokenizer_id, revision=tokenizer_sha, trust_remote_code=False)
base = AutoModelForCausalLM.from_pretrained(BASE, revision=base_sha, dtype=torch.bfloat16,
                                           trust_remote_code=False)
model = PeftModel.from_pretrained(base, ADAPTER, revision=adapter_sha).eval()
print(json.dumps({"load_with_download_seconds": round(monotonic() - start, 2)}), flush=True)
samples = map(json.loads, INPUTS.read_text(encoding="utf-8").splitlines())
for row in samples:
    if row["id"] not in IDS:
        continue
    prompt = tokenizer.apply_chat_template([
        {"role": "system", "content": "Translate into natural Icelandic, preserving the original meaning, "
                                      "nuances and formatting. Return only the translation."},
        {"role": "user", "content": "Translate the English text into Icelandic without commentary.\n" + row["source"]},
    ], tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(prompt, return_tensors="pt")
    start = monotonic()
    with torch.inference_mode():
        result = model.generate(**inputs, max_new_tokens=112, do_sample=False,
                                pad_token_id=tokenizer.eos_token_id)
    generated = result[0, inputs["input_ids"].shape[-1]:]
    print(json.dumps({"id": row["id"], "source": row["source"],
                      "translation": tokenizer.decode(generated, skip_special_tokens=True).strip(),
                      "seconds": round(monotonic() - start, 2),
                      "hit_token_limit": len(generated) == 112}, ensure_ascii=False), flush=True)
