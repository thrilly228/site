// calculator.js
const prices = {
    passport_10: {
        moscow: { standard: 19000, express: 35000, urgent: 63000 },
        other: { standard: 21000, express: 38000, urgent: 65000 }
    },
    passport_5: {
        moscow: { standard: 15000, express: 28000, urgent: 50000 },
        other: { standard: 17000, express: 30000, urgent: 52000 }
    }
};

function calculatePrice() {
    const docType = document.getElementById('docType').value;
    const urgency = document.getElementById('urgency').value;
    const region = document.getElementById('region').value;
    const age = document.getElementById('age').value;

    let price = 0;

    if (prices[docType] && prices[docType][region]) {
        price = prices[docType][region][urgency] || 0;
    }

    if (age !== 'adult') {
        price = price * 0.9;
    }

    document.getElementById('calculatedPrice').textContent =
        price > 0 ? `~ ${price.toLocaleString()} ₽` : 'по запросу';
}

document.getElementById('docType').addEventListener('change', calculatePrice);
document.getElementById('urgency').addEventListener('change', calculatePrice);
document.getElementById('region').addEventListener('change', calculatePrice);
document.getElementById('age').addEventListener('change', calculatePrice);

calculatePrice();