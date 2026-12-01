"""Run independent, key-free translators against the same public Icelandic benchmark."""

from importlib.metadata import version
import argparse
import json
from time import monotonic

from translate_text import valid_translation


MODELS = {'opus': 'Helsinki-NLP/opus-mt-en-is', 'm2m100': 'facebook/m2m100_418M',
          'hplt': 'HPLT/translate-en-is-v1.0-hplt_opus'}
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
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    torch.set_num_threads(2)
    model_id = MODELS[args.engine]
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=False)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_id, trust_remote_code=False).eval()
    reviewer = GreynirCorrectAPI.from_options()
    print(json.dumps({'model': model_id, 'revision': model.config._commit_hash,
                      'reviewer': version('reynir-correct')}, ensure_ascii=False), flush=True)
    for language, original, names, reference in CASES:
        if args.engine != 'm2m100' and language != 'en':
            continue
        generate = {'num_beams': 3, 'max_new_tokens': 180}
        if args.engine == 'm2m100':
            tokenizer.src_lang = language
            generate['forced_bos_token_id'] = tokenizer.get_lang_id('is')
        input_tokens = tokenizer(original, return_tensors='pt')
        start = monotonic()
        with torch.inference_mode():
            tokens = model.generate(**input_tokens, **generate)
        translated = tokenizer.decode(tokens[0], skip_special_tokens=True)
        findings = [annotation.code for sentence in reviewer.correct(translated).sentences
                    for annotation in (sentence.annotations or [])]
        print(json.dumps({'source': language, 'original': original, 'reference': reference,
                          'output': translated, 'seconds': round(monotonic() - start, 3),
                          'passed_mechanical_checks': valid_translation(original, translated, names),
                          'grammar_findings': findings}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
