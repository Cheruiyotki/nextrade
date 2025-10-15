// Main JavaScript functionality
document.addEventListener('DOMContentLoaded', function() {
    // Add hover effect to feature cards
    const featureCards = document.querySelectorAll('.feature-card');
    featureCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-10px)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
    
    // Add animation to the start trading button
    const startTradingBtn = document.querySelector('.start-trading');
    if (startTradingBtn) {
        startTradingBtn.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-3px)';
            this.style.boxShadow = '0 0 30px rgba(0, 212, 255, 0.8)';
        });
        
        startTradingBtn.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
            this.style.boxShadow = '0 0 20px rgba(0, 212, 255, 0.5)';
        });
    }

    // Trading functionality
    initializeTrading();
});

function initializeTrading() {
    // Quantity calculation for trading forms
    document.querySelectorAll('.calculate-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const card = this.closest('.asset-card');
            const quantity = card.querySelector('.quantity-input').value;
            const price = parseFloat(card.querySelector('.asset-price').textContent.replace('$', ''));
            const total = quantity * price;
            
            card.querySelector('.total-display').textContent = `Total: $${total.toFixed(2)}`;
        });
    });

    // Buy asset functionality
    document.querySelectorAll('.buy-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const card = this.closest('.asset-card');
            const assetId = card.dataset.assetId;
            const quantity = card.querySelector('.quantity-input').value;
            
            if (!quantity || quantity <= 0) {
                alert('Please enter a valid quantity');
                return;
            }

            fetch('/api/buy-asset', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    asset_id: assetId,
                    quantity: quantity
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    alert(data.message);
                    // Reset form
                    card.querySelector('.quantity-input').value = '';
                    card.querySelector('.total-display').textContent = 'Total: $0.00';
                    // Reload user assets if on a trading page
                    if (typeof updateUserAssets === 'function') {
                        updateUserAssets();
                    }
                } else {
                    alert('Error: ' + data.message);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('An error occurred while processing your request');
            });
        });
    });

    // Sell asset functionality
    document.querySelectorAll('.sell-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const card = this.closest('.asset-card');
            const assetId = card.dataset.assetId;
            const quantity = card.querySelector('.quantity-input').value;
            
            if (!quantity || quantity <= 0) {
                alert('Please enter a valid quantity');
                return;
            }

            fetch('/api/sell-asset', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    asset_id: assetId,
                    quantity: quantity
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    alert(data.message);
                    // Reset form
                    card.querySelector('.quantity-input').value = '';
                    card.querySelector('.total-display').textContent = 'Total: $0.00';
                    // Reload user assets if on a trading page
                    if (typeof updateUserAssets === 'function') {
                        updateUserAssets();
                    }
                } else {
                    alert('Error: ' + data.message);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('An error occurred while processing your request');
            });
        });
    });
}

// Function to update user assets display
function updateUserAssets() {
    fetch('/api/user-assets')
        .then(response => response.json())
        .then(assets => {
            const assetsTable = document.querySelector('.assets-table tbody');
            if (assetsTable) {
                assetsTable.innerHTML = '';
                
                if (assets.length === 0) {
                    assetsTable.innerHTML = '<tr><td colspan="5" style="text-align: center; color: #a0d2ff;">No assets found</td></tr>';
                    return;
                }
                
                assets.forEach(asset => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${asset.name}</td>
                        <td>${asset.symbol}</td>
                        <td>$${asset.price.toFixed(2)}</td>
                        <td>${asset.quantity.toFixed(4)}</td>
                        <td>$${asset.total_value.toFixed(2)}</td>
                    `;
                    assetsTable.appendChild(row);
                });
            }
        })
        .catch(error => {
            console.error('Error fetching user assets:', error);
        });
}

// Auto-hide flash messages after 5 seconds
setTimeout(() => {
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(message => {
        message.style.opacity = '0';
        setTimeout(() => {
            message.remove();
        }, 300);
    });
}, 5000);