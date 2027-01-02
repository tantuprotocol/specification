// SPDX-License-Identifier: Apache-2.0
// Independent finite implementation. Only input records arrive on stdin.
import {createInterface} from 'node:readline'

const hold = 'HOLD'
const key = JSON.stringify
const all = (xs, n, f) => Array.isArray(xs) && xs.length === n && xs.every(f)
const code = x => Number.isInteger(x) && x >= 0 && x < 65536
const exact = (obj, names) => obj && Object.getPrototypeOf(obj) === Object.prototype &&
  Object.keys(obj).sort().join(' ') === names && Object.keys(obj).length === names.split(' ').length

function valid(m) {
  if (!exact(m, 'allow columns goal known order profile rows')) return false
  const {rows, goal, columns, known, allow} = m
  if (m.profile !== 'tantu/2026-12-30' || typeof m.order !== 'string' ||
      [...m.order].sort().join('') !== 'CKM') return false
  if (!Array.isArray(rows) || !Array.isArray(rows[0])) return false
  const n = rows.length, k = rows[0].length
  if (n > 1024 || k < 1 || k > 16 || !(goal === 'future' || code(goal) && goal < k)) return false
  if (!rows.every(r => all(r, k, cell => all(cell, 3, code) && cell[0] < n))) return false
  if (!all(known, n, code) || !all(allow, n, code) || !Array.isArray(columns)) return false
  return columns.length <= 12 && columns.every(c => exact(c, 'cost kind values') &&
    all(c.values, n, code) && ['C','M','K'].includes(c.kind) && code(c.cost) &&
    (c.kind === 'K' ? c.cost > 0 : c.cost === 0))
}

function ranks(items) {
  const dictionary = new Map()
  return items.map(value => {
    const k = key(value)
    if (!dictionary.has(k)) dictionary.set(k, dictionary.size)
    return dictionary.get(k)
  })
}

function quotient(rows) {
  let last = rows.map(() => 0)
  for (;;) {
    const next = ranks(rows.map(r => r.map(([s, e, y]) => [e, y, last[s]])))
    if (next.every((x, i) => x === last[i])) return next
    last = next
  }
}

function determines(keys, values) {
  const index = new Map()
  for (const [i, x] of keys.entries()) {
    const k = key(x), y = key(values[i])
    if (index.has(k) && index.get(k) !== y) return false
    index.set(k, y)
  }
  return true
}

function compile(m) {
  const {rows, goal, known, columns, allow, order} = m
  const target = goal === 'future' ? quotient(rows) : rows.map(r => r[goal].slice(1))
  if (![known, target, ...columns.map(c => c.values)].every(x => determines(allow, x))) return null
  const priorities = [...order].map(k => 'CMK'.indexOf(k) + 1)
  let frontier = [], best
  function less(a, b) {
    for (const i of [...priorities, 0]) if (a[i] !== b[i]) return a[i] < b[i]
    return false
  }
  // Earlier masks win cost ties. Prune strictly dominated entries as we go.
  const le = (a, b) => a[1] <= b[1] && a[2] <= b[2] && a[3] <= b[3]
  const select = mask => columns.filter((_, i) => mask & (1 << i))
  const tuples = cs => rows.map((_, i) => cs.map(c => c.values[i]))
  const width = t => Math.ceil(Math.log2(new Set(t.map(key)).size))
  for (let mask = 0; mask < 2 ** columns.length; mask++) {
    const cs = select(mask)
    if (!determines(tuples(cs).map((v, i) => [known[i], ...v]), target)) continue
    const price = [mask, width(tuples(cs.filter(c => c.kind === 'C'))),
      width(tuples(cs.filter(c => c.kind === 'M'))), cs.reduce((a, c) => a + c.cost, 0)]
    if (frontier.some(other => le(other, price))) continue
    frontier = frontier.filter(other => !le(price, other))
    frontier.push(price)
    if (!best || less(price, best)) best = price
  }
  if (!best) return null
  const [mask, c, mWidth] = best, selected = select(mask)
  const data = k => tuples(selected.filter(col => col.kind === k))
  const symbols = (k, w) => ranks(data(k)).map(x => w ? x.toString(2).padStart(w, '0') : null)
  const sender = symbols('C', c), memory = symbols('M', mWidth), local = data('K')
  const words = known.map((k, i) => [k, sender[i], memory[i], local[i]])
  return {mask, frontier, target, words}
}

function group(q) {
  const {rows} = q.model
  const {starts, safe, actions} = q
  if (!starts.length || !actions.length || actions.length > 6 ||
      new Set(actions).size !== actions.length || !actions.every(a => code(a) && a < rows[0].length) ||
      ![...safe, ...starts].every(s => code(s) && s < rows.length)) return hold
  const blocks = quotient(rows), allowed = new Set(safe)
  for (const start of starts) {
    // Keep every concrete representative. Safety is not necessarily block-invariant.
    const reached = new Map(), seen = new Set(), todo = [[start, 0]]
    while (todo.length) {
      const [s, done] = todo.pop()
      const pair = key([s, done])
      if (seen.has(pair)) continue
      seen.add(pair)
      if (!allowed.has(s) || (reached.has(done) && reached.get(done) !== blocks[s])) return hold
      reached.set(done, blocks[s])
      for (const [i, action] of actions.entries()) {
        if (done & (1 << i)) continue
        const [next, e, y] = rows[s][action]
        const [, e0, y0] = rows[start][action]
        if (e !== e0 || y !== y0) return hold
        todo.push([next, done | (1 << i)])
      }
    }
  }
  return 'PASS'
}

function run(q) {
  if (!all(q.checks, 4, v => v === true)) return hold
  if (q.op === 'batch') {
    const answers = [], evaluated = []
    for (const batch of q.batches) {
      const complete = new Map()
      for (const [id, independent, evidence, fresh] of batch) {
        if (!independent && complete.has(id)) {
          answers.push(complete.get(id))
          continue
        }
        if (independent || ['fresh','miss'].includes(evidence)) evaluated.push(id)
        else if (evidence !== 'hit') return hold
        if (fresh === null) return hold
        if (!independent) complete.set(id, fresh)
        answers.push(fresh)
      }
    }
    return {answers, evaluated}
  }
  if (!valid(q.model)) return hold
  if (q.op === 'group') return group(q)
  const plan = compile(q.model)
  if (!plan) return hold
  if (q.op === 'plan') return plan
  if (q.op !== 'decode') return hold
  const possible = plan.words.findIndex(word => key(word) === key(q.word))
  return possible < 0 ? hold : plan.target[possible]
}

for await (const line of createInterface({input: process.stdin, crlfDelay: Infinity})) {
  const q = JSON.parse(line)
  process.stdout.write(key({id: q.id, result: run(q)}) + '\n')
}
