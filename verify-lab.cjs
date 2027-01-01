// 从浏览器读取 11 个用例的逐步状态。预期表独立于 lab.js，不调用页面的判定函数。
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const { createHash } = require('node:crypto')
const { pathToFileURL } = require('node:url')
const policies = ['all','key','id']

// 每行的三个响应编号，依次对应收到即写、按名称过滤、按编号过滤的最终快照。
const expected = {
  甲: {'1':'111'},
  甲乙: {'12':'222', '21':'122'},
  甲甲: {'12':'222', '21':'112'},
  甲乙甲: {'123':'333', '132':'233', '213':'333', '231':'113', '312':'213', '321':'113'}
}

async function collect(page) {
  const rows = []
  for (const [query, orders] of Object.entries(expected)) {
    await page.selectOption('#query',query)
    const available = await page.locator('#order option').evaluateAll(xs => xs.map(x => x.value))
    assert.deepEqual(available.sort(),Object.keys(orders))
    const target = query.at(-1) + '#' + query.length
    for (const [order, ends] of Object.entries(orders)) {
      await page.selectOption('#order',order)
      assert.equal(await page.textContent('#expected'),target)
      const steps = []
      for (let i=0;i<order.length;i++) {
        await page.click('#step')
        assert.equal(await page.getAttribute('#progress','data-step'),String(i+1))
        const state = await page.locator('#views tbody tr').evaluateAll(trs =>
          trs.map(tr => [...tr.cells].slice(1).map(td => td.textContent)))
        if (i<order.length-1)
          for (const cells of state) assert.deepEqual(cells.slice(-2),['待判定','待判定'])
        steps.push(state.map(cells => cells[1]))
        if (i===order.length-1) {
          for (const [j,policy] of policies.entries()) {
            const id = ends[j]
            const actual = query[Number(id)-1] + '#' + id
            const nameOK = actual[0] === target[0]
            const versionOK = actual === target
            assert.deepEqual(state[j].slice(1),[actual, nameOK?'通过':'失败', versionOK?'通过':'失败'])
            rows.push({query, order, policy, target, steps:steps.map(x => x[j]), actual, nameOK, versionOK})
          }
        }
      }
    }
  }
  return rows
}

async function main() {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH,headless:true})
  try {
    const page = await browser.newPage({offline:true,viewport:{width:1080,height:1000}})
    const errors = []
    page.on('pageerror',error=>errors.push(error.message))
    page.on('console',m=>{if (m.type()==='error') errors.push(m.text())})
    page.setDefaultTimeout(4000)
    await page.goto(pathToFileURL(join(__dirname,'lab.html')).href)
    assert.deepEqual(errors,[])
    const rows = await collect(page)
    assert.equal(rows.length,33)
    const summary = {}
    for (const policy of policies) {
      const cases = rows.filter(row=>row.policy===policy)
      const nameOK = cases.filter(row=>row.nameOK).length
      const versionOK = cases.filter(row=>row.versionOK).length
      const missed = cases.filter(row=>row.nameOK && !row.versionOK).length
      const pairs = cases.filter(r=>r.order!==[...r.order].sort().join(''))
      const changed = pairs.filter(r=>r.actual!==cases.find(x=>x.query===r.query).actual).length
      summary[policy] = {nameOK,versionOK,missed,pairs:pairs.length,changed}
      assert.deepEqual(await page.locator('#summary-'+policy+' td').allTextContents(),
        [nameOK+' / 11',versionOK+' / 11',missed+' 例'])
    }
    await page.click('summary')
    assert.equal(await page.locator('#regression tbody tr').count(),11)
    await page.locator('[data-case="甲甲:21"] button').click()
    await page.click('#finish')
    assert.equal(await page.textContent('#data-key'),'甲#1')
    assert.equal(await page.textContent('#data-id'),'甲#2')
    await page.click('#reset')
    assert.equal(await page.textContent('#data-key'),'等待中')
    await page.click('summary')
    await page.selectOption('#query','甲乙甲')
    await page.selectOption('#order','321')
    await page.click('#finish')
    if (process.argv[2]) await page.screenshot({path:process.argv[2],fullPage:true})
    for (const width of [320,390,768,1080]) {
      await page.setViewportSize({width,height:900})
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
    }
    assert.deepEqual(errors,[])
    const sha256 = Object.fromEntries(['lab.html','lab.js'].map(f=>
      [f,createHash('sha256').update(readFileSync(join(__dirname,f))).digest('hex')]))
    const result = {utc:new Date().toISOString(),node:process.version,playwright:require('playwright/package.json').version,
      chromium:browser.version(),sha256,summary,rows}
    process.stdout.write(JSON.stringify(result,null,2)+'\n')
  } finally { await browser.close() }
}
main().catch(err => {console.error(err);process.exitCode=1})
