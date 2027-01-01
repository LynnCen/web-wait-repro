// 对同一批已经发出的请求，枚举每个回调恰好处理一次的顺序。
// 编号同时标识受控数据快照，和响应的到达先后无关。
;(function (root) {
  'use strict'

  const policies = {
    all: () => true,
    key: (response, latest) => response.key === latest.key,
    id: (response, latest) => response.id === latest.id
  }

  function permutations(ids) {
    if (!ids.length) return ['']
    return ids.flatMap(id =>
      permutations(ids.filter(other => other !== id)).map(rest => id + rest)
    )
  }

  const queries = ['甲', '甲乙', '甲甲', '甲乙甲']
  const cases = queries.flatMap(query =>
    permutations(Array.from(query, (_, i) => String(i + 1))).map(order => ({ query, order }))
  )

  function run(query, order, strategy) {
    if (!Object.hasOwn(policies, strategy)) throw new RangeError('未知的响应处理策略')
    if (!cases.some(c => c.query === query && c.order === order))
      throw new RangeError('查询序列或响应顺序不在实验范围内')

    const requests = Array.from(query, (key, i) => ({ key, id: i + 1 }))
    const latest = requests.at(-1)
    const display = item => item ? item.key + '#' + item.id : ''
    let shown
    const states = Array.from(order, id => {
      const response = requests[Number(id) - 1]
      if (policies[strategy](response, latest)) shown = response
      return display(shown)
    })
    return {
      expected: display(latest), states,
      keyOK: shown.key === latest.key,
      versionOK: display(shown) === display(latest)
    }
  }

  const lab = { cases, strategies: Object.keys(policies), run }
  if (typeof module !== 'undefined' && module.exports) module.exports = lab
  else root.WaitLab = lab
})(globalThis)
