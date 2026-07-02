// Scroll reveal
const revealEls = document.querySelectorAll('.reveal');
const observer = new IntersectionObserver((entries) => {
  entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('visible'); } });
}, { threshold: 0.1 });
revealEls.forEach(el => observer.observe(el));

// Count-up animation
function countUp(el, target, duration = 2000) {
  let start = 0;
  const step = target / (duration / 16);
  const timer = setInterval(() => {
    start += step;
    if (start >= target) { start = target; clearInterval(timer); }
    el.textContent = Math.floor(start).toLocaleString('en-IN');
  }, 16);
}
document.querySelectorAll('.count-up').forEach(el => {
  const target = parseInt(el.dataset.target);
  const obs = new IntersectionObserver(entries => {
    if (entries[0].isIntersecting) { countUp(el, target); obs.disconnect(); }
  });
  obs.observe(el);
});

// Auto-dismiss messages
setTimeout(() => {
  document.querySelectorAll('.alert').forEach(a => {
    a.style.transition = 'opacity 0.4s'; a.style.opacity = '0';
    setTimeout(() => a.remove(), 400);
  });
}, 4000);

// Role toggle on register page
function selectRole(role) {
  // update hidden input
  document.getElementById('selected_role').value = role;

  // toggle buttons
  document.getElementById('btnSeeker').classList.toggle('active', role === 'jobseeker');
  document.getElementById('btnEmployer').classList.toggle('active', role === 'employer');

  // update label text
  document.getElementById('roleLabel').textContent =
    role === 'employer' ? 'Employer' : 'Job Seeker';
}
