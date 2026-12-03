import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';
import {gunzipSync} from 'node:zlib';
import {BatchTranslator} from '@browsermt/bergamot-translator';

const directory = process.argv[2];
const files = {
  model: ['model.enis.intgemm.alphas.bin.gz', '2197e9070d9da37ad15cd9b71650006bc1703ef84b09e136d25dbda025a793df'],
  vocab: ['vocab.enis.spm.gz', '38d5822b0b6de5198d28c0c60fd87b3957d2b02b1bc9882778e6cc04dc8a79db'],
  lex: ['lex.50.50.enis.s2t.bin.gz', 'ac58e32149fde7fc848312ff4eb2b41679d08d2244ee329085d147bd776457e9'],
};
const buffers = new Map();

for (const [name, expected] of Object.values(files)) {
  const compressed = await readFile(join(directory, name));
  if (createHash('sha256').update(compressed).digest('hex') !== expected) {
    throw new Error(`Unexpected SHA-256 for ${name}`);
  }
  const data = gunzipSync(compressed);
  buffers.set(name, data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength));
}

class OfflineTranslator extends BatchTranslator {
  async loadModelRegistery() {
    return [{
      from: 'en',
      to: 'is',
      files: Object.fromEntries(Object.entries(files).map(([part, [name]]) => [part, {name}])),
    }];
  }

  async fetch(name) {
    return buffers.get(name);
  }
}

const samples = (await readFile(new URL('../hplt-v2/samples.jsonl', import.meta.url), 'utf8'))
  .trim().split('\n').map(line => JSON.parse(line))
  .filter(row => ['T02', 'G03', 'M02'].includes(row.id));
const translator = new OfflineTranslator({pivotLanguage: null, workers: 1, batchSize: 1});
try {
  const start = performance.now();
  await translator.translate({from: 'en', to: 'is', text: 'The train leaves the station.'});
  console.log(JSON.stringify({startup_with_warmup_seconds: (performance.now() - start) / 1000,
                              node: process.version}));
  for (const {id, source} of samples) {
    const start = performance.now();
    const {target} = await translator.translate({from: 'en', to: 'is', text: source});
    console.log(JSON.stringify({id, source, translation: target.text,
                                seconds: (performance.now() - start) / 1000}));
  }
} finally {
  translator.delete();
}
