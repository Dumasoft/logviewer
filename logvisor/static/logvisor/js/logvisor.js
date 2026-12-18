(function () {
    'use strict'

    const LEVELS = ['CRITICAL', 'ERROR', 'WARNING', 'INFO', 'DEBUG']
    const UNITS = ['B', 'KB', 'MB', 'GB', 'TB']
    const LIVE_INTERVAL = 5000

    const viewer = document.querySelector('.logvisor')
    if (!viewer) return

    const url = viewer.dataset.url
    const page_length = parseInt(viewer.dataset.pageLength, 10) || 100
    const strings = JSON.parse(document.getElementById('logvisor-strings').textContent)
    const date_format = new Intl.DateTimeFormat(document.documentElement.lang || undefined,
        {dateStyle: 'short', timeStyle: 'short'})

    const $ = (id) => document.getElementById(`logvisor-${id}`)
    const search = $('search')
    const actions = $('actions')
    const live = $('live')
    const download = $('download')
    const delete_form = $('delete')
    const file_list = $('file-list')
    const levels = $('levels')
    const clear = $('clear')
    const notice = $('notice')
    const loading = $('loading')
    const table = $('table')
    const body = $('body')
    const pagination = $('pagination')
    const total = $('total')

    // Lo que se ve; file, level, q y page van también en la URL, para recargar o compartir el enlace
    const state = {file: '', files: [], logs: [], truncated: false, level: '', search: '', page: 1}
    let timer = null
    let busy = false

    function text(name, values) {
        return Object.entries(values || {}).reduce((result, [key, value]) => result.replaceAll(`{${key}}`, value),
            strings[name])
    }

    function element(tag, content, attributes) {
        const node = document.createElement(tag)
        if (content !== undefined) node.append(content)
        Object.assign(node, attributes)
        return node
    }

    function icon(name) {
        const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
        const use = document.createElementNS('http://www.w3.org/2000/svg', 'use')
        svg.setAttribute('class', 'logvisor__icon')
        svg.setAttribute('aria-hidden', 'true')
        use.setAttribute('href', `#logvisor-icon-${name}`)
        svg.append(use)
        return svg
    }

    function file_size(bytes) {
        let unit = 0
        while (bytes >= 1024 && unit < UNITS.length - 1) {
            bytes /= 1024
            unit++
        }
        return `${bytes.toFixed(unit ? 1 : 0)} ${UNITS[unit]}`
    }

    function get_json(path) {
        return fetch(url + path, {headers: {Accept: 'application/json'}}).then((response) => {
            if (!response.ok) throw new Error(`${response.status} ${response.statusText}`)
            return response.json()
        })
    }

    // El texto con lo buscado resaltado; se construye con nodos de texto, nunca con HTML
    function highlight(content) {
        if (!state.search) return content

        const fragment = document.createDocumentFragment()
        const lower = content.toLowerCase()
        let start = 0
        let index = lower.indexOf(state.search)
        while (index !== -1) {
            fragment.append(content.slice(start, index), element('mark', content.slice(index, index + state.search.length)))
            start = index + state.search.length
            index = lower.indexOf(state.search, start)
        }
        fragment.append(content.slice(start))
        return fragment
    }

    function save_url() {
        const params = new URLSearchParams()
        if (state.file) params.set('file', state.file)
        if (state.level) params.set('level', state.level)
        if (state.search) params.set('q', search.value.trim())
        if (state.page > 1) params.set('page', state.page)
        if (timer) params.set('live', '1')
        const query = params.toString()
        history.replaceState(null, '', query ? `?${query}` : location.pathname)
    }

    // Un aviso en lugar de la tabla
    function notify(message) {
        notice.textContent = message
        notice.hidden = false
        table.hidden = true
        pagination.hidden = true
        total.textContent = ''
    }

    function show_files() {
        if (!state.files.length) {
            file_list.replaceChildren(element('li', text('no_files', {dir: viewer.dataset.filesDir}),
                {className: 'logvisor__empty'}))
            return
        }

        file_list.replaceChildren(...state.files.map(({name_file, size, modified}) => {
            const link = element('a', icon('file'), {href: '#', className: 'logvisor__file', title: name_file})
            link.dataset.fileName = name_file
            if (name_file === state.file) link.setAttribute('aria-current', 'true')
            link.append(element('span', name_file, {className: 'logvisor__file-name'}),
                element('small', `${file_size(size)} · ${date_format.format(new Date(modified * 1000))}`))
            return element('li', link)
        }))
    }

    function load_files() {
        return get_json('json/')
            .then((data) => {
                state.files = data.log_files
                show_files()
            })
            .catch((error) => {
                console.error(error)
                notify(text('files_error'))
            })
    }

    // Pide las entradas del fichero elegido; con quiet no se ve el indicador de carga (modo en directo)
    function load_entries(quiet) {
        const name = state.file
        const file = encodeURIComponent(name)
        if (!quiet) {
            notice.hidden = true
            table.hidden = true
            loading.hidden = false
        }

        return get_json(`json/${file}`)
            .then((data) => {
                if (name !== state.file) return
                state.files = data.log_files
                state.logs = data.logs
                state.truncated = data.truncated
                show_files()
                levels.hidden = false
                actions.hidden = false
                search.disabled = false
                download.href = `${url}download/single-file/${file}`
                delete_form.action = `${url}delete/${file}`
                show()
            })
            .catch((error) => {
                console.error(error)
                notify(text('file_error', {file: name}))
            })
            .finally(() => {
                loading.hidden = true
            })
    }

    function select_file(name) {
        state.file = name
        state.page = 1
        show_files()
        load_entries()
    }

    function show() {
        const searched = state.search
            ? state.logs.filter((log) => `${log.date} ${log.message}`.toLowerCase().includes(state.search))
            : state.logs
        const logs = state.level ? searched.filter((log) => log.level === state.level) : searched

        levels.querySelectorAll('[data-count]').forEach((count) => {
            const level = count.dataset.count
            count.textContent = level ? searched.filter((log) => log.level === level).length : searched.length
        })
        levels.querySelectorAll('[data-level]').forEach((button) => {
            button.setAttribute('aria-pressed', button.dataset.level === state.level)
        })
        clear.hidden = !state.search && !state.level

        if (!logs.length) {
            const file = state.files.find((item) => item.name_file === state.file)
            notify(state.logs.length ? text('no_matches') : file && file.size ? text('unparsed') : text('empty'))
            save_url()
            return
        }

        const total_pages = Math.ceil(logs.length / page_length)
        state.page = Math.min(Math.max(state.page, 1), total_pages)
        const offset = (state.page - 1) * page_length

        body.replaceChildren(...logs.slice(offset, offset + page_length).map((log) => {
            const tr = document.createElement('tr')
            tr.dataset.level = log.level
            const badge = element('span', log.level || '—', {className: `logvisor__badge logvisor__badge--${log.level}`})
            tr.append(element('td', badge), element('td', highlight(log.date), {className: 'logvisor__date'}),
                message_cell(log.message))
            return tr
        }))

        notice.hidden = true
        table.hidden = false
        show_pagination(total_pages)

        const count = text(logs.length === 1 ? 'entry' : 'entries', {count: logs.length})
        const lines = parseInt(viewer.dataset.maxLines, 10)
        total.textContent = state.truncated ? `${count}. ${text('truncated', {count: lines})}` : count
        save_url()
    }

    // Los mensajes de varias líneas (trazas de error) se pliegan y se ve solo la primera.
    // Si lo buscado está en la traza, se abre.
    function message_cell(message) {
        const td = element('td', undefined, {className: 'logvisor__message'})
        const [first, ...rest] = message.split('\n')

        if (!rest.length) {
            td.append(highlight(message))
            return td
        }

        const trace = rest.join('\n')
        const details = element('details', element('summary', highlight(first)))
        details.append(element('div', highlight(trace), {className: 'logvisor__trace'}))
        details.open = Boolean(state.search) && trace.toLowerCase().includes(state.search)
        td.append(details)
        return td
    }

    // Flechas a los extremos y dos páginas a cada lado de la actual
    function show_pagination(total_pages) {
        const page = state.page
        pagination.hidden = total_pages < 2
        if (pagination.hidden) return

        const link = (number, content, label) => {
            const a = element('a', content, {href: '#'})
            a.dataset.page = number
            if (label) a.setAttribute('aria-label', label)
            return a
        }

        const nodes = []
        if (page > 1) {
            nodes.push(link(1, '«', text('first_page')), link(page - 1, '‹', text('previous_page')))
        }
        for (let number = Math.max(1, page - 2); number <= Math.min(total_pages, page + 2); number++) {
            if (number !== page) {
                nodes.push(link(number, String(number)))
                continue
            }
            const current = element('span', String(number))
            current.setAttribute('aria-current', 'page')
            nodes.push(current)
        }
        if (page < total_pages) {
            nodes.push(link(page + 1, '›', text('next_page')), link(total_pages, '»', text('last_page')))
        }
        pagination.replaceChildren(...nodes)
    }

    function refresh() {
        if (busy || document.hidden) return
        busy = true
        load_entries(true).finally(() => {
            busy = false
        })
    }

    function set_live(on) {
        clearInterval(timer)
        timer = on ? setInterval(refresh, LIVE_INTERVAL) : null
        live.setAttribute('aria-pressed', on)
        save_url()
    }

    file_list.addEventListener('click', (event) => {
        const option = event.target.closest('[data-file-name]')
        if (!option) return
        event.preventDefault()
        select_file(option.dataset.fileName)
    })

    levels.addEventListener('click', (event) => {
        const button = event.target.closest('[data-level]')
        if (!button) return
        state.level = button.dataset.level
        state.page = 1
        show()
    })

    search.addEventListener('input', () => {
        state.search = search.value.trim().toLowerCase()
        state.page = 1
        show()
    })

    clear.addEventListener('click', () => {
        search.value = ''
        state.search = ''
        state.level = ''
        state.page = 1
        show()
    })

    pagination.addEventListener('click', (event) => {
        const link = event.target.closest('a[data-page]')
        if (!link) return
        event.preventDefault()
        state.page = parseInt(link.dataset.page, 10)
        show()
        viewer.scrollIntoView({behavior: 'smooth'})
    })

    live.addEventListener('click', () => set_live(!timer))

    $('reload').addEventListener('click', () => load_entries())

    delete_form.addEventListener('submit', (event) => {
        event.preventDefault()
        if (!confirm(text('confirm_empty', {file: state.file}))) return

        fetch(delete_form.action, {method: 'POST', body: new FormData(delete_form)})
            .then((response) => {
                if (!response.ok) throw new Error(`${response.status} ${response.statusText}`)
                state.page = 1
                return load_entries()
            })
            .catch((error) => {
                console.error(error)
                notify(text('empty_error', {file: state.file}))
            })
    })

    // Estado inicial desde la URL: ?file=app.log&level=ERROR&q=timeout&page=2&live=1
    const params = new URLSearchParams(location.search)
    const level = params.get('level') || ''
    state.level = LEVELS.includes(level) ? level : ''
    search.value = params.get('q') || ''
    state.search = search.value.trim().toLowerCase()

    load_files().then(() => {
        const file = params.get('file')
        if (!file || !state.files.some((item) => item.name_file === file)) return
        state.file = file
        state.page = parseInt(params.get('page'), 10) || 1
        show_files()
        load_entries()
        if (params.get('live')) set_live(true)
    })
})()
