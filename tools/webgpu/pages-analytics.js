// Only embedded in the public Pages entry, never in the offline or LAN builds.
;(() => {
    'use strict'
    const path = '/oboro/'
    const params = new URLSearchParams(location.search)
    if (location.origin !== 'https://leeweir.github.io' ||
        ![path, path + 'index.html'].includes(location.pathname) ||
        params.get('harness') === '1' || params.get('ue-session') === '1' ||
        navigator.globalPrivacyControl || ['1', 'yes'].includes(navigator.doNotTrack)) return
    try { if (localStorage.getItem('umami.disabled')) return } catch { return }

    // The first navigation can exist solely to install UE's isolation worker.
    // Do not count it or load the tracker there. If isolation cannot be set up,
    // the final error card still counts as one visit with one load failure.
    let installed = false
    let ready = false
    let entered = false
    let round = 'waiting'
    let online = false
    let sending = false
    const queue = [null] // exactly one manual pageview
    const observer = new MutationObserver(syncCover)
    const referrer = (() => {
        try {
            const u = new URL(document.referrer)
            if (!['http:', 'https:'].includes(u.protocol)) return ''
            return u.origin === location.origin ? u.pathname : u.origin + '/'
        } catch { return '' }
    })()

    async function flush() {
        if (!online || sending) return
        sending = true
        try {
            // Serial delivery lets Umami reuse the visit returned by the first request.
            while (queue.length) {
                const name = queue.shift()
                await window.umami.track(props => ({
                    ...props, url: path, referrer, title: '胧月 · 修罗试炼',
                    ...(name ? {name} : {})
                }))
            }
        } catch { stop() }
        finally { sending = false }
    }

    function send(name) {
        if (queue.length >= 24) return
        queue.push('oboro-' + name)
        void flush()
    }

    function stop() {
        document.getElementById('oboro-stats-note')?.remove()
        online = false
        queue.length = 0
        observer.disconnect()
        window.removeEventListener('oboro-duel', duel)
    }

    function install() {
        installed = true
        const note = document.createElement('small')
        note.id = 'oboro-stats-note'
        note.textContent = '本站使用 Umami 统计访问与对局进度'
        document.getElementById('cover')?.append(note)
        const script = document.createElement('script')
        script.async = true
        // The UE worker sets COEP: require-corp. Load using Umami Cloud's CORS response.
        script.crossOrigin = 'anonymous'
        script.referrerPolicy = 'no-referrer'
        script.src = 'https://cloud.umami.is/script.js'
        Object.assign(script.dataset, {
            websiteId: 'b72a1b50-0b5a-4d61-a9f5-d3878d826048',
            domains: 'leeweir.github.io', tag: 'oboro',
            autoTrack: 'false', autoPageview: 'false',
            excludeSearch: 'true', excludeHash: 'true', doNotTrack: 'true',
            performance: 'false', errors: 'false'
        })
        script.onerror = stop
        script.onload = () => {
            if (typeof window.umami?.track !== 'function') return stop()
            online = true
            void flush()
        }
        document.head.append(script)
    }

    // Accept only the fixed milestones signalled by the actual UE match.
    // No controller events, player identifiers, screenshots or arbitrary strings.
    function duel({detail}) {
        if (!entered) return
        if (detail === 'restart' && round !== 'waiting') {
            round = 'waiting'
            send('restart')
        } else if (detail === 'start' && round === 'waiting') {
            round = 'playing'
            send('duel-start')
        } else if (detail === 'blood-moon' && round === 'playing') {
            round = 'second'
            send('blood-moon')
        } else if (detail === 'mirror' && round === 'second') {
            round = 'mirror'
            send('mirror')
        } else if (detail === 'finisher' && (round === 'mirror' || round === 'second')) {
            round = 'finisher'
            send('finisher')
        } else if ((detail === 'win' || detail === 'loss') && ['playing','second','mirror','finisher'].includes(round)) {
            round = 'finished'
            send(detail)
        }
    }

    function syncCover() {
        const state = document.body.dataset.cover
        const failed = state === 'failed' || state === 'ended'
        if (!installed) {
            if (!window.crossOriginIsolated && !failed) return
            install()
        }
        if (failed) {
            if (!ready) send('load-failed')
            observer.disconnect()
            return
        }
        if (!ready && (state === 'click' || state === 'lifted')) {
            ready = true
            send('ready')
        }
        if (!entered && state === 'lifted') {
            entered = true
            send('enter')
            observer.disconnect()
        }
    }

    Promise.resolve(window.ueStartGate).then(() => {
        window.addEventListener('oboro-duel', duel)
        observer.observe(document.body, {attributes: true, attributeFilter: ['data-cover']})
        syncCover()
    }).catch(stop)
})()
