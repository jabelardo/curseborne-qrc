/* Character creation (creacion.html): show the options of one Lineage at a time.
   The choice comes from ?linaje=<file>, else from the last visit (localStorage). The <script> tag lists the Lineage
   files in data-lineages, and the page's <style> shows the blocks (.lin) of the Lineage in <html data-lin>.
   The script runs in <head>, before the page is drawn, so the other Lineages never flash. Without JavaScript every
   Lineage's options are shown, each under its name. */
(function () {
    'use strict';
    var KEY = 'curseborne-qrc-linaje';
    var script = document.currentScript;
    var files = ((script && script.getAttribute('data-lineages')) || '').split(' ').filter(Boolean);
    var root = document.documentElement;
    root.classList.add('lin-js');

    function stored() {
        try { return localStorage.getItem(KEY) || ''; } catch (e) { return ''; }
    }

    function store(lin) {
        try {
            if (lin) { localStorage.setItem(KEY, lin); } else { localStorage.removeItem(KEY); }
        } catch (e) { /* private mode: the choice lasts only for this page */ }
    }

    // aria-current on the chosen Lineage's button
    function mark() {
        var current = root.getAttribute('data-lin') || '';
        var links = document.querySelectorAll('[data-lin-choice]');
        for (var i = 0; i < links.length; i++) {
            if (links[i].getAttribute('data-lin-choice') === current) {
                links[i].setAttribute('aria-current', 'true');
            } else {
                links[i].removeAttribute('aria-current');
            }
        }
    }

    function choose(lin, updateUrl) {
        if (files.indexOf(lin) < 0) { lin = ''; }
        if (lin) { root.setAttribute('data-lin', lin); } else { root.removeAttribute('data-lin'); }
        store(lin);
        if (updateUrl && window.URL && window.history.replaceState) {
            var url = new URL(window.location.href);
            if (lin) { url.searchParams.set('linaje', lin); } else { url.searchParams.delete('linaje'); }
            window.history.replaceState(null, '', url.toString());
        }
        mark();
    }

    var asked = new URLSearchParams(window.location.search).get('linaje') || '';
    var first = files.indexOf(asked) >= 0 ? asked : stored();
    choose(first, first !== asked);
    document.addEventListener('DOMContentLoaded', mark);

    document.addEventListener('click', function (event) {
        var link = event.target.closest ? event.target.closest('[data-lin-choice]') : null;
        if (!link || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) {
            return;   // a new tab opens the page with ?linaje=…
        }
        event.preventDefault();
        choose(link.getAttribute('data-lin-choice'), true);
    });
}());
