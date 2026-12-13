import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {review} from './policy.mjs';

const cases = JSON.parse(readFileSync(new URL('./quote_cases.json', import.meta.url)));
for (const row of cases) {
  test(row.name, () => {
    for (let attempt = 0; attempt < 2; attempt++) {
      assert.equal(review(row.current, row.submitted), row.expected);
    }
  });
}
