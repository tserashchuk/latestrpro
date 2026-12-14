(() => {
    const places = JSON.parse(document.getElementById('locations').textContent);
    const city = document.getElementById('city');
    const filters = document.querySelectorAll('.filters button');
    const overview = document.querySelector('.overview');
    const note = document.getElementById('map-note');
    let type = 'all';
    let map;
    const markers = [];

    function isVisible(place) {
        if (type === 'office') return place.office;
        if (type === 'trip') return Boolean(place.date);
        return true;
    }

    function selectCity(index, zoom) {
        const place = places[index];
        city.value = String(index);
        document.getElementById('office').hidden = !place.office || type === 'trip';
        document.getElementById('visit').hidden = !place.date || type === 'office';
        document.getElementById('visit-date').textContent = place.date || '';
        if (!map) return;
        markers.forEach((marker, i) => {
            const selected = i === index;
            marker.setZIndexOffset(selected ? 1000 : 0);
            marker.getElement()?.classList.toggle('selected', selected);
            if (!selected) marker.closeTooltip();
        });
        map.setView(place.coords, zoom, { animate: false });
        markers[index].openTooltip();
    }

    function filter(next) {
        type = next;
        filters.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.type === type)));
        places.forEach((place, i) => {
            const visible = isVisible(place);
            city.options[i].disabled = !visible;
            city.options[i].hidden = !visible;
            if (!map) return;
            const marker = markers[i];
            if (!visible) {
                marker.remove();
                return;
            }
            const office = place.office && type !== 'trip';
            const label = document.createElement('span');
            label.textContent = `${place.city} · ${office ? 'Пункт приёма' : `Выезд ${place.date}`}`;
            marker.setTooltipContent(label);
            marker.addTo(map);
            marker.getElement().classList.toggle('office-pin', office);
        });
        const current = Number(city.value);
        const index = isVisible(places[current]) ? current : places.findIndex(isVisible);
        selectCity(index, type === 'office' ? 11 : 9);
        overview.hidden = !map || type === 'office';
    }

    if (window.L) {
        map = L.map('pickup-map', {
            scrollWheelZoom: false, zoomControl: false, minZoom: 4, maxZoom: 13,
        }).setView(places[0].coords, 9);
        L.control.zoom({ position: 'topright', zoomInTitle: 'Приблизить', zoomOutTitle: 'Отдалить' }).addTo(map);
        map.attributionControl.setPrefix(false);
        // tile.openstreetmap.org blocks many clients; .de is a public mirror without an API key.
        const layer = L.tileLayer('https://tile.openstreetmap.de/{z}/{x}/{y}.png', {
            maxZoom: 18,
            attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
        }).addTo(map);
        let failed = 0;
        layer.on('tileerror', () => {
            failed += 1;
            if (failed >= 3) note.hidden = false;
        });
        layer.on('load', () => {
            failed = 0;
            note.hidden = true;
        });
        places.forEach((place, i) => {
            const icon = L.divIcon({
                className: 'city-pin', iconSize: [30, 30], iconAnchor: [15, 30],
                html: '<svg aria-hidden="true"><use href="#pin"/></svg>',
            });
            const marker = L.marker(place.coords, { icon, title: place.city, riseOnHover: true });
            marker.bindTooltip('', { direction: 'top', offset: [0, -37] });
            marker.on('click', () => selectCity(i, Math.max(10, map.getZoom())));
            markers.push(marker);
        });
        overview.addEventListener('click', () => {
            map.fitBounds(places.filter(isVisible).map(place => place.coords), { padding: [35, 45] });
        });
    } else {
        note.hidden = false;
    }
    city.addEventListener('change', () => selectCity(Number(city.value), 10));
    filters.forEach(button => button.addEventListener('click', () => filter(button.dataset.type)));
    filter('all');
})();
