(() => {
  const EPS = window.AIGODS_EPISODES || [];
  const LINKS = window.AIGODS_LINKS || {};
  const $ = s => document.querySelector(s);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const pad = n => String(n).padStart(2, "0");
  const GLYPH = { Shiva: "ॐ", Ganesha: "ॐ", Krishna: "श्री", Vishnu: "ॐ", Hanuman: "राम", Durga: "ॐ" };

  const MORE_LANGS = [
    ["ta", "தமிழ் · Tamil"], ["kn", "ಕನ್ನಡ · Kannada"], ["ml", "മലയാളം · Malayalam"], ["mr", "मराठी · Marathi"],
    ["bn", "বাংলা · Bengali"], ["gu", "ગુજરાતી · Gujarati"], ["pa", "ਪੰਜਾਬੀ · Punjabi"], ["or", "ଓଡ଼ିଆ · Odia"],
    ["as", "অসমীয়া · Assamese"], ["ne", "नेपाली · Nepali"], ["sa", "संस्कृतम् · Sanskrit"], ["ur", "اردو · Urdu"],
    ["es", "Español · Spanish"], ["fr", "Français · French"], ["de", "Deutsch · German"], ["pt", "Português · Portuguese"],
    ["ru", "Русский · Russian"], ["ar", "العربية · Arabic"], ["id", "Bahasa Indonesia"], ["th", "ไทย · Thai"],
    ["ja", "日本語 · Japanese"], ["ko", "한국어 · Korean"], ["zh-CN", "中文 · Chinese"], ["it", "Italiano · Italian"]
  ];

  let lang = "en";
  try { lang = localStorage.getItem("aigods-lang") || "en"; } catch (e) {}
  if (!["en", "te", "hi"].includes(lang)) lang = "en";
  let current = null, shortIdx = 0;

  // Static bits
  document.querySelectorAll(".subscribe").forEach(a => { if (LINKS.youtube) a.href = LINKS.youtube + "?sub_confirmation=1"; });
  $("#year").textContent = new Date().getFullYear();
  $("#moreLang").insertAdjacentHTML("beforeend", MORE_LANGS.map(([c, n]) => `<option value="${c}">${n}</option>`).join(""));

  const hasMedia = v => v && (v.youtubeId || v.src);
  const shortsReady = ep => ep.shorts.filter(hasMedia).length;

  function card(ep, i) {
    const ready = shortsReady(ep), full = hasMedia(ep.full);
    const thumb = ep.poster
      ? `<img src="${esc(ep.poster)}" alt="" loading="lazy">`
      : `<div class="ph"><span>${GLYPH[ep.deity] || "ॐ"}</span></div>`;
    return `
      <article class="ep-card" style="--h:${ep.hue};--d:${i * 90}ms">
        <a class="thumb" href="#${ep.id}" aria-label="Open episode ${ep.num}">${thumb}<span class="epn">EP ${pad(ep.num)}</span></a>
        <div class="ep-body">
          <p class="deity">${esc(ep.deity)}</p>
          <h3><a href="#${ep.id}">${esc(ep.title.en)}</a></h3>
          <p class="native">${esc(ep.title.te || "")}</p>
          <p class="tagline">${esc(ep.tagline)}</p>
          <div class="ep-actions">
            <a class="btn" href="#${ep.id}"><span class="ico">▶</span>Shorts ${ready ? `(${ready})` : `<span class="badge">Soon</span>`}</a>
            <a class="btn btn-ghost" href="#${ep.id}-full"><span class="ico">▶</span>Full video ${full ? "" : `<span class="badge">Soon</span>`}</a>
          </div>
        </div>
      </article>`;
  }

  $("#episodeList").innerHTML = EPS.map(card).join("");
  $("#epCount").textContent = `${EPS.length} episodes`;

  // Player
  function renderPlayer() {
    const ep = current.ep, isFull = current.mode === "full";
    const v = isFull ? ep.full : ep.shorts[shortIdx];
    const p = $("#player");
    if (v && v.youtubeId) {
      p.innerHTML = `<iframe src="https://www.youtube-nocookie.com/embed/${esc(v.youtubeId)}?rel=0&playsinline=1" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen title="${esc(v.title)}"></iframe>`;
    } else if (v && v.src) {
      p.innerHTML = `<video src="${esc(v.src)}" poster="${esc(v.poster || ep.poster || "")}" controls playsinline loop muted preload="metadata" aria-label="${esc(v.title)}"></video>`;
    } else {
      p.innerHTML = `<div class="ph"><div><div class="glyph">${GLYPH[ep.deity] || "ॐ"}</div><h3>${esc(v ? v.title : ep.title.en)}</h3><p>${isFull ? "The full episode is being made." : "This Short is being made."}<br>Subscribe to see it first.</p></div></div>`;
    }
    $("#shortList").innerHTML = !isFull && ep.shorts.length > 1
      ? ep.shorts.map((s, i) => `<button class="short-pill${i === shortIdx ? " active" : ""}" data-i="${i}">${i + 1}. ${esc(s.title)}</button>`).join("")
      : (!isFull && ep.shorts[0] ? `<p class="small muted">${esc(ep.shorts[0].title)}</p>` : `<p class="small muted">${esc(ep.full.title)}</p>`);
  }
  $("#shortList").addEventListener("click", e => {
    const b = e.target.closest(".short-pill"); if (!b) return;
    shortIdx = +b.dataset.i; renderPlayer();
  });

  // Story
  function renderStory(animate) {
    const ep = current.ep;
    const paras = ep.story[lang] || ep.story.en;
    const box = $("#storyText");
    box.setAttribute("lang", ep.story[lang] ? lang : "en");
    box.innerHTML = paras.map(t => `<p>${esc(t)}</p>`).join("");
    if (animate) { box.classList.remove("fade"); void box.offsetWidth; box.classList.add("fade"); }
    document.querySelectorAll(".lang").forEach(b => b.classList.toggle("active", b.dataset.lang === lang));
    $("#epNative").textContent = lang === "en" ? (ep.title.te || "") : (ep.title[lang] || "");
  }
  $("#langs").addEventListener("click", e => {
    const b = e.target.closest(".lang"); if (!b) return;
    lang = b.dataset.lang;
    try { localStorage.setItem("aigods-lang", lang); } catch (err) {}
    $("#moreLang").value = ""; $("#translateNote").hidden = true;
    renderStory(true);
  });
  $("#moreLang").addEventListener("change", e => {
    const code = e.target.value, note = $("#translateNote");
    if (!code) { note.hidden = true; return; }
    const name = MORE_LANGS.find(l => l[0] === code)[1];
    const text = current.ep.title.en + "\n\n" + current.ep.story.en.join("\n\n");
    const url = `https://translate.google.com/?sl=en&tl=${code}&op=translate&text=${encodeURIComponent(text)}`;
    note.innerHTML = `Read this story in ${esc(name)}: <a href="${url}" target="_blank" rel="noopener">open the translation ↗</a> (machine translated by Google).`;
    note.hidden = false;
  });

  function showEpisode(ep, mode) {
    const i = EPS.indexOf(ep);
    current = { ep, mode }; shortIdx = 0;
    document.title = `EP ${pad(ep.num)} · ${ep.title.en} · AIGodsStudio`;
    const view = $("#episode");
    view.style.setProperty("--h", ep.hue);
    $("#epEyebrow").textContent = `Episode ${pad(ep.num)} · ${ep.deity}`;
    $("#epTitle").textContent = ep.title.en;
    $("#epPos").textContent = `${i + 1} / ${EPS.length}`;
    const prev = EPS[i - 1], next = EPS[i + 1];
    $("#prevEp").href = prev ? `#${prev.id}` : "#"; $("#prevEp").classList.toggle("off", !prev);
    $("#nextEp").href = next ? `#${next.id}` : "#"; $("#nextEp").classList.toggle("off", !next);
    $("#tabShorts").href = `#${ep.id}`; $("#tabFull").href = `#${ep.id}-full`;
    $("#tabShorts").classList.toggle("active", mode === "shorts");
    $("#tabFull").classList.toggle("active", mode === "full");
    $("#tabShorts").setAttribute("aria-selected", mode === "shorts");
    $("#tabFull").setAttribute("aria-selected", mode === "full");
    $("#shortsCount").textContent = ep.shorts.length;
    document.querySelector(".ep-grid").classList.toggle("full", mode === "full");
    document.querySelectorAll(".mantras, .story").forEach(el => el.style.setProperty("--h", ep.hue));
    $("#mantras").innerHTML = ep.mantras.map(m => `<li><div class="sk" lang="sa">${esc(m.text)}</div><div class="mn">${esc(m.sub)}</div></li>`).join("");
    $("#moreLang").value = ""; $("#translateNote").hidden = true;
    renderPlayer(); renderStory(false);
    $("#moreEps").innerHTML = EPS.filter(e => e !== ep).map(card).join("");
  }

  // Router: #episodes, #ep-01, #ep-01-full
  function route() {
    const h = decodeURIComponent(location.hash.slice(1));
    const m = h.match(/^(ep-\d+)(-full)?$/);
    const ep = m && EPS.find(e => e.id === m[1]);
    const prevView = $("#episode").hidden ? "home" : (current && current.ep.id);
    if (ep) {
      $("#home").hidden = true; $("#episode").hidden = false;
      showEpisode(ep, m[2] ? "full" : "shorts");
      if (prevView !== ep.id) scrollTo({ top: 0 });
    } else {
      $("#episode").hidden = true; $("#home").hidden = false;
      document.title = "AIGodsStudio";
      const p = $("#player"); if (p) p.innerHTML = "";
      if (h === "episodes" && prevView !== "home") document.querySelector(".list-head").scrollIntoView();
    }
  }
  addEventListener("hashchange", route);
  route();

  // Ember particles
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const cv = $("#embers"), ctx = cv.getContext("2d");
  let W, H, parts = [];
  const spawn = init => ({
    x: Math.random() * W, y: init ? Math.random() * H : H + 10,
    r: Math.random() * 1.6 + .4, vy: Math.random() * .45 + .12, vx: (Math.random() - .5) * .2,
    a: Math.random() * .5 + .15, w: Math.random() * 6.28, hue: Math.random() < .7 ? 32 : 10
  });
  const resize = () => {
    const dpr = Math.min(devicePixelRatio || 1, 2);
    W = innerWidth; H = innerHeight; cv.width = W * dpr; cv.height = H * dpr;
    cv.style.width = W + "px"; cv.style.height = H + "px"; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    parts = Array.from({ length: Math.round(Math.min(70, W * H / 20000)) }, () => spawn(true));
    if (reduce) draw();
  };
  const draw = () => {
    ctx.clearRect(0, 0, W, H); ctx.globalCompositeOperation = "lighter";
    for (const p of parts) {
      const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 4);
      g.addColorStop(0, `hsla(${p.hue},100%,70%,${p.a})`); g.addColorStop(1, "hsla(20,100%,50%,0)");
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p.x, p.y, p.r * 4, 0, 6.28); ctx.fill();
    }
  };
  const tick = () => {
    for (const p of parts) { p.y -= p.vy; p.w += .02; p.x += p.vx + Math.sin(p.w) * .22; if (p.y < -10) Object.assign(p, spawn(false)); }
    draw(); requestAnimationFrame(tick);
  };
  addEventListener("resize", resize); resize();
  if (!reduce) tick();
})();
