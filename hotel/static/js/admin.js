/**
 * Hotel Exotic — Admin Dashboard Charting & Operations Controller
 */

document.addEventListener('DOMContentLoaded', function() {
    // 1. Charting Initialization
    const revenueCtx = document.getElementById('revenueChart');
    const occupancyCtx = document.getElementById('occupancyChart');

    if (revenueCtx) {
        const labels = JSON.parse(revenueCtx.getAttribute('data-labels') || '[]');
        const values = JSON.parse(revenueCtx.getAttribute('data-values') || '[]');
        
        new Chart(revenueCtx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Revenue (₹)',
                    data: values,
                    borderColor: '#d4af37',
                    backgroundColor: 'rgba(212, 175, 55, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: { color: 'rgba(255,255,255,0.05)' }
                    }
                }
            }
        });
    }

    if (occupancyCtx) {
        const rawData = JSON.parse(occupancyCtx.getAttribute('data-status') || '{}');
        const labels = Object.keys(rawData);
        const values = Object.values(rawData);

        new Chart(occupancyCtx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: values,
                    backgroundColor: [
                        '#1e3a8a', '#d4af37', '#6b7280', '#dc2626', '#10b981', '#3b82f6'
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });
    }

    // 2. Admin Quick Status Action
    const statusSelects = document.querySelectorAll('.booking-status-select');
    statusSelects.forEach(select => {
        select.addEventListener('change', function() {
            const bookingId = this.getAttribute('data-booking-id');
            const newStatus = this.value;

            fetch(`/admin-dashboard/bookings/${bookingId}/update/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRFToken': getCookie('csrftoken'),
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: `status=${newStatus}`
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    showToast(data.message, 'success');
                } else {
                    showToast('Failed to update status.', 'danger');
                }
            });
        });
    });
});
