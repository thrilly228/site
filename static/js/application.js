function calculatePrice() {
    const serviceType = document.getElementById('service_type').value;
    const region = document.getElementById('region').value;
    const urgency = document.querySelector('input[name="urgency"]:checked').value;
    const priceCard = document.getElementById('priceCard');
    const priceText = document.getElementById('priceText');

    // Сбрасываем цену
    priceCard.style.display = 'none';

    // Если не все поля выбраны, не показываем цену
    if (!serviceType || !region) {
        return;
    }

    let price = '';
    let isApproximate = false;

    // Расчет цены в зависимости от выбранных параметров
    if (serviceType === 'passport_10_adult') {
        if (urgency === '15-20 дней') {
            price = region === 'moscow' ? '~ 19 000 ₽' : '~ 21 000 ₽';
        } else if (urgency === '4-7 дней') {
            price = region === 'moscow' ? '~ 63 000 ₽' : '~ 65 000 ₽';
        } else {
            price = 'цена по согласованию';
        }
        isApproximate = true;
    }
function calculatePrice() {
    const serviceType = document.getElementById('service_type').value;
    const region = document.getElementById('region').value;
    const urgency = document.querySelector('input[name="urgency"]:checked').value;
    const priceCard = document.getElementById('priceCard');
    const priceText = document.getElementById('priceText');

    // Сбрасываем цену
    priceCard.style.display = 'none';

    // Если не все поля выбраны, не показываем цену
    if (!serviceType || !region) {
        return;
    }

    let price = '';
    let isApproximate = false;

    // Расчет цены в зависимости от выбранных параметров
    if (serviceType === 'passport_10_adult') {
        if (urgency === '15-20 дней') {
            price = region === 'moscow' ? '~ 19 000 ₽' : '~ 21 000 ₽';
        } else if (urgency === '4-7 дней') {
            price = region === 'moscow' ? '~ 63 000 ₽' : '~ 65 000 ₽';
        } else {
            price = 'цена по согласованию';
        }
        isApproximate = true;
    }
    else if (serviceType === 'passport_5_adult') {
        price = 'цена по согласованию';
    }
    else if (serviceType === 'passport_10_child') {
        if (urgency === '15-20 дней') {
            price = region === 'moscow' ? '~ 18 000 ₽' : '~ 19 000 ₽';
        } else if (urgency === '4-7 дней') {
            price = region === 'moscow' ? '~ 62 000 ₽' : '~ 63 000 ₽';
        } else {
            price = 'цена по согласованию';
        }
        isApproximate = true;
    }
    else if (serviceType === 'passport_5_child') {
        if (urgency === '15-20 дней') {
            price = region === 'moscow' ? '~ 17 000 ₽' : '~ 19 000 ₽';
        } else if (urgency === '4-7 дней') {
            price = region === 'moscow' ? '~ 22 000 ₽' : '~ 24 000 ₽';
        } else {
            price = 'цена по согласованию';
        }
        isApproximate = true;
    }
    else if (serviceType === 'passport_rf') {
        price = 'цена по согласованию';
    }
    else if (serviceType.startsWith('visa_')) {
        price = 'цена по согласованию';
    }
    else if (serviceType === 'bank_card' || serviceType === 'vnzh_uae' || serviceType === 'other') {
        price = 'цена по согласованию';
    }

    // Показываем блок с ценой
    if (price) {
        let displayText = '';
        if (isApproximate) {
            displayText = `Примерная стоимость услуги: <span class="text-primary fw-bold">${price}</span>`;
        } else {
            displayText = `Стоимость услуги: <span class="text-primary fw-bold">${price}</span>`;
        }

        priceText.innerHTML = displayText;
        priceCard.style.display = 'block';

        // Меняем цвет карточки в зависимости от типа цены
        if (isApproximate) {
            priceCard.className = 'card mb-4 border-warning';
        } else {
            priceCard.className = 'card mb-4 border-info';
        }
    }
}

// Вызываем расчет цены при изменении любых полей
document.addEventListener('DOMContentLoaded', function() {
    document.getElementById('service_type').addEventListener('change', calculatePrice);
    document.getElementById('region').addEventListener('change', calculatePrice);
    document.querySelectorAll('input[name="urgency"]').forEach(radio => {
        radio.addEventListener('change', calculatePrice);
    });
});
}

// Вызываем расчет цены при изменении любых полей
document.addEventListener('DOMContentLoaded', function() {
    document.getElementById('service_type').addEventListener('change', calculatePrice);
    document.getElementById('region').addEventListener('change', calculatePrice);
    document.querySelectorAll('input[name="urgency"]').forEach(radio => {
        radio.addEventListener('change', calculatePrice);
    });
});