(() => {
  const EPS = window.AIGODS_EPISODES || [];
  const SERIES = window.AIGODS_SERIES || [{ id: "all", title: { en: "Episodes" } }];
  const LINKS = window.AIGODS_LINKS || {};
  const $ = s => document.querySelector(s);
  const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const pad = n => String(n).padStart(2, "0");
  const GLYPH = { Shiva: "ॐ", Ganesha: "ॐ", Krishna: "श्री", Arjuna: "श्री", Hanuman: "ॐ", Vishnu: "ॐ" };
  const LANGS = ["te", "en", "hi"];

  // Interface text. Telugu is the default.
  const UI = {
    te: {
      subscribe: "సబ్‌స్క్రైబ్", eyebrow: "దివ్య కథలు · ఎపిసోడ్ వారీగా", heroLine: "దివ్య కథలు, తెలుగులో",
      heroSub: "ప్రతి ఎపిసోడ్ గీత, పురాణాలు, ఇతిహాసాల నుండి ఒక కథ. షార్ట్స్ చూడండి, కథను ఏ భాషలోనైనా చదవండి.",
      back: "← అన్ని ఎపిసోడ్లు", shorts: "షార్ట్స్", full: "పూర్తి వీడియో", story: "కథ", moreLangs: "ఇతర భాషలు…",
      mantras: "ఈ ఎపిసోడ్‌లోని శ్లోకాలు", moreEps: "మరిన్ని ఎపిసోడ్లు", watchOn: "YouTube లో చూడండి:", otherChannels: "మా ఇతర ఛానెళ్లు:", contact: "సంప్రదించండి:",
      respect: "సంప్రదాయాలపై గౌరవంతో రూపొందించిన కళాత్మక చిత్రణలు.", latest: "కొత్త వీడియోలు", episode: "ఎపిసోడ్", episodes: "ఎపిసోడ్లు", soon: "త్వరలో",
      makingShort: "ఈ షార్ట్ తయారవుతోంది.", makingFull: "పూర్తి వీడియో తయారవుతోంది.", subFirst: "అందరికంటే ముందు చూడటానికి సబ్‌స్క్రైబ్ చేయండి.",
      readIn: "ఈ కథను ఈ భాషలో చదవండి", openTr: "అనువాదం తెరవండి ↗", machine: "(Google యంత్ర అనువాదం)"
    },
    en: {
      subscribe: "Subscribe", eyebrow: "Divine stories · Episode by episode", heroLine: "Divine stories, told in Telugu",
      heroSub: "Every episode tells one story from the Gita, the Puranas and the epics. Watch the Shorts and read the story in any language.",
      back: "← All episodes", shorts: "Shorts", full: "Full video", story: "The Story", moreLangs: "More languages…",
      mantras: "Sacred words in this episode", moreEps: "More episodes", watchOn: "Watch on YouTube:", otherChannels: "Our other channels:", contact: "Contact:",
      respect: "Artistic interpretations created with respect for the traditions they honour.", latest: "New videos", episode: "Episode", episodes: "episodes", soon: "Soon",
      makingShort: "This Short is being made.", makingFull: "The full video is being made.", subFirst: "Subscribe to see it first.",
      readIn: "Read this story in", openTr: "open the translation ↗", machine: "(machine translated by Google)"
    },
    hi: {
      subscribe: "सब्सक्राइब", eyebrow: "दिव्य कथाएँ · एपिसोड दर एपिसोड", heroLine: "दिव्य कथाएँ, तेलुगु में",
      heroSub: "हर एपिसोड गीता, पुराणों और महाकाव्यों से एक कथा कहता है। शॉर्ट्स देखें और कथा किसी भी भाषा में पढ़ें।",
      back: "← सभी एपिसोड", shorts: "शॉर्ट्स", full: "पूरा वीडियो", story: "कथा", moreLangs: "अन्य भाषाएँ…",
      mantras: "इस एपिसोड के श्लोक", moreEps: "और एपिसोड", watchOn: "YouTube पर देखें:", otherChannels: "हमारे अन्य चैनल:", contact: "संपर्क:",
      respect: "परंपराओं के प्रति सम्मान के साथ बनाई गई कलात्मक प्रस्तुतियाँ।", latest: "नए वीडियो", episode: "एपिसोड", episodes: "एपिसोड", soon: "जल्द",
      makingShort: "यह शॉर्ट बन रहा है।", makingFull: "पूरा वीडियो बन रहा है।", subFirst: "सबसे पहले देखने के लिए सब्सक्राइब करें।",
      readIn: "यह कथा इस भाषा में पढ़ें", openTr: "अनुवाद खोलें ↗", machine: "(Google मशीन अनुवाद)"
    }
  };

  const MORE_LANGS = [
    ["ta", "தமிழ் · Tamil"], ["kn", "ಕನ್ನಡ · Kannada"], ["ml", "മലയാളം · Malayalam"], ["mr", "मराठी · Marathi"],
    ["bn", "বাংলা · Bengali"], ["gu", "ગુજરાતી · Gujarati"], ["pa", "ਪੰਜਾਬੀ · Punjabi"], ["or", "ଓଡ଼ିଆ · Odia"],
    ["as", "অসমীয়া · Assamese"], ["ne", "नेपाली · Nepali"], ["sa", "संस्कृतम् · Sanskrit"], ["ur", "اردو · Urdu"],
    ["es", "Español · Spanish"], ["fr", "Français · French"], ["de", "Deutsch · German"], ["pt", "Português · Portuguese"],
    ["ru", "Русский · Russian"], ["ar", "العربية · Arabic"], ["id", "Bahasa Indonesia"], ["th", "ไทย · Thai"],
    ["ja", "日本語 · Japanese"], ["ko", "한국어 · Korean"], ["zh-CN", "中文 · Chinese"], ["it", "Italiano · Italian"]
  ];

  let lang = "te";
  try { const s = localStorage.getItem("vistro-lang"); if (LANGS.includes(s)) lang = s; } catch (e) {}
  let current = null, shortIdx = 0;
  const t = k => (UI[lang] && UI[lang][k]) || UI.en[k];
  const pick = obj => obj ? (obj[lang] || obj.en || obj.te || "") : "";
  const other = obj => obj ? (lang === "en" ? (obj.te || "") : (obj.en || "")) : "";

  // Static bits
  document.querySelectorAll(".subscribe").forEach(a => { if (LINKS.youtube) a.href = LINKS.youtube + "?sub_confirmation=1"; });
  $("#year").textContent = new Date().getFullYear();
  $("#moreLang").insertAdjacentHTML("beforeend", MORE_LANGS.map(([c, n]) => `<option value="${c}">${n}</option>`).join(""));

  const hasMedia = v => v && (v.youtubeId || v.src);
  const epLabel = ep => {
    const s = SERIES.find(x => x.id === ep.series);
    return `${s ? pick(s.title) + " · " : ""}${t("episode")} ${pad(ep.num)}`;
  };
  const seriesEps = ep => EPS.filter(e => e.series === ep.series);

  function card(ep, i) {
    const ready = ep.shorts.filter(hasMedia).length, full = hasMedia(ep.full);
    const thumb = ep.poster
      ? `<img src="${esc(ep.poster)}" alt="" loading="lazy">`
      : `<div class="ph"><span>${GLYPH[ep.deity] || "ॐ"}</span></div>`;
    return `
      <article class="ep-card" style="--h:${ep.hue};--d:${i * 80}ms">
        <a class="thumb" href="#${ep.id}" aria-label="${esc(pick(ep.title))}">${thumb}<span class="epn">EP ${pad(ep.num)}</span>${ready ? `<span class="live">▶</span>` : ""}</a>
        <div class="ep-body">
          <h3 lang="${lang}"><a href="#${ep.id}">${esc(pick(ep.title))}</a></h3>
          <p class="native">${esc(other(ep.title))}</p>
          <p class="tagline">${esc(pick(ep.tagline))}</p>
          <div class="ep-actions">
            <a class="btn" href="#${ep.id}"><span class="ico">▶</span>${t("shorts")} ${ready ? "" : `<span class="badge">${t("soon")}</span>`}</a>
            <a class="btn btn-ghost" href="#${ep.id}-full"><span class="ico">▶</span>${t("full")} ${full ? "" : `<span class="badge">${t("soon")}</span>`}</a>
          </div>
        </div>
      </article>`;
  }

  function renderHome() {
    const newest = (LINKS.latest || []).map(id => EPS.find(e => e.id === id)).filter(Boolean);
    const top = newest.length ? `
        <section class="series" id="series-latest">
          <div class="list-head"><h2 lang="${lang}">${esc(t("latest"))}</h2></div>
          <div class="episodes">${newest.map(card).join("")}</div>
        </section>` : "";
    $("#seriesList").innerHTML = top + SERIES.map(s => {
      const eps = EPS.filter(e => e.series === s.id);
      if (!eps.length) return "";
      return `
        <section class="series" id="series-${s.id}">
          <div class="list-head">
            <h2 lang="${lang}">${esc(pick(s.title))}</h2>
            <p class="muted">${esc(pick(s.note))} · ${eps.length} ${t("episodes")}</p>
          </div>
          <div class="episodes">${eps.map(card).join("")}</div>
        </section>`;
    }).join("");
  }

  function applyUI() {
    document.documentElement.lang = lang;
    document.body.dataset.lang = lang;
    document.querySelectorAll("[data-i18n]").forEach(el => { el.textContent = t(el.dataset.i18n); });
    $("#siteLang").value = lang;
    renderHome();
    if (current) showEpisode(current.ep, current.mode, true);
  }

  function setLang(l) {
    if (!LANGS.includes(l)) return;
    lang = l;
    try { localStorage.setItem("vistro-lang", lang); } catch (e) {}
    applyUI();
  }
  $("#siteLang").addEventListener("change", e => setLang(e.target.value));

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
      const bg = !isFull && (v && v.poster || ep.poster);
      p.innerHTML = `<div class="ph${bg ? " has-bg" : ""}">${bg ? `<img src="${esc(bg)}" alt="">` : ""}<div><div class="glyph">${GLYPH[ep.deity] || "ॐ"}</div><h3 lang="${lang}">${esc(pick(ep.title))}</h3><p>${isFull ? t("makingFull") : t("makingShort")}<br>${t("subFirst")}</p></div></div>`;
    }
    $("#shortList").innerHTML = !isFull && ep.shorts.length > 1
      ? ep.shorts.map((s, i) => `<button class="short-pill${i === shortIdx ? " active" : ""}" data-i="${i}">${i + 1}. ${esc(s.title)}</button>`).join("")
      : `<p class="small muted">${esc(isFull ? ep.full.title : (ep.shorts[0] || {}).title)}</p>`;
  }
  $("#shortList").addEventListener("click", e => {
    const b = e.target.closest(".short-pill"); if (!b) return;
    shortIdx = +b.dataset.i; renderPlayer();
  });

  // Story
  function renderStory(animate) {
    const ep = current.ep;
    const l = ep.story[lang] ? lang : "en";
    const box = $("#storyText");
    box.setAttribute("lang", l);
    box.innerHTML = ep.story[l].map(x => `<p>${esc(x)}</p>`).join("");
    if (animate) { box.classList.remove("fade"); void box.offsetWidth; box.classList.add("fade"); }
    document.querySelectorAll(".lang").forEach(b => b.classList.toggle("active", b.dataset.lang === lang));
  }
  $("#langs").addEventListener("click", e => {
    const b = e.target.closest(".lang"); if (!b) return;
    setLang(b.dataset.lang);
  });
  $("#moreLang").addEventListener("change", e => {
    const code = e.target.value, note = $("#translateNote");
    if (!code) { note.hidden = true; return; }
    const name = MORE_LANGS.find(x => x[0] === code)[1];
    const ep = current.ep;
    const text = ep.title.en + "\n\n" + ep.story.en.join("\n\n");
    const url = `https://translate.google.com/?sl=en&tl=${code}&op=translate&text=${encodeURIComponent(text)}`;
    note.innerHTML = `${esc(t("readIn"))} (${esc(name)}): <a href="${url}" target="_blank" rel="noopener">${esc(t("openTr"))}</a> ${esc(t("machine"))}`;
    note.hidden = false;
  });

  function showEpisode(ep, mode, keepShort) {
    const list = seriesEps(ep), i = list.indexOf(ep);
    if (!keepShort) shortIdx = 0;
    current = { ep, mode };
    document.title = `${pick(ep.title)} · AIGodsStudio`;
    $("#episode").style.setProperty("--h", ep.hue);
    $("#epEyebrow").textContent = epLabel(ep);
    $("#epTitle").textContent = pick(ep.title);
    $("#epTitle").setAttribute("lang", lang);
    $("#epNative").textContent = other(ep.title);
    $("#epPos").textContent = `${i + 1} / ${list.length}`;
    const prev = list[i - 1], next = list[i + 1];
    $("#prevEp").href = prev ? `#${prev.id}` : "#"; $("#prevEp").classList.toggle("off", !prev);
    $("#nextEp").href = next ? `#${next.id}` : "#"; $("#nextEp").classList.toggle("off", !next);
    $("#tabShorts").href = `#${ep.id}`; $("#tabFull").href = `#${ep.id}-full`;
    $("#tabShorts").classList.toggle("active", mode === "shorts");
    $("#tabFull").classList.toggle("active", mode === "full");
    $("#tabShorts").setAttribute("aria-selected", mode === "shorts");
    $("#tabFull").setAttribute("aria-selected", mode === "full");
    $("#shortsCount").textContent = ep.shorts.length;
    document.querySelector(".ep-grid").classList.toggle("full", mode === "full");
    $("#mantras").innerHTML = ep.mantras.map(m => `<li><div class="sk" lang="sa">${esc(m.text)}</div><div class="mn">${esc(m.sub)}</div></li>`).join("");
    $("#moreLang").value = ""; $("#translateNote").hidden = true;
    if (!keepShort || !$("#player iframe, #player video")) renderPlayer();
    renderStory(keepShort);
    const sameSeries = list.filter(e => e !== ep), rest = EPS.filter(e => e.series !== ep.series);
    $("#moreEps").innerHTML = [...sameSeries, ...rest].map(card).join("");
  }

  // Router: #episodes, #gita-1, #gita-1-full
  function route() {
    const h = decodeURIComponent(location.hash.slice(1));
    const m = h.match(/^([a-z]+-\d+)(-full)?$/);
    const ep = m && EPS.find(e => e.id === m[1]);
    const prevView = $("#episode").hidden ? "home" : (current && current.ep.id);
    if (ep) {
      $("#home").hidden = true; $("#episode").hidden = false;
      const mode = m[2] ? "full" : "shorts";
      showEpisode(ep, mode, false);
      if (prevView !== ep.id) scrollTo({ top: 0 });
    } else {
      current = null;
      $("#episode").hidden = true; $("#home").hidden = false;
      document.title = "AIGodsStudio";
      $("#player").innerHTML = "";
      if (h === "episodes" && prevView !== "home") $("#seriesList").scrollIntoView();
    }
  }
  addEventListener("hashchange", route);
  applyUI();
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
  const draw = () => {
    ctx.clearRect(0, 0, W, H); ctx.globalCompositeOperation = "lighter";
    for (const p of parts) {
      const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 4);
      g.addColorStop(0, `hsla(${p.hue},100%,70%,${p.a})`); g.addColorStop(1, "hsla(20,100%,50%,0)");
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p.x, p.y, p.r * 4, 0, 6.28); ctx.fill();
    }
  };
  const resize = () => {
    const dpr = Math.min(devicePixelRatio || 1, 2);
    W = innerWidth; H = innerHeight; cv.width = W * dpr; cv.height = H * dpr;
    cv.style.width = W + "px"; cv.style.height = H + "px"; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    parts = Array.from({ length: Math.round(Math.min(70, W * H / 20000)) }, () => spawn(true));
    if (reduce) draw();
  };
  const tick = () => {
    for (const p of parts) { p.y -= p.vy; p.w += .02; p.x += p.vx + Math.sin(p.w) * .22; if (p.y < -10) Object.assign(p, spawn(false)); }
    draw(); requestAnimationFrame(tick);
  };
  addEventListener("resize", resize); resize();
  if (!reduce) tick();
})();
