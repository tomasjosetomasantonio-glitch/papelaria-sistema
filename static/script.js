document.addEventListener('DOMContentLoaded', function() {
    // Format currency inputs
    const currencyInputs = document.querySelectorAll('input[type="currency"]');
    currencyInputs.forEach(input => {
        input.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\D/g, '');
            value = (value / 100).toFixed(2) + '';
            value = value.replace('.', ',');
            value = value.replace(/(\d)(\d{3})(\d{3}),/g, '$1.$2.$3,');
            value = value.replace(/(\d)(\d{3}),/g, '$1.$2,');
            e.target.value = value;
        });
    });

    // Confirm before delete
    const deleteLinks = document.querySelectorAll('a[onclick*="confirm"]');
    deleteLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            if (!confirm('Tem certeza que deseja excluir este item?')) {
                e.preventDefault();
            }
        });
    });

    // Calculate sale totals
    const quantityInputs = document.querySelectorAll('input[name^="quantity_"]');
    quantityInputs.forEach(input => {
        input.addEventListener('input', function() {
            calculateTotal();
        });
    });

    function calculateTotal() {
        let total = 0;
        quantityInputs.forEach(input => {
            const index = input.name.split('_')[1];
            const quantity = parseInt(input.value) || 0;
            const price = parseFloat(document.getElementById(`price_${index}`).textContent.replace('R$ ', '').replace(',', '.'));
            
            if (quantity > 0) {
                const itemTotal = quantity * price;
                total += itemTotal;
                document.getElementById(`total_${index}`).textContent = `R$ ${itemTotal.toFixed(2).replace('.', ',')}`;
            } else {
                document.getElementById(`total_${index}`).textContent = 'R$ 0,00';
            }
        });
        
        document.getElementById('sale-total').textContent = `R$ ${total.toFixed(2).replace('.', ',')}`;
    }
});