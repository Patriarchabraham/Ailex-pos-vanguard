
// AILEX Generated — Shared JS
document.addEventListener('DOMContentLoaded', () => {
  // Mobile nav toggle
  const ham = document.querySelector('.hamburger');
  const links = document.querySelector('.nav-links');
  if (ham && links) {
    ham.addEventListener('click', () => links.classList.toggle('open'));
    document.addEventListener('click', e => {
      if (!ham.contains(e.target) && !links.contains(e.target))
        links.classList.remove('open');
    });
  }

  // Active nav link
  const current = location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav-links a').forEach(a => {
    if (a.getAttribute('href') === current) a.classList.add('active');
  });

  // Scroll animations
  const observer = new IntersectionObserver(entries => {
    entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible'); });
  }, { threshold: 0.1 });
  document.querySelectorAll('[data-animate]').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(20px)';
    el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
    observer.observe(el);
  });

  // Add visible style
  const style = document.createElement('style');
  style.textContent = '[data-animate].visible { opacity: 1 !important; transform: none !important; }';
  document.head.appendChild(style);

  // Smooth counter animation
  document.querySelectorAll('[data-count]').forEach(el => {
    const target = parseInt(el.dataset.count);
    const duration = 2000;
    const step = target / (duration / 16);
    let current = 0;
    const timer = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = Math.floor(current).toLocaleString() + (el.dataset.suffix || '');
      if (current >= target) clearInterval(timer);
    }, 16);
  });

  // Form handling
  document.querySelectorAll('form[data-ailex]').forEach(form => {
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const btn = form.querySelector('[type=submit]');
      const orig = btn?.textContent;
      if (btn) { btn.textContent = 'Sending…'; btn.disabled = true; }
      await new Promise(r => setTimeout(r, 1500));
      form.innerHTML = '<div style="text-align:center;padding:40px;color:var(--primary)"><h3>✓ Message sent!</h3><p>We will get back to you soon.</p></div>';
    });
  });
});
