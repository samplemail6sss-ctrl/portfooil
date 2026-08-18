document.addEventListener("DOMContentLoaded", function () {

  /* ---------- AOS ---------- */
  if (window.AOS) {
    AOS.init({ duration: 800, once: true, offset: 60, easing: "ease-out-cubic" });
  }

  /* ---------- Navbar scroll state ---------- */
  const nav = document.querySelector(".site-nav");
  const onScroll = () => {
    if (window.scrollY > 30) nav.classList.add("scrolled");
    else nav.classList.remove("scrolled");

    const btt = document.querySelector(".back-to-top");
    if (btt) {
      if (window.scrollY > 500) btt.classList.add("visible");
      else btt.classList.remove("visible");
    }
  };
  window.addEventListener("scroll", onScroll);
  onScroll();

  /* ---------- Mobile nav toggle ---------- */
  const toggle = document.querySelector(".nav-toggle");
  const links = document.querySelector(".nav-links");
  if (toggle && links) {
    toggle.addEventListener("click", () => links.classList.toggle("mobile-open"));
  }

  /* ---------- Back to top ---------- */
  const btt = document.querySelector(".back-to-top");
  if (btt) {
    btt.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
  }

  /* ---------- Typed.js hero role ---------- */
  const typedEl = document.getElementById("typed-role");
  if (typedEl && window.Typed) {
    new Typed("#typed-role", {
      strings: ["Python Full Stack Developer", "Flask Backend Engineer", "Fresher Software Engineer", "Automation Enthusiast"],
      typeSpeed: 55,
      backSpeed: 30,
      backDelay: 1600,
      loop: true,
    });
  }

  /* ---------- Particles background ---------- */
  if (window.particlesJS && document.getElementById("particles-bg")) {
    particlesJS("particles-bg", {
      particles: {
        number: { value: 55, density: { enable: true, value_area: 900 } },
        color: { value: ["#3b82f6", "#a855f7", "#22d3ee"] },
        shape: { type: "circle" },
        opacity: { value: 0.4, random: true },
        size: { value: 2.5, random: true },
        line_linked: { enable: true, distance: 140, color: "#3b82f6", opacity: 0.15, width: 1 },
        move: { enable: true, speed: 0.8, random: true, out_mode: "out" },
      },
      interactivity: {
        detect_on: "canvas",
        events: { onhover: { enable: true, mode: "grab" }, resize: true },
        modes: { grab: { distance: 140, line_linked: { opacity: 0.3 } } },
      },
      retina_detect: true,
    });
  }

  /* ---------- Hero portrait spotlight / tilt ---------- */
  const frame = document.querySelector(".portrait-frame");
  const visual = document.querySelector(".hero-visual");
  if (frame && visual) {
    visual.addEventListener("mousemove", (e) => {
      const rect = frame.getBoundingClientRect();
      const x = (e.clientX - rect.left) / rect.width - 0.5;
      const y = (e.clientY - rect.top) / rect.height - 0.5;
      frame.style.transform = `rotateY(${x * 10}deg) rotateX(${-y * 10}deg)`;
      frame.classList.add("glow-active");
    });
    visual.addEventListener("mouseleave", () => {
      frame.style.transform = "";
      frame.classList.remove("glow-active");
    });
  }

  /* ---------- Animated skill bars ---------- */
  const skillBars = document.querySelectorAll(".skill-bar-fill");
  if (skillBars.length) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.style.width = entry.target.dataset.value + "%";
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.3 });
    skillBars.forEach((bar) => observer.observe(bar));
  }

  /* ---------- Contact form success micro-animation ---------- */
  const contactForm = document.querySelector(".contact-form");
  if (contactForm) {
    contactForm.addEventListener("submit", () => {
      const btn = contactForm.querySelector('button[type="submit"]');
      if (btn) {
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Sending...';
        btn.disabled = true;
      }
    });
  }

  /* ---------- Auto-dismiss flash messages ---------- */
  document.querySelectorAll(".flash-toast").forEach((el) => {
    setTimeout(() => {
      el.style.opacity = "0";
      setTimeout(() => el.remove(), 400);
    }, 4500);
  });
});
