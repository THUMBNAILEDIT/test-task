console.log("gen_scripts loaded ✅");
window.__GEN_LOADED__ = true;

const BACKEND_URL = "";
const DEV_USER = "test_user_1";
const AUTH_HEADERS = { "X-Dev-User": DEV_USER };

let LAST_REQUEST_ID = null;


let sb = null;


async function initSupabaseClient() {
  console.log("initSupabaseClient...");
  const r = await fetch(`${BACKEND_URL}/config`, { cache: "no-store" });
  console.log("/config status:", r.status);

  if (!r.ok) {
    const t = await r.text().catch(() => "");
    throw new Error(`Failed /config: ${r.status} ${t}`);
  }

  const cfg = await r.json();
  sb = window.supabase.createClient(cfg.supabaseUrl, cfg.supabaseAnonKey);
  console.log("supabase client ready");
}


document.addEventListener("DOMContentLoaded", async () => {
  console.log("DOM ready");

  try {
    await initSupabaseClient();
  } catch (e) {
    console.error("Init failed:", e);
    return;
  }


  const form = document.getElementById("form");
  const msg = document.getElementById("msg");
  const gallery = document.getElementById("gallery");
  const galleries = document.querySelectorAll("#gallery");

  if (galleries.length !== 1) {
    console.error("Expected exactly 1 #gallery, found:", galleries.length);
  }


  const toggleRefs = document.getElementById("toggleRefs");
  const refsBlock = document.getElementById("refsBlock");

  const prevBtn = document.getElementById("prevBtn");
  const nextBtn = document.getElementById("nextBtn");

  const modal = document.getElementById("modal");
  const modalImg = document.getElementById("modalImg");
  const modalClose = document.getElementById("modalClose");
  const modalX = document.getElementById("modalX");

  if (!form || !msg || !gallery || !toggleRefs || !refsBlock || !modal || !modalImg) {
    console.error("Critical DOM elements not found. Check generation.html ids.");
    return;
  }


  function setRefsOpen(open) {
    toggleRefs.setAttribute("aria-expanded", open ? "true" : "false");
    toggleRefs.textContent = open ? "– Hide references" : "+ Add references";
    refsBlock.classList.toggle("refs--hidden", !open);
  }

  function refsHasValue() {
    const v1 = document.getElementById("img1")?.value?.trim();
    const v2 = document.getElementById("img2")?.value?.trim();
    const v3 = document.getElementById("img3")?.value?.trim();
    return Boolean(v1 || v2 || v3);
  }

  toggleRefs.addEventListener("click", () => {
    const isOpen = toggleRefs.getAttribute("aria-expanded") === "true";
    setRefsOpen(!isOpen);
  });

  setRefsOpen(false);


  function openModal(url) {
    modalImg.src = url;
    modal.setAttribute("aria-hidden", "false");
  }

  function closeModal() {
    modal.setAttribute("aria-hidden", "true");
    modalImg.src = "";
  }

  modalClose.addEventListener("click", closeModal);
  modalX.addEventListener("click", closeModal);
  window.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeModal();
  });

  /* =========================
     Cards / Rendering
     ========================= */

  function renderCard(item) {
  if (!gallery || !item || !item.id) return;

  const id = String(item.id);
  const status = String(item.status || "unknown");
  const prompt = String(item.prompt || "");
  const imageUrl = item.image_url ? String(item.image_url) : "";
  const errorText = item.error ? String(item.error) : "";

  // Badge classes
  const badgeClass =
    status === "ready"
      ? "badge badge--ready"
      : status === "in_progress"
        ? "badge badge--progress"
        : status === "failed"
          ? "badge badge--failed"
          : "badge";

  // --- Build card element
  const card = document.createElement("article");
  card.className = "card";
  card.dataset.id = id;

  // Meta row
  const meta = document.createElement("div");
  meta.className = "card__meta";

  const badge = document.createElement("span");
  badge.className = badgeClass;
  badge.textContent = status;

  const shortId = document.createElement("span");
  shortId.className = "badge";
  shortId.textContent = `#${id.slice(0, 8)}`;

  meta.appendChild(badge);
  meta.appendChild(shortId);

  // Prompt
  const promptEl = document.createElement("div");
  promptEl.className = "card__prompt";
  promptEl.title = prompt;
  promptEl.textContent = prompt;

  // Frame
  const frame = document.createElement("div");
  frame.className = "frame";

  // Media area
  if (status === "ready" && imageUrl) {
    const media = document.createElement("div");
    media.className = "media";

    const img = document.createElement("img");
    img.src = imageUrl;
    img.alt = "Generated image";
    img.dataset.full = imageUrl;

    const actions = document.createElement("div");
    actions.className = "media__actions";

    const btnOpen = document.createElement("button");
    btnOpen.type = "button";
    btnOpen.className = "media__btn";
    btnOpen.dataset.open = imageUrl;
    btnOpen.textContent = "Open";

    const btnCopy = document.createElement("button");
    btnCopy.type = "button";
    btnCopy.className = "media__btn";
    btnCopy.dataset.copy = imageUrl;
    btnCopy.textContent = "Copy";

    const btnDl = document.createElement("button");
    btnDl.type = "button";
    btnDl.className = "media__btn";
    btnDl.dataset.dl = imageUrl;
    btnDl.textContent = "Download";

    actions.appendChild(btnOpen);
    actions.appendChild(btnCopy);
    actions.appendChild(btnDl);

    media.appendChild(img);
    media.appendChild(actions);

    frame.appendChild(media);
  } else if (status === "failed") {
    const failedBox = document.createElement("div");
    failedBox.className = "failed";

    const failedTitle = document.createElement("div");
    failedTitle.className = "failed__title";
    failedTitle.textContent = "Failed";

    const failedMsg = document.createElement("div");
    failedMsg.className = "failed__msg";
    failedMsg.textContent = errorText || "Unknown error";

    failedBox.appendChild(failedTitle);
    failedBox.appendChild(failedMsg);

    frame.appendChild(failedBox);
  } else {
    // in_progress / unknown
    const skeleton = document.createElement("div");
    skeleton.className = "skeleton";

    const hint = document.createElement("div");
    hint.className = "skeleton__hint";
    hint.textContent = "Generating…";

    skeleton.appendChild(hint);
    frame.appendChild(skeleton);
  }

  // Assemble card
  card.appendChild(meta);
  card.appendChild(promptEl);
  card.appendChild(frame);

  // --- Replace or insert
  const existing = gallery.querySelector(`[data-id="${CSS.escape(id)}"]`);
  if (existing) {
    existing.replaceWith(card);
  } else {
    gallery.prepend(card);
  }
}

  /* =========================
     History
     ========================= */

  async function loadHistory() {
    const r = await fetch(`${BACKEND_URL}/history?limit=50`, {
  headers: AUTH_HEADERS,
  cache: "no-store",
  });

    if (!r.ok) {
      console.error("history failed:", r.status, await r.text().catch(() => ""));
      return;
    }

    const data = await r.json();

    msg.textContent = "Запит прийнято. Очікую результат…";

    const items = data.items || [];
    for (const item of items) renderCard(item);
  }

  /* =========================
     Realtime
     ========================= */

  function subscribeRealtime() {
  if (!sb) {
    console.warn("Supabase client not ready");
    return;
  }

  return sb
    .channel("generations-live")
    .on(
      "postgres_changes",
      { event: "INSERT", schema: "public", table: "generations" },
      (payload) => {
        renderCard(payload.new);
      }
    )
    .on(
      "postgres_changes",
      { event: "UPDATE", schema: "public", table: "generations" },
      (payload) => {
        const row = payload.new;
        renderCard(row);

        if (LAST_REQUEST_ID && String(row.id) === LAST_REQUEST_ID) {
          if (row.status === "ready") {
            msg.textContent = "Готово";
          } else if (row.status === "failed") {
            msg.textContent = "Помилка: " + (row.error || "unknown");
          }
        }
      }
    )
    .subscribe((status) => {
      console.log("Realtime channel status:", status);
    });
}


  /* =========================
     Slider controls
     ========================= */

  function scrollByCard(dir) {
    const card = gallery.querySelector(".card");
    const step = card ? card.getBoundingClientRect().width + 14 : 420;
    gallery.scrollBy({ left: dir * step, behavior: "smooth" });
  }

  prevBtn?.addEventListener("click", () => scrollByCard(-1));
  nextBtn?.addEventListener("click", () => scrollByCard(1));

  /* =========================
     Media actions (delegated)
     ========================= */

  gallery.addEventListener("click", async (e) => {
    const btn = e.target.closest("button");
    const img = e.target.closest("img[data-full]");

    if (img?.dataset?.full) {
      openModal(img.dataset.full);
      return;
    }
    if (!btn) return;

    if (btn.dataset.open) {
      openModal(btn.dataset.open);
      return;
    }

    if (btn.dataset.copy) {
      try {
        await navigator.clipboard.writeText(btn.dataset.copy);
        const old = btn.textContent;
        btn.textContent = "Copied!";
        setTimeout(() => (btn.textContent = old), 1200);
      } catch (err) {
        console.warn("Clipboard copy failed:", err);
      }
      return;
    }

    if (btn.dataset.dl) {
      const a = document.createElement("a");
      a.href = btn.dataset.dl;
      a.download = "image.png";
      document.body.appendChild(a);
      a.click();
      a.remove();
    }
  });

  /* =========================
     Submit handler
     ========================= */

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    msg.textContent = "";

    const prompt = document.getElementById("prompt")?.value?.trim() ?? "";
    const img1 = document.getElementById("img1")?.value?.trim() ?? "";
    const img2 = document.getElementById("img2")?.value?.trim() ?? "";
    const img3 = document.getElementById("img3")?.value?.trim() ?? "";

    if (refsHasValue()) setRefsOpen(true);

    if (!prompt) {
      msg.textContent = "Prompt обовʼязковий";
      return;
    }

    const urls = [img1, img2, img3].filter(Boolean);
    const bad = urls.find((u) => !isValidUrl(u));
    if (bad) {
      msg.textContent = `Некоректний URL: ${bad}`;
      return;
    }

    const fd = new FormData();
    fd.append("prompt", prompt);
    if (img1) fd.append("img1", img1);
    if (img2) fd.append("img2", img2);
    if (img3) fd.append("img3", img3);

    msg.textContent = "Генерую…";

    let r;
try {
  r = await fetch(`${BACKEND_URL}/generate_async`, {
    method: "POST",
    headers: AUTH_HEADERS,
    body: fd,
  });
} catch (err) {
  msg.textContent = `Помилка мережі: ${String(err)}`;
  return;
}


    const data = await r.json().catch(() => ({}));
    if (!data?.id) {
      msg.textContent = "Помилка: бекенд не повернув id";
      return;
    }

    renderCard({ id: data.id, prompt, status: "in_progress", image_url: null });
    msg.textContent = "Запит прийнято. Очікую результат…";
  });

  /* =========================
     Boot
     ========================= */
  await loadHistory();
  subscribeRealtime();
});
