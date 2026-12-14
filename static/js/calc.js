(() => {
    const form = document.getElementById('estimate-form');
    if (!form) return;

    const rows = document.getElementById('calcForm');
    const template = document.getElementById('calc-row');
    const total = document.getElementById('finalprice');
    const rubles = new Intl.NumberFormat('ru-RU', { maximumFractionDigits: 2 });
    const format = kopecks => `${rubles.format(kopecks / 100)} ₽`;
    const clear = document.getElementById('clear');

    function updateTotal() {
        let sum = 0;
        rows.querySelectorAll('.priceform').forEach(output => {
            sum += Number(output.dataset.kopecks);
        });
        total.value = format(sum);
        document.getElementById('wholesale').hidden = sum < 50000;
        clear.disabled = rows.childElementCount === 1 && !rows.querySelector('.catform').value;
    }

    function addRow() {
        const row = template.content.firstElementChild.cloneNode(true);
        const category = row.querySelector('.catform');
        const product = row.querySelector('.prodform');
        const count = row.querySelector('.countform');
        const price = row.querySelector('.priceform');
        const label = row.querySelector('.unit');
        const measure = row.querySelector('.measure');
        const pieces = row.querySelector('.pieces');
        const rate = row.querySelector('.rate');

        function calculate() {
            const raw = count.value.trim().replace(',', '.');
            const unit = measure.hidden ? 'шт' : measure.value;
            const valid = (unit === 'кг' ? /^\d+(?:\.\d{1,3})?$/ : /^\d+$/).test(raw) && Number(raw) > 0;
            const quantity = unit === 'кг' ? Math.round(Number(raw) * 1000) : Number(raw);
            const amount = valid ? Math.round(Number(product.value) * quantity / (unit === 'шт' ? 1 : 1000)) : 0;
            count.setCustomValidity(valid && Number.isSafeInteger(amount) ? '' : unit === 'кг'
                ? 'Укажите вес в кг, например 0,125' : `Укажите целое количество (${unit})`);
            count.dataset.unit = unit;
            price.dataset.kopecks = Number.isSafeInteger(amount) ? amount : 0;
            price.value = format(Number(price.dataset.kopecks));
            updateTotal();
        }

        function resetQuantity() {
            const selected = product.selectedOptions[0];
            const unit = selected?.dataset.unit;
            // Keep prices in the list, leaving the selected field for the model name.
            product.querySelector('option[label]')?.removeAttribute('label');
            if (unit) selected.label = selected.dataset.title;
            product.title = selected?.dataset.title || '';
            count.value = '';
            count.disabled = !unit;
            measure.hidden = unit !== 'кг';
            measure.value = 'кг';
            pieces.hidden = unit !== 'шт';
            count.inputMode = unit === 'кг' ? 'decimal' : 'numeric';
            label.textContent = unit === 'кг' ? 'Вес' : 'Количество';
            rate.textContent = unit ? `${format(Number(product.value))} / ${unit}` : '';
            calculate();
        }

        measure.addEventListener('change', () => {
            const grams = measure.value === 'г';
            if (count.value && count.validity.valid) {
                const n = Number(count.value.trim().replace(',', '.'));
                count.value = String(grams ? Math.round(n * 1000) : n / 1000).replace('.', ',');
            }
            count.inputMode = grams ? 'numeric' : 'decimal';
            calculate();
        });
        category.addEventListener('change', async () => {
            const id = category.value;
            product.disabled = true;
            product.replaceChildren(new Option(id ? 'Загрузка…' : 'Выберите деталь', ''));
            resetQuantity();
            if (!id) return;
            try {
                const response = await fetch(`/api/products/?group_id=${encodeURIComponent(id)}`);
                if (!response.ok) throw new Error();
                const items = await response.json();
                if (category.value !== id) return;
                product.replaceChildren(new Option('Выберите деталь', ''));
                for (const item of items) {
                    const kopecks = Math.round(Number(item.price?.replace(',', '.')) * 100);
                    if (!(kopecks > 0)) continue;
                    const option = new Option(`${item.title} — ${format(kopecks)}/${item.unit}`, kopecks);
                    option.dataset.title = item.title;
                    option.dataset.unit = item.unit;
                    product.add(option);
                }
                if (product.length === 1) product.options[0].text = 'Нет позиций с ценой';
            } catch {
                if (category.value !== id) return;
                product.replaceChildren(new Option('Ошибка. Выберите категорию заново', ''));
            }
            product.disabled = false;
        });
        product.addEventListener('change', resetQuantity);
        count.addEventListener('input', calculate);
        row.querySelector('.remove').addEventListener('click', () => {
            if (rows.childElementCount === 1) return;
            row.remove();
            updateTotal();
        });
        rows.append(row);
        calculate();
        return category;
    }

    addRow();
    clear.addEventListener('click', () => {
        rows.replaceChildren();
        addRow().focus();
    });
    document.getElementById('add').addEventListener('click', () => addRow().focus());
    form.addEventListener('submit', event => {
        event.preventDefault();
        if (rows.querySelector('.prodform:disabled')) return;
        const lines = Array.from(rows.children, row => {
            const selected = row.querySelector('.prodform').selectedOptions[0];
            const input = row.querySelector('.countform');
            return `${selected.dataset.title} · ${input.value} ${input.dataset.unit} — ${row.querySelector('.priceform').value}`;
        });
        lines.push(`Итого: ${total.value}`);
        const summary = lines.join('\n');
        document.getElementById('productlist').textContent = summary;
        document.getElementById('productssender').value = summary;
        document.getElementById('sale').showModal();
    });
    document.querySelector('#sale form').addEventListener('submit', () => {
        window.dataLayer?.push({ event: 'calculator' });
    });
})();
