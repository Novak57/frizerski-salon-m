const nav = document.getElementById("nav");
const toggle = document.querySelector(".nav__toggle");
const drawer = document.getElementById("drawer");
const year = document.getElementById("year");
const lightbox = document.getElementById("lightbox");
const lightboxImg = lightbox.querySelector("img");
const lightboxCount = lightbox.querySelector(".lightbox__count");
const behind = [document.getElementById("sadrzaj"), document.querySelector(".footer")];

year.textContent = new Date().getFullYear();

/* ---------- Mobile menu ---------- */

const setOpen = (open, { returnFocus = false } = {}) => {
  const wasOpen = !drawer.hidden;
  drawer.hidden = !open;
  drawer.classList.toggle("is-open", open);
  nav.classList.toggle("is-open", open);
  toggle.setAttribute("aria-expanded", String(open));
  toggle.setAttribute("aria-label", open ? "Zatvori izbornik" : "Otvori izbornik");
  document.body.style.overflow = open ? "hidden" : "";
  // Keep keyboard and screen-reader focus inside the open menu.
  behind.forEach((el) => el && (el.inert = open));
  if (open && !wasOpen) drawer.querySelector("a")?.focus({ preventScroll: true });
  if (!open && wasOpen && returnFocus) toggle.focus({ preventScroll: true });
};

setOpen(false);

toggle.addEventListener("click", () => setOpen(drawer.hidden));

window.matchMedia("(min-width: 1100px)").addEventListener("change", (event) => {
  if (event.matches) setOpen(false);
});

drawer.querySelectorAll("a").forEach((link) => {
  link.addEventListener("click", () => setOpen(false));
});

document.addEventListener("keydown", (event) => {
  if (drawer.hidden) return;
  if (event.key === "Escape") {
    setOpen(false, { returnFocus: true });
    return;
  }
  if (event.key !== "Tab") return;
  const items = [toggle, ...drawer.querySelectorAll("a")];
  const first = items[0];
  const last = items[items.length - 1];
  if (event.shiftKey && document.activeElement === first) {
    event.preventDefault();
    last.focus();
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault();
    first.focus();
  }
});

/* ---------- Header state + current section ---------- */

const onScroll = () => {
  nav.classList.toggle("is-scrolled", window.scrollY > 24);
};

window.addEventListener("scroll", onScroll, { passive: true });
onScroll();

const navLinks = [...document.querySelectorAll(".nav__links a")];

if ("IntersectionObserver" in window) {
  const spy = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        const id = `#${entry.target.id}`;
        navLinks.forEach((a) => {
          if (a.getAttribute("href") === id) a.setAttribute("aria-current", "true");
          else a.removeAttribute("aria-current");
        });
      });
    },
    { rootMargin: "-45% 0px -50% 0px" }
  );
  document.querySelectorAll("main > section[id]").forEach((section) => spy.observe(section));

  /* ---------- Reveal on scroll ---------- */

  const io = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-in");
          io.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.06, rootMargin: "0px 0px -4% 0px" }
  );
  document.querySelectorAll(".reveal").forEach((el, i) => {
    el.style.transitionDelay = `${(i % 4) * 70}ms`;
    io.observe(el);
  });
} else {
  document.querySelectorAll(".reveal").forEach((el) => el.classList.add("is-in"));
}

/* ---------- Gallery lightbox ---------- */

const items = [...document.querySelectorAll(".gallery__item")];
let current = 0;

const show = (index) => {
  current = (index + items.length) % items.length;
  const button = items[current];
  lightboxImg.removeAttribute("src");
  lightboxImg.src = button.dataset.src;
  lightboxImg.alt = button.querySelector("img").alt;
  lightboxCount.textContent = `${current + 1} / ${items.length}`;
};

items.forEach((button, index) => {
  button.addEventListener("click", () => {
    show(index);
    lightbox.showModal();
  });
});

lightbox.querySelector(".lightbox__close").addEventListener("click", () => lightbox.close());
lightbox.querySelector(".lightbox__nav--prev").addEventListener("click", () => show(current - 1));
lightbox.querySelector(".lightbox__nav--next").addEventListener("click", () => show(current + 1));

lightbox.addEventListener("click", (event) => {
  if (event.target === lightbox) lightbox.close();
});

lightbox.addEventListener("keydown", (event) => {
  if (event.key === "ArrowLeft") show(current - 1);
  if (event.key === "ArrowRight") show(current + 1);
});

lightbox.addEventListener("close", () => items[current]?.focus({ preventScroll: true }));

let touchX = null;
lightbox.addEventListener("touchstart", (event) => {
  touchX = event.touches[0].clientX;
}, { passive: true });
lightbox.addEventListener("touchend", (event) => {
  if (touchX === null) return;
  const dx = event.changedTouches[0].clientX - touchX;
  touchX = null;
  if (Math.abs(dx) > 45) show(current + (dx < 0 ? 1 : -1));
}, { passive: true });

/* ---------- Hero preview switcher (ukloniti prije objave) ---------- */

const hero = document.getElementById("pocetak");
const heroButtons = [...document.querySelectorAll("[data-set-hero]")];
const heroVariants = heroButtons.map((b) => b.dataset.setHero);

const setHero = (variant) => {
  if (!heroVariants.includes(variant)) variant = "b";
  hero.dataset.hero = variant;
  heroButtons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.setHero === variant)));
  try { localStorage.setItem("salon-hero-ab", variant); } catch {}
  const url = new URL(window.location.href);
  url.searchParams.set("hero", variant);
  history.replaceState(null, "", url);
};

heroButtons.forEach((b) => b.addEventListener("click", () => setHero(b.dataset.setHero)));

let savedHero = null;
try { savedHero = localStorage.getItem("salon-hero-ab"); } catch {}
setHero(new URLSearchParams(window.location.search).get("hero") || savedHero || "b");

