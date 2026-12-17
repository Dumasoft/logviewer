(function () {
    'use strict'

    const COLORS = {CRITICAL: 'red', ERROR: 'brown', WARNING: 'yellow', DEBUG: 'blue', INFO: 'green'}
    const UNITS = ['B', 'KB', 'MB', 'GB']

    const viewer = document.querySelector('.logviewer')
    if (!viewer) return

    const url = viewer.dataset.url
    const page_length = parseInt(viewer.dataset.pageLength, 10) || 100

    const $ = (id) => document.getElementById(`logviewer-${id}`)
    const search = $('search')
    const actions = $('actions')
    const download = $('download')
    const delete_form = $('delete')
    const files = $('files')
    const file_label = $('file')
    const file_list = $('file-list')
    const levels = $('levels')
    const clear = $('clear')
    const notice = $('notice')
    const message = $('message')
    const loading = $('loading')
    const table = $('table')
    const body = $('body')
    const pagination = $('pagination')
    const total = $('total')

    const state = {file: '', logs: [], level: '', search: ''}

    function element(tag, text, attributes) {
        const node = document.createElement(tag)
        node.textContent = text
        Object.assign(node, attributes)
        return node
    }

    function icon(name) {
        return element('i', '', {className: `fa-sharp fa-solid ${name}`})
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

    // Un aviso (card--no-results) en lugar de la tabla
    function notify(text) {
        message.textContent = text
        notice.hidden = false
        table.hidden = true
        pagination.hidden = true
        total.textContent = ''
    }

    function load_files() {
        get_json('json/')
            .then((data) => {
                if (!data.log_files.length) {
                    file_list.replaceChildren(element('span', 'No hay logs', {className: 'filter--option'}))
                    return
                }

                file_list.replaceChildren(...data.log_files.map(({name_file, size, modified}) => {
                    const date = new Date(modified * 1000).toLocaleString('es-ES', {dateStyle: 'short', timeStyle: 'short'})
                    const option = element('a', name_file, {href: '#', className: 'filter--option'})
                    option.dataset.fileName = name_file
                    option.classList.toggle('filter--selected', name_file === state.file)
                    option.append(element('small', `${file_size(size)} · ${date}`))
                    return option
                }))
            })
            .catch((error) => {
                console.error(error)
                notify('No se ha podido cargar la lista de logs.')
            })
    }

    function select_file(name) {
        const file = encodeURIComponent(name)
        state.file = name
        file_label.replaceChildren('Log: ', element('b', name))
        files.classList.add('filter--active')
        files.open = false
        file_list.querySelectorAll('[data-file-name]').forEach((option) => {
            option.classList.toggle('filter--selected', option.dataset.fileName === name)
        })
        notice.hidden = true
        loading.hidden = false

        get_json(`json/${file}`)
            .then((data) => {
                state.logs = data.logs
                levels.hidden = false
                actions.hidden = false
                search.disabled = false
                download.href = `${url}download/single-file/${file}`
                delete_form.action = `${url}delete/${file}`
                show(1)
            })
            .catch((error) => {
                console.error(error)
                notify(`No se ha podido cargar ${name}.`)
            })
            .finally(() => {
                loading.hidden = true
            })
    }

    function reload() {
        load_files()
        select_file(state.file)
    }

    function show(page) {
        const searched = state.search
            ? state.logs.filter((log) => `${log.date} ${log.message}`.toLowerCase().includes(state.search))
            : state.logs
        const logs = state.level ? searched.filter((log) => log.level === state.level) : searched

        levels.querySelectorAll('[data-count]').forEach((count) => {
            const level = count.dataset.count
            count.textContent = level ? searched.filter((log) => log.level === level).length : searched.length
        })
        clear.hidden = !state.search && !state.level

        if (!logs.length) {
            notify(state.logs.length ? 'No hay entradas que coincidan con los filtros.' : 'Este log está vacío.')
            return
        }

        const total_pages = Math.ceil(logs.length / page_length)
        page = Math.min(Math.max(page, 1), total_pages)
        const offset = (page - 1) * page_length

        body.replaceChildren(...logs.slice(offset, offset + page_length).map((log) => {
            const tr = document.createElement('tr')
            const level = document.createElement('td')
            level.append(element('span', log.level, {className: `label label--${COLORS[log.level]}`}))
            tr.append(level, element('td', log.date, {className: 'logviewer__date'}), message_cell(log.message))
            return tr
        }))

        notice.hidden = true
        table.hidden = false
        show_pagination(page, total_pages)
        total.textContent = `${logs.length} ${logs.length === 1 ? 'entrada' : 'entradas'}`
    }

    // Los mensajes de varias líneas (trazas de error) se pliegan y se ve solo la primera
    function message_cell(text) {
        const td = element('td', '', {className: 'logviewer__message'})
        const [first, ...rest] = text.split('\n')

        if (!rest.length) {
            td.textContent = text
            return td
        }

        const details = document.createElement('details')
        details.append(element('summary', first), element('div', rest.join('\n'), {className: 'logviewer__trace'}))
        td.append(details)
        return td
    }

    // Como admin/pagination.html de BookRiders: flechas a los extremos y dos páginas a cada lado de la actual
    function show_pagination(page, total_pages) {
        pagination.hidden = total_pages < 2
        if (pagination.hidden) return

        const link = (number, content, title) => {
            const a = element('a', '', {href: '#', title: title || ''})
            a.dataset.page = number
            a.append(content)
            return a
        }

        const nodes = []
        if (page > 1) {
            nodes.push(link(1, icon('fa-chevrons-left'), 'Primera página'))
            nodes.push(link(page - 1, icon('fa-chevron-left'), 'Página anterior'))
        }
        for (let number = Math.max(1, page - 2); number <= Math.min(total_pages, page + 2); number++) {
            nodes.push(number === page
                ? element('span', number, {className: 'actived', ariaCurrent: 'page'})
                : link(number, String(number)))
        }
        if (page < total_pages) {
            nodes.push(link(page + 1, icon('fa-chevron-right'), 'Página siguiente'))
            nodes.push(link(total_pages, icon('fa-chevrons-right'), 'Última página'))
        }
        pagination.replaceChildren(...nodes)
    }

    function select_level(level) {
        state.level = level
        levels.querySelectorAll('[data-level]').forEach((button) => {
            button.setAttribute('aria-pressed', button.dataset.level === level)
        })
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
        select_level(button.dataset.level)
        show(1)
    })

    search.addEventListener('input', () => {
        state.search = search.value.trim().toLowerCase()
        show(1)
    })

    clear.addEventListener('click', () => {
        search.value = ''
        state.search = ''
        select_level('')
        show(1)
    })

    pagination.addEventListener('click', (event) => {
        const link = event.target.closest('a[data-page]')
        if (!link) return
        event.preventDefault()
        show(parseInt(link.dataset.page, 10))
        viewer.scrollIntoView({behavior: 'smooth'})
    })

    $('reload').addEventListener('click', reload)

    delete_form.addEventListener('submit', (event) => {
        event.preventDefault()
        if (!confirm(`¿Vaciar ${state.file}? No se puede deshacer.`)) return

        fetch(delete_form.action, {method: 'POST', body: new FormData(delete_form)})
            .then((response) => {
                if (!response.ok) throw new Error(`${response.status} ${response.statusText}`)
                reload()
            })
            .catch((error) => {
                console.error(error)
                notify(`No se ha podido vaciar ${state.file}.`)
            })
    })

    load_files()
})()
