/**
 * Hotel Exotic — Premium Main JavaScript
 */

document.addEventListener('DOMContentLoaded', function() {
    // 1. Sticky Navbar on Scroll
    const navbar = document.querySelector('.navbar-custom');
    window.addEventListener('scroll', function() {
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    });

    // 2. Dark Mode Toggle
    const themeBtn = document.getElementById('theme-toggle');
    if (themeBtn) {
        // Load preference
        const currentMode = localStorage.getItem('theme');
        if (currentMode === 'dark') {
            document.body.classList.add('dark-mode');
            themeBtn.innerHTML = '<i class="bi bi-sun-fill"></i>';
        }

        themeBtn.addEventListener('click', function() {
            document.body.classList.toggle('dark-mode');
            let theme = 'light';
            if (document.body.classList.contains('dark-mode')) {
                theme = 'dark';
                themeBtn.innerHTML = '<i class="bi bi-sun-fill"></i>';
            } else {
                themeBtn.innerHTML = '<i class="bi bi-moon-stars-fill"></i>';
            }
            localStorage.setItem('theme', theme);

            // Send dynamic profile change if logged in
            fetch('/dashboard/profile/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRFToken': getCookie('csrftoken'),
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: `dark_mode=${theme === 'dark' ? 'True' : 'False'}`
            }).catch(err => console.log('Error updating theme preference online.'));
        });
    }

    // 3. Back to Top Button
    const backToTop = document.getElementById('back-to-top');
    if (backToTop) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 400) {
                backToTop.style.display = 'flex';
            } else {
                backToTop.style.display = 'none';
            }
        });
        backToTop.addEventListener('click', function() {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    // 4. Counter Animation for Statistics Section
    const counterElements = document.querySelectorAll('.counter-value');
    if (counterElements.length > 0) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const target = parseInt(entry.target.getAttribute('data-target'));
                    let count = 0;
                    const speed = target / 100;
                    const updateCount = () => {
                        if (count < target) {
                            count += Math.ceil(speed);
                            entry.target.innerText = Math.min(count, target);
                            setTimeout(updateCount, 15);
                        } else {
                            entry.target.innerText = target;
                        }
                    };
                    updateCount();
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.5 });

        counterElements.forEach(counter => observer.observe(counter));
    }
});

// Helper: Get Cookie for CSRF
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
