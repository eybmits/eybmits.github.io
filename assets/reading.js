(() => {
  // A different closed curve each day, shared by every page the reader visits.
  const path = document.querySelector('.endnote path')
  const day = Math.floor(Date.now() / 86400000)
  const petals = [11, 13, 14, 16, 17, 19, 20][day % 7]
  const coordinates = []
  for (let i = 0; i <= 720; i++) {
    const t = i * Math.PI / 360
    const x = 24 * Math.cos(3 * t) + 13 * Math.cos((3 - petals) * t)
    const y = 24 * Math.sin(3 * t) + 13 * Math.sin((3 - petals) * t)
    coordinates.push(x.toFixed(2) + ',' + y.toFixed(2))
  }
  path.setAttribute('d', 'M' + coordinates.join(' ') + 'Z')

  // End the indicator at the end of the essay, before recommendations.
  const bar = document.querySelector('.reading-progress')
  if (!bar) return
  const prose = document.querySelector('.post .prose')
  function update() {
    const distance = prose.getBoundingClientRect().bottom + scrollY - innerHeight
    const fraction = distance > 0 ? Math.min(1, Math.max(0, scrollY / distance)) : 0
    bar.style.transform = 'scaleX(' + fraction + ')'
  }
  let pending = false
  function schedule() {
    if (pending) return
    pending = true
    requestAnimationFrame(() => { pending = false; update() })
  }
  addEventListener('scroll', schedule, {passive: true})
  addEventListener('resize', schedule)
  addEventListener('pageshow', schedule)
  if ('ResizeObserver' in window) new ResizeObserver(schedule).observe(prose)
  update()
})()
