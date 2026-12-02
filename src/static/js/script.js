document.addEventListener("DOMContentLoaded", function () {
  const navbar = document.getElementById("mainNav");

  function updateNavbar() {
    if (!navbar) return;
    // Scrolled down -> solid background & shrink; at the top -> transparent
    navbar.classList.toggle("scrolled", window.scrollY > 50);
  }

  // Apply the right state on load too, e.g. after a refresh or hash navigation
  updateNavbar();
  window.addEventListener("scroll", updateNavbar, { passive: true });
  window.addEventListener("load", updateNavbar);
  window.addEventListener("pageshow", updateNavbar);

  // year for the footer.updates automatically!
  const yearSpan = document.getElementById("current-year");
  if (yearSpan) {
    yearSpan.textContent = new Date().getFullYear();
  }
});
