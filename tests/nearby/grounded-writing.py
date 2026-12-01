"""Compare Icelandic writing from verified source notes on local CPU models."""

import argparse
import json
from pathlib import Path
import re
from time import monotonic

MODELS = {
    'ami': 'arnastofnun/Qwen3-4B-wmt26-AMI-en-is',
    'qwen3': 'Qwen/Qwen3-4B-Instruct-2507',
}
SAMPLES = Path(__file__).with_name('grounded-writing.json')
INSTRUCTION = (
    'Þú skrifar fyrir íslenskt ferðakerfi. Semdu eina stutta, eðlilega málsgrein á íslensku '
    'úr staðreyndunum sem þér eru gefnar. Segðu hvað gerir viðfangsefnið áhugavert. '
    'Varðveittu sérnöfn, tölur, tímaröð og fyrirvara. Bættu engri nýrri staðhæfingu við. '
    'Skilaðu aðeins málsgreininni, án fyrirsagnar eða heimildaskrár.'
)


def facts_match(text, sample):
    return {
        'mentions': [bool(re.search(pattern, text, re.IGNORECASE)) for pattern in sample['checks']],
        'numbers_exact': sorted(set(re.findall(r'\d+', text))) == sorted(sample['numbers']),
    }


def compose(model, tokenizer, sample, torch):
    notes = '\n'.join('- ' + fact for fact in sample['facts'])
    prompt = tokenizer.apply_chat_template([
        {'role': 'system', 'content': INSTRUCTION},
        {'role': 'user', 'content': 'Viðfangsefni: ' + sample['subject'] + '\nStaðreyndir:\n' + notes},
    ], tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(prompt, return_tensors='pt')
    with torch.inference_mode():
        result = model.generate(**inputs, max_new_tokens=130, do_sample=False,
                                pad_token_id=tokenizer.eos_token_id)
    return tokenizer.decode(result[0, inputs['input_ids'].size(-1):], skip_special_tokens=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine', choices=MODELS)
    args = parser.parse_args()
    import torch
    from reynir_correct import GreynirCorrectAPI
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.set_num_threads(4)
    model_id = MODELS[args.engine]
    started = monotonic()
    # The AMI model card identifies the original Qwen tokenizer as its tokenizer.
    tokenizer = AutoTokenizer.from_pretrained(MODELS['qwen3'], trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(model_id, dtype=torch.bfloat16,
                                                 trust_remote_code=False).eval()
    print(json.dumps({'model': model_id, 'revision': model.config._commit_hash,
                      'load_seconds': round(monotonic() - started, 2)}), flush=True)
    reviewer = GreynirCorrectAPI.from_options()
    for sample in json.loads(SAMPLES.read_text(encoding='utf-8')):
        started = monotonic()
        text = compose(model, tokenizer, sample, torch)
        seconds = round(monotonic() - started, 2)
        findings = [annotation.code for sentence in reviewer.correct(text).sentences
                    for annotation in (sentence.annotations or [])]
        print(json.dumps({'id': sample['id'], 'references': sample['sources'], 'output': text,
                          'seconds': seconds, 'grammar_findings': findings, **facts_match(text, sample)},
                         ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
