"""Run independent, key-free translators against the same public Icelandic benchmark."""

from importlib.metadata import version
import argparse
import json
import re
from time import monotonic

from translate_text import valid_translation


MODELS = {'opus': 'Helsinki-NLP/opus-mt-en-is', 'm2m100': 'facebook/m2m100_418M',
          'hplt': 'HPLT/translate-en-is-v1.0-hplt_opus',
          'nllb': 'facebook/nllb-200-distilled-600M', 'qwen': 'Qwen/Qwen2.5-1.5B-Instruct'}
ENGLISH_ONLY = {'opus', 'hplt'}
NLLB_LANG = {'en': 'eng_Latn', 'fr': 'fra_Latn', 'es': 'spa_Latn', 'ja': 'jpn_Jpan'}
FACTS = (
    (r'pantheon', r'forn|antík', r'heimsminja', r'forum|torg'),
    (r'lýðveld', r'(?<!lýð)veld[ia]|keisaradæm', r'síð|seinna|síðar'),
    (r'333', r'stál', r'tókýó|tokyo', r'bygg|reis', r'skrá'),
    (r'romulus|rómúlus', r'remus|remús', r'þjóðsögn|þjóðsög|sagan segir|arfsögn',
     r'f\.\s*kr\.|fyrir krist'),
    (r'museo nacional del prado', r'friðlýs|söguleg|menningarminj', r'list'),
    (r'333', r'tókýó|tokyo', r'bygg|reis', r'skrá'),
)
CASES = (
    ('en', 'Pantheon and the Roman Forums are among the monuments of antiquity in the World Heritage site.',
     ('Pantheon',), 'https://whc.unesco.org/en/list/91/'),
    ('en', 'Rome became the centre of the Roman Republic and later of the Roman Empire.',
     (), 'https://whc.unesco.org/en/list/91/'),
    ('en', 'The 333-metre steel Tokyo Tower was built in 1958 and registered in 2013.',
     (), 'https://kunishitei.bunka.go.jp/heritage/detail/101/00009591'),
    ('fr', 'Selon la légende, Romulus et Remus fondèrent Rome en 753 av. J.-C.',
     ('Remus',), 'https://whc.unesco.org/en/list/91/'),
    ('es', 'En 1962, el Museo Nacional del Prado fue declarado monumento histórico-artístico.',
     ('Museo Nacional del Prado',), 'https://www.boe.es/boe/dias/1962/03/09/pdfs/A03311-03313.pdf'),
    ('ja', '東京タワーは1958年に建てられ、高さは333メートル。2013年に登録された。',
     (), 'https://kunishitei.bunka.go.jp/heritage/detail/101/00009591'),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine', choices=MODELS)
    args = parser.parse_args()

    import torch
    from reynir_correct import GreynirCorrectAPI
    from transformers import AutoModelForCausalLM, AutoModelForSeq2SeqLM, AutoTokenizer

    torch.set_num_threads(2)
    model_id = MODELS[args.engine]
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=False)
    model_class = AutoModelForCausalLM if args.engine == 'qwen' else AutoModelForSeq2SeqLM
    model = model_class.from_pretrained(model_id, trust_remote_code=False).eval()
    reviewer = GreynirCorrectAPI.from_options()
    print(json.dumps({'model': model_id, 'revision': model.config._commit_hash,
                      'reviewer': version('reynir-correct')}, ensure_ascii=False), flush=True)
    for index, (language, original, names, reference) in enumerate(CASES):
        if args.engine in ENGLISH_ONLY and language != 'en':
            continue
        start = monotonic()
        if args.engine == 'qwen':
            translated = instruct(model, tokenizer, torch, [
                {'role': 'system', 'content': 'You translate museum texts into natural Icelandic. '
                 'Preserve facts, names, dates, qualifications and chronology. Add nothing. '
                 'Return only the Icelandic paragraph.'},
                {'role': 'user', 'content': original},
            ])
        else:
            generate = {'num_beams': 3, 'max_new_tokens': 150}
            if args.engine == 'm2m100':
                tokenizer.src_lang = language
                generate['forced_bos_token_id'] = tokenizer.get_lang_id('is')
            elif args.engine == 'nllb':
                tokenizer.src_lang = NLLB_LANG[language]
                generate['forced_bos_token_id'] = tokenizer.convert_tokens_to_ids('isl_Latn')
            inputs = tokenizer(original, return_tensors='pt')
            with torch.inference_mode():
                tokens = model.generate(**inputs, **generate)
            translated = tokenizer.decode(tokens[0], skip_special_tokens=True)
        row = {'source': language, 'original': original, 'reference': reference}
        report(row, 'translation', translated, original, names, FACTS[index], reviewer, start)
        if args.engine == 'qwen':
            start = monotonic()
            revised = instruct(model, tokenizer, torch, [
                {'role': 'system', 'content': 'You are an Icelandic museum editor. Compare the draft '
                 'with the original. Fix any loss of meaning and improve the Icelandic grammar and '
                 'flow. Keep original names, dates, measurements and qualifications. Add nothing. '
                 'Return only the revised Icelandic paragraph.'},
                {'role': 'user', 'content': f'Original: {original}\nIcelandic draft: {translated}'},
            ])
            report(row, 'revision', revised, original, names, FACTS[index], reviewer, start)


def instruct(model, tokenizer, torch, messages):
    tokens = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(tokens, return_tensors='pt')
    with torch.inference_mode():
        output = model.generate(**inputs, max_new_tokens=120, do_sample=False,
                                pad_token_id=tokenizer.eos_token_id)
    return tokenizer.decode(output[0, inputs['input_ids'].shape[1]:], skip_special_tokens=True).strip()


def report(case, stage, output, original, names, facts, reviewer, start):
    findings = [annotation.code for sentence in reviewer.correct(output).sentences
                for annotation in (sentence.annotations or [])]
    print(json.dumps({**case, 'stage': stage, 'output': output,
                      'seconds': round(monotonic() - start, 3),
                      'passed_mechanical_checks': valid_translation(original, output, names),
                      'facts_matching': [bool(re.search(pattern, output, re.IGNORECASE)) for pattern in facts],
                      'grammar_findings': findings}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
