import {chromium} from 'playwright-core';
import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';

const browser = await chromium.launch({channel:'chrome'});
const base = process.argv[2] || 'https://fixture.invalid/';
try {
  for (const width of [320,390,1280]) {
    const page = await browser.newPage({viewport:{width,height:800},hasTouch:width<500});
    const failures = [];
    page.on('pageerror', error => failures.push(error.message));
    page.setDefaultTimeout(5000);
    if (!process.argv[2]) {
      await page.route('**/*', async route => {
        const url = new URL(route.request().url());
        const file = url.pathname.slice(1) || 'index.html';
        const mime = {html:'text/html',css:'text/css',mjs:'text/javascript'}[file.split('.').pop()];
        if (url.origin !== 'https://fixture.invalid' || !/^[a-z.-]+$/.test(file) || !mime) return route.abort();
        await route.fulfill({body:await readFile(file),contentType:mime});
      });
    }
    const fits = async () => assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth), page.url());
    async function choose(name) {
      const control = page.getByRole('button',{name,exact:true});
      if (width<500) await control.tap();
      else await control.press('Enter');
      await fits();
    }
    await page.goto(base);
    for (const early of [false,true]) {
      if (early) await choose('Accept v1');
      await choose('Office');
      assert.match(await page.innerText('#guide'), /Add the stairwell/);
      await choose('Issue v2 · add stairwell');
      await choose('Customer');
      if (!early) await choose('Accept v1');
      assert.match(await page.innerText('#aside'), /Hold for office review/);
      assert.match(await page.innerText('#guide'), /latest quote/i);
      await choose('Open latest quote');
      await choose('Accept v2');
      assert.match(await page.innerText('#aside'), /Ready to book/);
      await choose('Office');
      assert.match(await page.innerText('#guide'), /Ready to book/);
      await choose('Reset demo');
      assert.match(await page.innerText('#aside'), /Awaiting acceptance/);
    }
    const links = await page.locator('.examples a').evaluateAll(nodes=>nodes.map(n=>n.href));
    assert.equal(new Set(links).size,4);
    for (const url of links) {
      await page.goto(url);
      assert.ok(await page.locator('meta[name=viewport]').count());
      assert.equal(page.url(),url);
      await fits();
      if (url.endsWith('release-evidence.html')) {
        assert.equal(await page.locator('section code').count(),3);
        continue;
      }
      const rows = await page.locator('details').all();
      assert.ok(rows.length>=2);
      for (const row of rows) {
        await row.locator('summary').press('Enter');
        assert.ok(await row.locator('p').isVisible());
        await fits();
      }
      assert.equal(await page.locator('a[href*="/actions/runs/"]').count(),1);
    }
    assert.deepEqual(failures,[]);
    console.log(width, 'PASS · hold, release, reset and four evidence pages');
    await page.close();
  }
} finally {
  await browser.close();
}
