/**
 * Hotel Exotic — AJAX Functionality Engine
 */

// Global helper for premium toast messages
function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    if (!container) return; // Fallback if container missing
    
    const toast = document.createElement('div');
    const isError = type === 'danger' || type === 'error';
    const icon = isError ? '<i class="bi bi-exclamation-triangle-fill text-danger fs-5"></i>' : '<i class="bi bi-check-circle-fill text-success fs-5"></i>';
    
    toast.className = `custom-toast ${isError ? 'error-toast' : ''}`;
    toast.innerHTML = `
        ${icon}
        <div>
            <strong class="d-block font-body">${isError ? 'Error' : 'Success'}</strong>
            <span class="text-muted small">${message}</span>
        </div>
        <button type="button" class="btn-close ms-auto" aria-label="Close"></button>
    `;
    
    container.appendChild(toast);
    
    // Setup close button
    toast.querySelector('.btn-close').addEventListener('click', () => {
        toast.style.animation = 'slideInRight 0.4s reverse forwards';
        setTimeout(() => toast.remove(), 400);
    });
    
    // Auto remove after 4 seconds
    setTimeout(() => {
        if (document.body.contains(toast)) {
            toast.style.animation = 'slideInRight 0.4s reverse forwards';
            setTimeout(() => toast.remove(), 400);
        }
    }, 4000);
}

// 1. AJAX Room Search & Filtering
const filterForm = document.getElementById('room-filter-form');
if (filterForm) {
    const searchInputs = filterForm.querySelectorAll('input, select');
    searchInputs.forEach(input => {
        input.addEventListener('change', fetchFilteredRooms);
        if (input.type === 'text') {
            input.addEventListener('keyup', debounce(fetchFilteredRooms, 500));
        }
    });

    function fetchFilteredRooms() {
        const formData = new FormData(filterForm);
        const params = new URLSearchParams(formData).toString();
        const roomsContainer = document.getElementById('rooms-listing-container');
        
        // Show Skeleton / Loader
        if (roomsContainer) {
            roomsContainer.innerHTML = `
                <div class="col-12 text-center py-5">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                </div>
            `;
        }

        fetch(`/rooms/?${params}`, {
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                roomsContainer.innerHTML = data.html;
                document.getElementById('pagination-container').innerHTML = data.pagination;
                document.getElementById('total-rooms-count').innerText = data.total;
                setupWishlistButtons(); // rebind events
            }
        })
        .catch(err => console.error('Filter Error:', err));
    }
}

// 2. AJAX Wishlist Toggler
function setupWishlistButtons() {
    const wishlistBtns = document.querySelectorAll('.wishlist-toggle');
    wishlistBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const roomId = this.getAttribute('data-room-id');
            const icon = this.querySelector('i');
            
            fetch('/api/wishlist/toggle/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken'),
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: JSON.stringify({ room_id: roomId })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    showToast(data.message, 'success');
                    if (data.added) {
                        icon.className = 'bi bi-heart-fill text-danger';
                    } else {
                        icon.className = 'bi bi-heart';
                    }
                } else {
                    showToast(data.message || 'Please log in to manage your wishlist.', 'warning');
                }
            });
        });
    });
}
document.addEventListener('DOMContentLoaded', setupWishlistButtons);

// 3. AJAX Contact Form Submission
const contactForm = document.getElementById('contact-form');
if (contactForm) {
    contactForm.addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        
        fetch('/contact/', {
            method: 'POST',
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                showToast(data.message, 'success');
                contactForm.reset();
            } else {
                showToast('Please correct the validation errors.', 'danger');
            }
        });
    });
}

// 4. AJAX Login Form Submission
const loginForm = document.getElementById('ajax-login-form');
if (loginForm) {
    loginForm.addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        
        fetch('/login/', {
            method: 'POST',
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                showToast(data.message, 'success');
                setTimeout(() => window.location.href = data.redirect, 1000);
            } else {
                showToast(data.message, 'danger');
            }
        });
    });
}

// 5. AJAX Registration Form
const registerForm = document.getElementById('ajax-register-form');
if (registerForm) {
    registerForm.addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        
        // Clear old errors
        this.querySelectorAll('.form-error').forEach(el => el.remove());
        this.querySelectorAll('.is-invalid').forEach(el => el.classList.remove('is-invalid'));
        
        fetch('/register/', {
            method: 'POST',
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                showToast(data.message, 'success');
                setTimeout(() => window.location.href = data.redirect, 1000);
            } else {
                showToast(data.message, 'danger');
                if (data.errors) {
                    for (const [field, errorMsg] of Object.entries(data.errors)) {
                        const input = registerForm.querySelector(`[name="${field}"]`);
                        if (input) {
                            input.classList.add('is-invalid');
                            const errorDiv = document.createElement('div');
                            errorDiv.className = 'form-error font-body mt-1';
                            errorDiv.innerHTML = `<i class="bi bi-exclamation-circle me-1"></i>${errorMsg}`;
                            input.parentNode.appendChild(errorDiv);
                        }
                    }
                }
            }
        });
    });
}

// Debounce helper function
function debounce(func, wait) {
    let timeout;
    return function(...args) {
        clearTimeout(timeout);
        timeout = setTimeout(() => func.apply(this, args), wait);
    };
}
