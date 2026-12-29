(() => {
  // Clear temporary names before a page can be reused from the back/forward cache.
  function nameForTransition(element, name, transition) {
    element.style.viewTransitionName = name
    transition.finished.finally(() => element.style.removeProperty('view-transition-name'))
  }

  let source
  if (location.pathname === '/') {
    document.addEventListener('click', event => {
      source = event.target.closest('.home .label a, .home .more')
    })
  }
  addEventListener('pageswap', ({viewTransition, activation}) => {
    const link = source
    source = null
    if (!viewTransition) return
    // A scrolled-away header should fade in with the next page, not cover the old one.
    if (scrollY > 0) nameForTransition(document.querySelector('.topnav'), 'none', viewTransition)
    if (!link || link.href !== activation?.entry.url) return
    const title = link.closest('.row').querySelector('.label a span')
    const box = title.getBoundingClientRect()
    if (box.top >= 0 && box.bottom <= innerHeight) nameForTransition(title, 'section-title', viewTransition)
  })
  addEventListener('pagereveal', ({viewTransition}) => {
    const from = window.navigation?.activation?.from?.url
    if (!viewTransition || !from || new URL(from).pathname !== '/') return
    const title = document.querySelector('.hero h1, .post h1')
    if (title) nameForTransition(title, 'section-title', viewTransition)
  })
})()
