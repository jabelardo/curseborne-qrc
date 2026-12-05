/* Character creation (creacion.html): show the options of one Lineage, and optionally of one of its Families.
   The choice comes from ?linaje=<file>&familia=<slug>, else from the last visit (localStorage, which also keeps the
   last Family of each Lineage). The <script> tag lists each Lineage's Families in data-families (JSON); the page's
   <style> shows the blocks (.lin) of the Lineage in <html data-lin> and hides the rows (.fam) of the other Families
   when <html data-fam> is set. The script runs in <head>, before the page is drawn, so nothing flashes. Without
   JavaScript every Lineage's options are shown, each under its name. */
(function () {
    'use strict';
    var KEY = 'curseborne-qrc-linaje';
    var script = document.currentScript;
    var families = {};
    try { families = JSON.parse((script && script.getAttribute('data-families')) || '{}'); } catch (e) { families = {}; }
    var root = document.documentElement;
    root.classList.add('lin-js');

    function get(key) {
        try { return localStorage.getItem(key) || ''; } catch (e) { return ''; }
    }

    function put(key, value) {
        try {
            if (value) { localStorage.setItem(key, value); } else { localStorage.removeItem(key); }
        } catch (e) { /* private mode: the choice lasts only for this page */ }
    }

    function famKey(lin) { return KEY + '-familia-' + lin; }

    function setAttr(name, value) {
        if (value) { root.setAttribute(name, value); } else { root.removeAttribute(name); }
    }

    // on a phone the rows scroll sideways: bring the chosen button into view
    function reveal(a) {
        var row = a.parentNode;
        if (a.offsetParent === null || row.scrollWidth <= row.clientWidth) { return; }
        var left = a.getBoundingClientRect().left - row.getBoundingClientRect().left + row.scrollLeft;
        var right = left + a.offsetWidth;
        if (left < row.scrollLeft) {
            row.scrollLeft = left - 8;
        } else if (right > row.scrollLeft + row.clientWidth) {
            row.scrollLeft = right - row.clientWidth + 8;
        }
    }

    // aria-current on the chosen Lineage's button and the chosen Family's (or «Todas»)
    function mark() {
        var lin = root.getAttribute('data-lin') || '';
        var fam = root.getAttribute('data-fam') || '';
        var links = document.querySelectorAll('[data-lin-choice], [data-fam-choice]');
        for (var i = 0; i < links.length; i++) {
            var a = links[i];
            var chosen = a.hasAttribute('data-lin-choice') ? a.getAttribute('data-lin-choice') === lin
                                                           : a.getAttribute('data-fam-choice') === fam;
            if (chosen) {
                a.setAttribute('aria-current', 'true');
                reveal(a);
            } else {
                a.removeAttribute('aria-current');
            }
        }
    }

    function apply(lin, fam, updateUrl) {
        if (!Object.prototype.hasOwnProperty.call(families, lin)) { lin = ''; }
        if (!lin || families[lin].indexOf(fam) < 0) { fam = ''; }
        setAttr('data-lin', lin);
        setAttr('data-fam', fam);
        put(KEY, lin);
        if (lin) { put(famKey(lin), fam); }
        if (updateUrl && window.URL && window.history.replaceState) {
            var url = new URL(window.location.href);
            if (lin) { url.searchParams.set('linaje', lin); } else { url.searchParams.delete('linaje'); }
            if (fam) { url.searchParams.set('familia', fam); } else { url.searchParams.delete('familia'); }
            window.history.replaceState(null, '', url.toString());
        }
        mark();
    }

    // The address wins (a Lineage without a Family there means all its Families); else the last visit.
    var params = new URLSearchParams(window.location.search);
    var askedLin = params.get('linaje') || '';
    var askedFam = params.get('familia') || '';
    if (Object.prototype.hasOwnProperty.call(families, askedLin)) {
        apply(askedLin, askedFam, askedFam !== '' && families[askedLin].indexOf(askedFam) < 0);
    } else {
        var lin = get(KEY);
        apply(lin, lin ? get(famKey(lin)) : '', true);
    }
    document.addEventListener('DOMContentLoaded', mark);

    // a thin line under each button row while it sticks to the top, none while it sits on its descriptions
    var pending = false;
    function markStuck() {
        pending = false;
        var rows = document.querySelectorAll('.picker');
        for (var i = 0; i < rows.length; i++) {
            var el = rows[i];
            var style = window.getComputedStyle(el);
            var stuck = style.display !== 'none' && style.position === 'sticky'
                && el.getBoundingClientRect().top <= (parseFloat(style.top) || 0) + 1 && window.scrollY > 0;
            el.classList.toggle('stuck', stuck);
        }
    }
    function queueStuck() {
        if (!pending) { pending = true; window.requestAnimationFrame(markStuck); }
    }
    window.addEventListener('scroll', queueStuck, { passive: true });
    window.addEventListener('resize', queueStuck);
    document.addEventListener('DOMContentLoaded', markStuck);

    document.addEventListener('click', function (event) {
        var link = event.target.closest ? event.target.closest('[data-lin-choice], [data-fam-choice]') : null;
        if (!link || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) {
            return;   // a new tab opens the link's own address
        }
        event.preventDefault();
        if (link.hasAttribute('data-lin-choice')) {
            var lin = link.getAttribute('data-lin-choice');
            apply(lin, get(famKey(lin)), true);   // back to a Lineage: its last Family
        } else {
            apply(root.getAttribute('data-lin') || '', link.getAttribute('data-fam-choice'), true);
        }
    });
}());
