// animations.js - УЛУЧШЕННАЯ ВЕРСИЯ
class SmoothAnimations {
    constructor() {
        this.init();
    }

    init() {
        this.initPreloader();
        this.initScrollAnimations();
        this.initNavigation();
        this.initCounters();
        this.initInteractiveElements();
        this.initProgressBar();
        this.initParallax();
        this.initLazyLoading();
        this.initPageTransitions();
        console.log('🚀 SmoothAnimations initialized');
    }

    // 🔥 ПРЕЛОАДЕР
    initPreloader() {
        window.addEventListener('load', () => {
            const loader = document.getElementById('globalLoading');
            if (loader) {
                setTimeout(() => {
                    loader.style.opacity = '0';
                    setTimeout(() => {
                        loader.style.display = 'none';
                    }, 600);
                }, 800);
            }
        });

        // Если страница уже загружена
        if (document.readyState === 'complete') {
            const loader = document.getElementById('globalLoading');
            if (loader) {
                loader.style.display = 'none';
            }
        }
    }

    // 🔥 АНИМАЦИИ ПРИ СКРОЛЛЕ
    initScrollAnimations() {
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('animated');

                    // Добавляем задержки для дочерних элементов
                    const children = entry.target.querySelectorAll('.fade-in-up, .fade-in-left, .fade-in-right');
                    children.forEach((child, index) => {
                        child.style.animationDelay = `${index * 0.1}s`;
                    });
                }
            });
        }, observerOptions);

        // Наблюдаем за всеми анимируемыми элементами
        document.querySelectorAll('.fade-in-up, .fade-in-left, .fade-in-right, .service-card').forEach(el => {
            observer.observe(el);
        });
    }

    // 🔥 УМНАЯ НАВИГАЦИЯ
    initNavigation() {
        const navbar = document.querySelector('.navbar');
        const heroSection = document.querySelector('.hero-section');

        if (heroSection) {
            window.addEventListener('scroll', () => {
                const scrollPosition = window.scrollY;
                const heroHeight = heroSection.offsetHeight;

                if (scrollPosition > heroHeight - 100) {
                    navbar.classList.add('scrolled');
                } else {
                    navbar.classList.remove('scrolled');
                }

                // Параллакс эффект для героя
                if (scrollPosition < heroHeight) {
                    const scrolled = scrollPosition / heroHeight;
                    heroSection.style.transform = `translateY(${scrolled * 50}px)`;
                }
            });
        }

        // Плавная прокрутка для якорей
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function (e) {
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });
    }

    // 🔥 АНИМИРОВАННЫЕ СЧЕТЧИКИ
    initCounters() {
        const counters = document.querySelectorAll('.counter');

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    this.animateCounter(entry.target);
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.5 });

        counters.forEach(counter => observer.observe(counter));
    }

    animateCounter(element) {
        const target = parseInt(element.getAttribute('data-target'));
        const duration = 2000;
        const step = target / (duration / 16);
        let current = 0;

        const timer = setInterval(() => {
            current += step;
            if (current >= target) {
                element.textContent = target + (element.getAttribute('data-suffix') || '');
                clearInterval(timer);
            } else {
                element.textContent = Math.floor(current);
            }
        }, 16);
    }

    // 🔥 ИНТЕРАКТИВНЫЕ ЭЛЕМЕНТЫ
    initInteractiveElements() {
        // Кнопки
        const buttons = document.querySelectorAll('.btn-animated');
        buttons.forEach(button => {
            button.addEventListener('mouseenter', function() {
                this.style.transform = 'translateY(-3px) scale(1.05)';
            });
            button.addEventListener('mouseleave', function() {
                this.style.transform = 'translateY(0) scale(1)';
            });
        });

        // Карточки
        const cards = document.querySelectorAll('.service-card, .premium-card');
        cards.forEach(card => {
            card.addEventListener('mouseenter', function() {
                this.style.transform = 'translateY(-10px) scale(1.02)';
            });
            card.addEventListener('mouseleave', function() {
                this.style.transform = 'translateY(0) scale(1)';
            });
        });

        // Плавающие кнопки
        const floatingButtons = document.querySelectorAll('.contact-fast');
        floatingButtons.forEach(btn => {
            btn.addEventListener('mouseenter', function() {
                this.style.animation = 'pulse 0.5s ease';
            });
            btn.addEventListener('mouseleave', function() {
                this.style.animation = 'pulse 2s infinite';
            });
        });
    }

    // 🔥 ПРОГРЕСС БАР СКРОЛЛА
    initProgressBar() {
        const progressBar = document.createElement('div');
        progressBar.className = 'progress-container';
        progressBar.innerHTML = '<div class="progress-bar"></div>';
        document.body.appendChild(progressBar);

        window.addEventListener('scroll', () => {
            const winHeight = window.innerHeight;
            const docHeight = document.documentElement.scrollHeight;
            const scrollTop = window.pageYOffset;
            const scrollPercent = (scrollTop / (docHeight - winHeight)) * 100;

            const progress = progressBar.querySelector('.progress-bar');
            progress.style.width = scrollPercent + '%';
        });
    }

    // 🔥 ПАРАЛЛАКС ЭФФЕКТ
    initParallax() {
        window.addEventListener('scroll', () => {
            const scrolled = window.pageYOffset;
            const parallaxElements = document.querySelectorAll('.parallax-element');

            parallaxElements.forEach(element => {
                const speed = element.getAttribute('data-speed') || 0.5;
                element.style.transform = `translateY(${scrolled * speed}px)`;
            });
        });
    }

    // 🔥 ЛЕНИВАЯ ЗАГРУЗКА
    initLazyLoading() {
        const lazyImages = document.querySelectorAll('img[data-src]');

        const imageObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.getAttribute('data-src');
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });

        lazyImages.forEach(img => imageObserver.observe(img));
    }

    // 🔥 ПЛАВНЫЕ ПЕРЕХОДЫ МЕЖДУ СТРАНИЦАМИ
    initPageTransitions() {
        document.addEventListener('click', (e) => {
            const link = e.target.closest('a');
            if (link && link.href && link.target !== '_blank' && !link.href.includes('#')) {
                const href = link.href;

                // Проверяем, ведет ли ссылка на наш сайт
                if (href.includes(window.location.origin)) {
                    e.preventDefault();

                    // Показываем прелоадер
                    const loader = document.getElementById('globalLoading');
                    if (loader) {
                        loader.style.display = 'flex';
                        setTimeout(() => {
                            loader.style.opacity = '1';
                        }, 10);
                    }

                    // Переходим по ссылке
                    setTimeout(() => {
                        window.location.href = href;
                    }, 600);
                }
            }
        });
    }
}

