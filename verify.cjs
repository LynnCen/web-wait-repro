// 安装 Node.js 与 Playwright 及其 Chromium 后运行
// node verify.cjs demo.html > current.json
// 可用 CHROMIUM_PATH 指定已安装的 Chromium 浏览器。
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const { readFileSync } = require('node:fs')
const { createHash } = require('node:crypto')
const { pathToFileURL } = require('node:url')
const html = process.argv[2] || 'demo.html'
// 预先写出各顺序下的处理结果。null 表示本步没有向数据节点写入。
const expectedWrites = {
  normal甲乙:[null,'乙'], normal乙甲:['乙',null],
  bug甲乙:['甲','乙'], bug乙甲:['乙','甲']
}

async function probe(browser, mode, order) {
  const page = await browser.newPage({ offline:true })
  page.setDefaultTimeout(5000)
  const errors = []
  page.on('pageerror', error => errors.push(String(error)))
  await page.goto(pathToFileURL(html).href)
  await page.selectOption('#mode',mode)
  await page.selectOption('#order',order)

  // 从页面之外新增一组只读观察。只看选中项、数据、旧值标记，不读取页面内部变量。
  const observer = await page.evaluateHandle(() => {
    const read = id => document.getElementById(id).textContent
    const snapshot = () => ({ selected:read('selected'), data:read('data'), marker:read('stale') })
    const changes = []
    new MutationObserver(records => {
      for (const record of records) for (const node of record.addedNodes) {
        const entry = { added:node.textContent, onDelivery:snapshot() }
        changes.push(entry)
        requestAnimationFrame(() => { entry.nextFrame = snapshot() })
      }
    }).observe(document.getElementById('data'), {childList:true})
    return { snapshot, changes }
  })
  const samples = [await observer.evaluate(o => o.snapshot())]
  assert.deepEqual(samples[0],{ selected:'乙',data:'等待中',marker:'' })
  const expected = expectedWrites[mode+order]
  const labels = []
  for (const [i,key] of [...order].entries()) {
    await page.getByRole('button',{name:'放行'+key+'响应',exact:true}).click()
    await page.getByText('已处理 '+(i+1)+' / 2',{exact:true}).waitFor()
    await page.locator('#reset:enabled').waitFor()
    samples.push(await observer.evaluate(o => o.snapshot()))
    // 标记只作步末展示一致性检查。业务判据不使用标记，也不要求中间每一帧更新标记。
    const data = expected[i] ?? samples[i].data
    assert.deepEqual(samples.at(-1),{ selected:'乙',data,marker:data==='甲'?'旧值':'' },mode+order+' 步末状态 '+(i+1))
    const actual = await observer.evaluate(o => o.changes.map(c => c.added))
    assert.deepEqual(actual,expected.slice(0,i+1).filter(Boolean),mode+order+' 累计写入 '+(i+1))
    labels.push(await page.locator('#first,#both').allTextContents())
  }
  const writes = await observer.evaluate(o => o.changes)
  if (mode === 'bug' && order === '甲乙')
    assert.deepEqual(writes.map(w => w.onDelivery.marker),['','旧值'],'旧值标记应在步末才更新')
  await page.close()

  // 只依据事先规定的最后一次查询及外部读取计算合规性。页面的判定标签只用于对照。
  const target = '乙'
  const conforms = s => s.selected === target && s.data === target
  const firstStep = samples.findIndex(s => s.data === target)
  const first = firstStep < 0 ? null : conforms(samples[firstStep])
  const end = conforms(samples.at(-1))
  const both = first === null ? null : first && end
  const label = v => v === null ? '待检查' : v ? '通过' : '失败'
  assert.deepEqual(errors,[])
  assert.deepEqual(labels[0],[label(firstStep === 1 ? first : null),'待检查'])
  assert.deepEqual(labels[1],[label(first),label(both)])
  return { mode,order,samples,writes,firstStep,first,end,both,labels }
}

// 从单步实测记录推导四格显示，再检查批量运行、重放与重置。额外检查不改变导出的记录结构。
async function checkControls(browser, cases) {
  const page = await browser.newPage({offline:true})
  page.setDefaultTimeout(6000)
  const errors = []
  page.on('pageerror', error => errors.push(String(error)))
  page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()) })
  await page.goto(pathToFileURL(html).href)
  const matrix = page.locator('.matrix button')
  const expected = cases.map(c => [...c.labels.at(-1),'最终为' + c.samples.at(-1).data].join(' · '))
  const ready = () => page.locator('#reset:enabled').waitFor()
  await page.click('#verify')
  await ready()
  assert.deepEqual(await matrix.allTextContents(),expected,'批量核验与单步结果不同')
  // 在进度变化时同步记录控件状态，避免依赖重放动画的时长。
  const locks = await page.evaluateHandle(() => {
    const states = []
    new MutationObserver(() => {
      if (document.getElementById('progress').textContent === '已处理 1 / 2')
        states.push(document.querySelectorAll('button:enabled,select:enabled').length)
    }).observe(document.getElementById('progress'),{childList:true})
    return states
  })
  await page.click('#replay')
  await ready()
  assert.deepEqual(await locks.jsonValue(),[0],'重放中途提前解锁')
  assert.deepEqual(await page.locator('#first,#both').allTextContents(),cases.at(-1).labels.at(-1))
  await matrix.first().click()
  await ready()
  assert.equal(await page.locator('#step').isEnabled(),true)
  await page.click('#step')
  await ready()
  await page.click('#reset')
  await ready()
  assert.deepEqual(await matrix.allTextContents(),Array(4).fill('待核验'))
  assert.deepEqual(await page.locator('#data,#first,#both').allTextContents(),['等待中','待检查','待检查'])
  await page.close()
  assert.deepEqual(errors,[])
}
;(async () => {
  const browser = await chromium.launch({ headless:true, executablePath:process.env.CHROMIUM_PATH })
  try {
    const result = {
      utc:new Date().toISOString(), platform:process.platform+' '+process.arch, node:process.version,
      playwright:require('playwright/package.json').version, chromium:browser.version(),
      sha256:createHash('sha256').update(readFileSync(html)).digest('hex'), cases:[]
    }
    for (const mode of ['normal','bug']) for (const order of ['甲乙','乙甲'])
      result.cases.push(await probe(browser,mode,order))
    await checkControls(browser,result.cases)
    process.stdout.write(JSON.stringify(result,null,2) + '\n')
  } finally { await browser.close() }
})().catch(e => { console.error(e); process.exitCode=1 })
