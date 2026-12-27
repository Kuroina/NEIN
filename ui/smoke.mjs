// Run with the verified Lemo runtime. Never expose the session URL in CI logs.
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { resolve, join } from "node:path";
import { once } from "node:events";
import { createInterface } from "node:readline";
import assert from "node:assert/strict";

const [python, app, runtime, browserPath, screenshots] = process.argv.slice(2);
const {chromium} = createRequire(import.meta.url)(resolve(runtime,"lemo/node_modules/playwright-core"));
const child = spawn(python, ["-I","-B",app,"--playground","--discover","examples","--no-browser"],
                    {stdio:["ignore","pipe","inherit"]});
let browser;
try {
  const lines = createInterface({input:child.stdout});
  const [line] = await once(lines, "line", {signal:AbortSignal.timeout(15000)});
  const url = line.match(/http:\/\/127\.0\.0\.1:\d+\/#[\w-]+/)[0];
  browser = await chromium.launch({executablePath:browserPath});
  for(const width of [1440,1024,768,390,320]){
    const page = await browser.newPage({viewport:{width,height:900}});
    page.setDefaultTimeout(6000);
    const errors=[];
    page.on("pageerror",e=>errors.push(e.message));
    page.on("request",r=>{if(!r.url().startsWith(new URL(url).origin))errors.push("external request")});
    await page.goto(url);
    const click = selector=>page.locator(selector).click();
    const visible = selector=>page.locator(selector).first().waitFor();
    async function check(view){
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
      if(screenshots){
        await page.evaluate(()=>window.scrollTo(0,0));
        await page.screenshot({path:join(screenshots,view+width+".png"),fullPage:true,animations:"disabled"});
      }
    }
    await visible(".node:nth-of-type(3)");
    await check("play");
    await click(".node:nth-of-type(2)");
    assert.match(await page.innerText("#inspector"),/defensive-code-review/);
    await click("#raw");
    assert.equal(JSON.parse(await page.innerText("#json")).executed,false);
    await click("#graph");
    await click("#examples button:nth-child(3)");
    await click(".message button:first-of-type");
    await visible(".node");
    assert.match(await page.innerText("#inspector"),/pyzotero-local/);
    await click("#examples button:nth-child(4)");
    await visible(".node:nth-of-type(3)");
    assert.match(await page.innerText("#nodes"),/required/);
    const [file]=await Promise.all([page.waitForEvent("download"),click("#download")]);
    assert.equal(file.suggestedFilename(),"nein-plan.json");
    await click('[data-page="registry"]');
    await check("registry");
    await page.fill("#search","release-brief");
    await page.selectOption("#source","Local");
    await click(".skill");
    assert.match(await page.innerText("#meta"),/5 tests passed/);
    await click("#use");
    await visible(".node:nth-of-type(2)");
    await click('[data-page="bench"]');
    assert.equal(await page.locator(".case").count(),40);
    await page.selectOption("#outcome","Missed");
    assert.equal(await page.locator(".case").count(),18);
    await check("bench");
    await click(".case:first-child button");
    await visible(".message");
    assert.equal(await page.getAttribute("#single","aria-pressed"),"true");
    await click("#raw");
    assert.equal(JSON.parse(await page.innerText("#json")).decision.skill,null);
    await click("#graph");
    await click("#clear");
    assert(await page.isDisabled("#download"));
    assert.deepEqual(errors,[]);
    console.log("PASS playground, registry, graph and benchmark at width",width);
    await page.close();
  }
} catch(error) {
  console.error(String(error.stack).replace(/#[\w-]{32,}/g,"#redacted"));
  process.exitCode=1;
} finally {
  child.kill();
  await browser?.close();
}