// 🔥 ТАЙМЕР ДЛЯ ПРЕЛОАДЕРА (на всякий случай)
function startLoadingTimer() {
    const loader = document.getElementById('globalLoading');
    if (loader) {
        setTimeout(() => {
            loader.style.opacity = '1';
        }, 10);
    }
}

function stopLoadingTimer() {
    const loader = document.getElementById('globalLoading');
    if (loader) {
        loader.style.opacity = '0';
        setTimeout(() => {
            loader.style.display = 'none';
        }, 600);
    }
}

// 🔥 ИНИЦИАЛИЗАЦИЯ ПРИ ЗАГРУЗКЕ
document.addEventListener('DOMContentLoaded', function() {
    new SmoothAnimations();

    // Запускаем дополнительные анимации
    setTimeout(() => {
        document.body.classList.add('loaded');
    }, 1000);
});

// 🔥 ОБРАБОТЧИКИ ДЛЯ ССЫЛОК
document.addEventListener('click', function(e) {
    if (e.target.matches('a') && e.target.href && !e.target.href.includes('#') && e.target.target !== '_blank') {
        startLoadingTimer();
    }
});

window.addEventListener('load', stopLoadingTimer);

// 🔥 ОБРАБОТКА ОШИБОК ИЗОБРАЖЕНИЙ
document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('img').forEach(img => {
        img.addEventListener('error', function() {
            this.style.display = 'none';
            const placeholder = this.nextElementSibling;
            if (placeholder && placeholder.classList.contains('passport-placeholder')) {
                placeholder.style.display = 'block';
            }
        });
    });
});

// 🔥 ПЛАВНЫЙ СКРОЛЛ ДЛЯ ВСЕХ ЯКОРЕЙ
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// 🔥 ФИКС ДЛЯ SAFARI (webkit)
if (/^((?!chrome|android).)*safari/i.test(navigator.userAgent)) {
    document.documentElement.classList.add('safari');
}

// 🔥 ОПТИМИЗАЦИЯ ПРОИЗВОДИТЕЛЬНОСТИ
let ticking = false;
window.addEventListener('scroll', function() {
    if (!ticking) {
        requestAnimationFrame(function() {
            // Код, который должен выполняться при скролле
            ticking = false;
        });
        ticking = true;
    }
});

console.log('🎯 Smooth Animations loaded successfully!');