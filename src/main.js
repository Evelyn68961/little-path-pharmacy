import './main.css'

/* ============================================================
   Active nav link — mark the link matching the current URL so the
   gold underline shows. Article pages count as "健康小角落".
   ============================================================ */
const currentPath = window.location.pathname
const isArticle = currentPath.startsWith('/articles/')
document.querySelectorAll('#nav a[href]').forEach((a) => {
  const href = a.getAttribute('href')
  const matches = href === currentPath || (isArticle && href === '/corner.html')
  if (matches && a.classList.contains('link-u')) {
    a.classList.add('nav-active')
    a.setAttribute('aria-current', 'page')
  }
})

/* ============================================================
   Mobile menu — open/close + dismissal paths.
   - Escape key
   - Click on a link inside the menu
   - Click anywhere outside the menu (and not on the hamburger itself)
   - Resize past the lg breakpoint (CSS hides the menu; we also unlock scroll)
   Locks body scroll while open so the page underneath doesn't move.
   ============================================================ */
const hamburger = document.getElementById('hamburger')
const mobileMenu = document.getElementById('mobileMenu')

if (hamburger && mobileMenu) {
  const isOpen = () => mobileMenu.classList.contains('open')

  const openMenu = () => {
    mobileMenu.classList.add('open')
    hamburger.setAttribute('aria-expanded', 'true')
    document.body.style.overflow = 'hidden'
  }

  const closeMenu = () => {
    mobileMenu.classList.remove('open')
    hamburger.setAttribute('aria-expanded', 'false')
    document.body.style.overflow = ''
  }

  hamburger.addEventListener('click', () => {
    isOpen() ? closeMenu() : openMenu()
  })

  mobileMenu.querySelectorAll('a').forEach((a) => {
    a.addEventListener('click', closeMenu)
  })

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && isOpen()) closeMenu()
  })

  document.addEventListener('click', (e) => {
    if (!isOpen()) return
    if (mobileMenu.contains(e.target) || hamburger.contains(e.target)) return
    closeMenu()
  })

  // The lg breakpoint matches Tailwind's `lg:` (1024px). When the viewport
  // crosses it, CSS hides the mobile menu — but we still need to unlock body
  // scroll if it was open.
  const lgQuery = window.matchMedia('(min-width: 1024px)')
  lgQuery.addEventListener('change', (e) => {
    if (e.matches && isOpen()) closeMenu()
  })
}

/* ============================================================
   Scroll-reveal — add .in to .reveal elements as they enter viewport.
   IntersectionObserver is ~O(1) per element and MUCH cheaper than
   scroll-event listeners. Unobserve after firing so it only runs once.
   ============================================================ */
const revealEls = document.querySelectorAll('.reveal')

if ('IntersectionObserver' in window && revealEls.length) {
  const io = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add('in')
          io.unobserve(entry.target)
        }
      }
    },
    {
      threshold: 0.15,
      rootMargin: '0px 0px -60px 0px',
    }
  )
  revealEls.forEach((el) => io.observe(el))
} else {
  // Fallback for very old browsers — just show everything
  revealEls.forEach((el) => el.classList.add('in'))
}

/* ============================================================
   Category filter — corner.html article grid. Clicking a pill
   shows only the cards whose data-cat matches ("all" shows every
   card). The class strings below reuse classes already present in
   the markup, so Tailwind keeps them in the build.
   ============================================================ */
const catPills = document.querySelectorAll('.cat-pill')
const filterCards = document.querySelectorAll('.article-card[data-cat]')

if (catPills.length && filterCards.length) {
  const ACTIVE = 'cat-pill bg-honey/40 text-ink px-4 py-1.5 rounded-full text-sm cursor-pointer'
  const IDLE = 'cat-pill bg-cream border border-ink/10 text-stone px-4 py-1.5 rounded-full text-sm hover:bg-bone cursor-pointer'

  // Featured panel — one representative article per category. "all" shows
  // the monthly pick. `img` is the .art-* class from main.css.
  const IMG_CLASS = 'article-img-wrap aspect-[4/3] w-full rounded-sm overflow-hidden'
  const FEATURED = {
    all: {
      label: '本月精選', img: 'art-timing', cat: '用藥安全', read: 3,
      title: '飯前吃？飯後吃？那到底什麼時候吃？',
      excerpt: '藥袋上的時機說明，常常讓人看得一頭霧水。「飯前」、「空腹」、「睡前」這些詞背後其實有具體的時間定義，吃錯時間不只效果打折，有時候還會傷胃。我們用一張圖表，把最常見的三種時機講清楚。',
      href: '/articles/timing.html',
    },
    用藥安全: {
      label: '精選', img: 'art-timing', cat: '用藥安全', read: 3,
      title: '飯前吃？飯後吃？那到底什麼時候吃？',
      excerpt: '藥袋上的時機說明，常常讓人看得一頭霧水。「飯前」、「空腹」、「睡前」這些詞背後其實有具體的時間定義，吃錯時間不只效果打折，有時候還會傷胃。我們用一張圖表，把最常見的三種時機講清楚。',
      href: '/articles/timing.html',
    },
    季節保健: {
      label: '精選', img: 'art-winter-bp', cat: '季節保健', read: 4,
      title: '冬天早晨量血壓，為什麼特別高？',
      excerpt: '氣溫變化對血壓的影響比想像中更大。給高血壓朋友一份冬季自我照護清單，也給家人一份觀察指南。',
      href: '/articles/winter-blood-pressure.html',
    },
    老年照護: {
      label: '精選', img: 'art-elderly', cat: '老年照護', read: 5,
      title: '家裡長輩的藥，該怎麼整理才安心？',
      excerpt: '分裝盒、標籤、拍照留底 — 三個小方法，幫您把阿公阿嬤的用藥變得清楚又安全。',
      href: '/articles/elderly-meds.html',
    },
    母嬰用藥: {
      label: '精選', img: 'art-baby', cat: '母嬰用藥', read: 4,
      title: '寶寶發燒，退燒藥要不要吃？',
      excerpt: '不是發燒就要退燒。給新手爸媽的判斷流程：什麼時候用退燒貼、什麼時候吃藥、什麼時候掛急診。',
      href: '/articles/baby-fever.html',
    },
  }

  const featImg = document.getElementById('feat-img')
  const featEyebrow = document.getElementById('feat-eyebrow')
  const featTitle = document.getElementById('feat-title')
  const featExcerpt = document.getElementById('feat-excerpt')
  const featLink = document.getElementById('feat-link')

  const setFeatured = (cat) => {
    const a = FEATURED[cat] || FEATURED.all
    if (!featImg) return
    featImg.className = `${a.img} ${IMG_CLASS}`
    featEyebrow.textContent = `${a.label} · ${a.cat} · ${a.read} min read`
    featTitle.textContent = a.title
    featExcerpt.textContent = a.excerpt
    featLink.href = a.href
  }

  catPills.forEach((pill) => {
    pill.addEventListener('click', () => {
      const cat = pill.dataset.cat
      catPills.forEach((p) => { p.className = p === pill ? ACTIVE : IDLE })
      filterCards.forEach((card) => {
        const show = cat === 'all' || card.dataset.cat === cat
        card.style.display = show ? '' : 'none'
      })
      setFeatured(cat)
    })
  })
}
