(() => {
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
