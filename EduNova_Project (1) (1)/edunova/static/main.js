document.addEventListener('DOMContentLoaded', () => {
  // Soft dismiss flash messages after a short delay.
  document.querySelectorAll('.flash').forEach((flash) => {
    window.setTimeout(() => { flash.classList.add('fade-out'); }, 4500);
  });
  // Prevent accidental empty search submissions.
  const search = document.querySelector('.search-box input');
  if (search) search.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') search.value = '';
  });
});
