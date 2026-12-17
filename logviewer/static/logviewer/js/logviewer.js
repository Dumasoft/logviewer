(function () {
    'use strict'

    const COLORS = {CRITICAL: 'red', ERROR: 'brown', WARNING: 'yellow', DEBUG: 'blue', INFO: 'green'}

    const viewer = document.querySelector('.django__log__viewer')
    if (!viewer) return

    const url = viewer.dataset.url
    const page_length = parseInt(viewer.dataset.pageLength, 10) || 100

    const body = document.getElementById('body-logs')
    const paginator = document.getElementById('navigation-paginator')
    const loading = document.getElementById('area-loading')
    const files = document.getElementById('log-files-list')
    const levels = document.getElementById('filters_log')
    const buttons = document.getElementById('download-buttons')
    const single_file = document.getElementById('single-file')
    const delete_form = document.getElementById('delete-file')

    const file_marker = dot()
    const level_marker = levels.querySelector('i')

    const state = {file: '', logs: [], level: ''}

    function dot() {
        const i = document.createElement('i')
        i.className = 'fad fa-dot-circle'
        return i
    }

    function element(tag, text, attributes) {
        const node = document.createElement(tag)
        node.textContent = text
        Object.assign(node, attributes)
        return node
    }

    function get_json(path) {
        return fetch(url + path, {headers: {Accept: 'application/json'}}).then((response) => {
            if (!response.ok) throw new Error(`${response.status} ${response.statusText}`)
            return response.json()
        })
    }

    function load_files() {
        get_json('json/')
            .then((data) => {
                files.replaceChildren(...data.log_files.map(({name_file}) => {
                    const link = element('a', name_file, {href: '#'})
                    link.dataset.fileName = name_file
                    const li = document.createElement('li')
                    li.append(link)
                    return li
                }))
            })
            .catch((error) => show_error('No se ha podido cargar la lista de logs', error))
    }

    function select_file(name) {
        const file = encodeURIComponent(name)
        state.file = name
        loading.replaceChildren(element('div', '', {className: 'loading'}))

        get_json(`json/${file}`)
            .then((data) => {
                state.logs = data.logs
                show(1)
                levels.hidden = false
                buttons.hidden = false
                single_file.href = `${url}download/single-file/${file}`
                delete_form.action = `${url}delete/${file}`
            })
            .catch((error) => show_error(`No se ha podido cargar ${name}`, error))
            .finally(() => loading.replaceChildren())
    }

    function filtered() {
        return state.level ? state.logs.filter((log) => log.level === state.level) : state.logs
    }

    function show(page) {
        const logs = filtered()
        const total_pages = Math.max(1, Math.ceil(logs.length / page_length))
        page = Math.min(Math.max(page, 1), total_pages)
        const offset = (page - 1) * page_length

        body.replaceChildren(...logs.slice(offset, offset + page_length).map((log, index) => {
            const tr = document.createElement('tr')
            const level = element('span', log.level, {className: `label label--${COLORS[log.level]}`})
            const td_level = document.createElement('td')
            td_level.append(level)
            tr.append(
                element('th', offset + index + 1),
                td_level,
                element('td', log.date),
                element('td', log.message),
            )
            return tr
        }))

        show_paginator(page, total_pages, logs.length)
    }

    function show_paginator(page, total_pages, total) {
        if (!total) {
            paginator.textContent = 'Sin resultados'
            return
        }

        const nodes = []
        for (let number = 1; number <= total_pages; number++) {
            if (number === 1 || number === total_pages || Math.abs(number - page) <= 2) {
                if (number === page) {
                    nodes.push(element('span', number, {className: 'this-page'}))
                } else {
                    const link = element('a', number, {href: '#'})
                    link.dataset.page = number
                    nodes.push(link)
                }
            } else if (nodes[nodes.length - 1] !== '…') {
                nodes.push('…')
            }
        }
        nodes.push(` ${total} logs`)
        paginator.replaceChildren(...nodes.flatMap((node) => [node, ' ']))
    }

    function show_error(message, error) {
        console.error(message, error)
        body.replaceChildren()
        paginator.textContent = message
    }

    files.addEventListener('click', (event) => {
        const link = event.target.closest('a[data-file-name]')
        if (!link) return
        event.preventDefault()
        link.append(' ', file_marker)
        select_file(link.dataset.fileName)
    })

    levels.addEventListener('click', (event) => {
        const level = event.target.closest('[data-level]')
        if (!level) return
        level.parentNode.append(level_marker)
        state.level = level.dataset.level
        show(1)
    })

    paginator.addEventListener('click', (event) => {
        const link = event.target.closest('a[data-page]')
        if (!link) return
        event.preventDefault()
        show(parseInt(link.dataset.page, 10))
    })

    delete_form.addEventListener('submit', (event) => {
        event.preventDefault()
        if (!confirm(`¿Vaciar ${state.file}? No se puede deshacer.`)) return

        fetch(delete_form.action, {method: 'POST', body: new FormData(delete_form)})
            .then((response) => {
                if (!response.ok) throw new Error(`${response.status} ${response.statusText}`)
                select_file(state.file)
            })
            .catch((error) => show_error(`No se ha podido vaciar ${state.file}`, error))
    })

    load_files()
})()
