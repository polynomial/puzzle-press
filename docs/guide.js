'use strict'
async function setup() {
  const data = await fetch('steps.json')
  if (!data.ok) return
  const { moves, order } = await data.json()
  const get = id => document.getElementById(id)
  get('order').textContent = order
  let index = 0
  function show(i) {
    index = Math.min(moves.length, Math.max(0, i))
    get('move').textContent = index ? index + '/' + moves.length + ' · ' + moves[index - 1] : 'Start'
    get('board').src = 'art/slide-' + index + '.svg'
    get('board').alt = index ? 'After move ' + index + ', ' + moves[index - 1] : 'Starting board'
    get('back').disabled = index === 0
    get('next').disabled = index === moves.length
  }
  get('back').onclick = () => show(index - 1)
  get('next').onclick = () => show(index + 1)
  show(0)
  document.querySelector('.controls').hidden = false
}
// The Markdown solution link stays usable offline when the step data is missing.
setup().catch(() => {})
