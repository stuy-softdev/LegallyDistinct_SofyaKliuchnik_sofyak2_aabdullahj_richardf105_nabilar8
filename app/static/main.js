

// collapse the nav into a menu button 
const navToggle = document.querySelector(".nav-toggle");
const nav = document.getElementById("site-nav");
if (navToggle && nav) {
  navToggle.addEventListener("click", () => {
    const open = nav.classList.toggle("open");
    navToggle.setAttribute("aria-expanded", open);
  });
}

// show and hide buttons
document.querySelectorAll(".show-password").forEach((btn) => {
  const field = document.getElementById(btn.dataset.target);
  if (!field) return;
  btn.addEventListener("click", () => {
    const showing = field.type === "text";
    field.type = showing ? "password" : "text";
    btn.textContent = showing ? "Show" : "Hide";
    btn.setAttribute("aria-pressed", !showing);
    field.focus();
  });
});

// stop double submits
document.querySelectorAll(".auth-form").forEach((form) => {
  form.addEventListener("submit", () => {
    const submit = form.querySelector('input[type="submit"]');
    if (submit) submit.disabled = true;
  });
});


window.addEventListener("pageshow", () => {
  document.querySelectorAll('.auth-form input[type="submit"]').forEach((b) => { b.disabled = false; });
});
