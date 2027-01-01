const test = require('node:test')
const assert = require('node:assert/strict')
const lab = require('../lab.js')

// 单独指定查询和期望值，不读取被测逻辑返回的 expected 来构造断言。
const contract = {
  甲:   ['甲#1', ['1']],
  甲乙: ['乙#2', ['12','21']],
  甲甲: ['甲#2', ['12','21']],
  甲乙甲: ['甲#3', ['123','132','213','231','312','321']]
}

test('四类查询内，每种到达顺序恰好出现一次', () => {
  const wanted = Object.entries(contract).flatMap(([query,[,orders]]) =>
    orders.map(order => query + ':' + order))
  assert.deepEqual(lab.cases.map(c => c.query + ':' + c.order).sort(), wanted.sort())
  assert.deepEqual(lab.strategies, ['all','key','id'])
  assert.throws(() => lab.run('甲乙','11','id'), RangeError)
  assert.throws(() => lab.run('甲乙','12','other'), RangeError)
})

test('最小反例：两次查甲时，名称相同但快照不同', () => {
  const result = lab.run('甲甲','21','key')
  assert.deepEqual(result.states, ['甲#2','甲#1'])
  assert.equal(result.keyOK, true)
  assert.equal(result.versionOK, false)
  assert.deepEqual(lab.run('甲甲','21','id').states, ['甲#2','甲#2'])
})

test('回归：切回甲与原有甲乙查询都受保护', () => {
  assert.deepEqual(lab.run('甲乙甲','321','key').states, ['甲#3','甲#3','甲#1'])
  assert.deepEqual(lab.run('甲乙甲','321','id').states, ['甲#3','甲#3','甲#3'])
  assert.deepEqual(lab.run('甲乙','21','id').states, ['乙#2','乙#2'])
  assert.deepEqual(lab.run('甲乙','12','id').states, ['', '乙#2'])
})

test('绝对断言与变形关系分别计算，同一批运行不重复计数', () => {
  const expectedFailures = {
    all:['甲乙:21','甲甲:21','甲乙甲:132','甲乙甲:231','甲乙甲:312','甲乙甲:321'],
    key:['甲甲:21','甲乙甲:231','甲乙甲:312','甲乙甲:321'],
    id:[]
  }
  for (const policy of lab.strategies) {
    let wrongName = 0, pairs = 0
    const wrongVersion = [], different = []
    for (const [query,[expected,orders]] of Object.entries(contract)) {
      let source
      for (const order of orders) {
        const r = lab.run(query,order,policy)
        const actual = r.states.at(-1)
        const sample = query + ':' + order
        assert.equal(r.states.length, query.length)
        assert.equal(r.expected, expected)
        assert.equal(r.versionOK, actual === expected)
        assert.equal(r.keyOK, actual[0] === expected[0])
        if (actual[0] !== expected[0]) wrongName++
        if (actual !== expected) wrongVersion.push(sample)
        if (order === orders[0]) source = actual
        else {
          pairs++
          if (source !== actual) different.push(sample)
        }
      }
    }
    assert.equal(pairs, 7)
    assert.equal(wrongName, policy === 'all' ? 3 : 0)
    assert.deepEqual(wrongVersion, expectedFailures[policy])
    assert.deepEqual(different, expectedFailures[policy])
  }
})
