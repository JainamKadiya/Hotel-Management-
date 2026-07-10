/**
 * Hotel Exotic — Booking Form Calculator
 */

document.addEventListener('DOMContentLoaded', function() {
    const checkInInput = document.getElementById('check-in-date');
    const checkOutInput = document.getElementById('check-out-date');
    const couponInput = document.querySelector('input[name="coupon_code"]');
    const applyCouponBtn = document.getElementById('apply-coupon-btn');
    
    const totalNightsLabel = document.getElementById('calc-total-nights');
    const roomPriceLabel = document.getElementById('calc-room-price');
    const subtotalLabel = document.getElementById('calc-subtotal');
    const taxLabel = document.getElementById('calc-tax');
    const discountLabel = document.getElementById('calc-discount');
    const grandTotalLabel = document.getElementById('calc-grand-total');

    if (!checkInInput || !checkOutInput) return;

    // Set today as minimum check-in date
    const today = new Date().toISOString().split('T')[0];
    checkInInput.min = today;
    
    checkInInput.addEventListener('change', function() {
        checkOutInput.min = this.value;
        calculatePricing();
    });

    checkOutInput.addEventListener('change', calculatePricing);
    if (applyCouponBtn) {
        applyCouponBtn.addEventListener('click', calculatePricing);
    }

    function calculatePricing() {
        const checkIn = checkInInput.value;
        const checkOut = checkOutInput.value;
        const coupon = couponInput ? couponInput.value.trim() : '';
        const roomId = document.getElementById('booking-room-id').value;

        if (!checkIn || !checkOut) return;

        fetch(`/api/rooms/calculate-price/?room_id=${roomId}&check_in=${checkIn}&check_out=${checkOut}&coupon=${coupon}`)
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                if (totalNightsLabel) totalNightsLabel.innerText = data.total_nights;
                if (roomPriceLabel) roomPriceLabel.innerText = '₹' + data.room_price.toLocaleString('en-IN');
                if (subtotalLabel) subtotalLabel.innerText = '₹' + data.subtotal.toLocaleString('en-IN');
                if (taxLabel) taxLabel.innerText = '₹' + data.tax.toLocaleString('en-IN');
                if (discountLabel) {
                    discountLabel.innerText = '₹' + data.discount.toLocaleString('en-IN');
                    if (data.discount > 0) {
                        discountLabel.parentElement.classList.remove('d-none');
                    } else {
                        discountLabel.parentElement.classList.add('d-none');
                    }
                }
                if (grandTotalLabel) grandTotalLabel.innerText = '₹' + data.grand_total.toLocaleString('en-IN');
            }
        });
    }
});
