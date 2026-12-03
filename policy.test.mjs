import test from 'node:test';
import assert from 'node:assert/strict';
import {review} from './policy.mjs';
const current={revision:2,pence:125000};
for(const [label,quote,expected] of [
  ['same price on old version',{revision:1,pence:125000},'Hold for office review'],
  ['altered amount',{revision:2,pence:110000},'Hold for office review'],
  ['matching version and price',current,'Ready to book']]){
  test(label,()=>assert.equal(review(current,quote),expected));
}
