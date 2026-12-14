document.documentElement.classList.add("js");

const researchItems = window.JPA_RESEARCH || [];
const orderedResearchItems = [...researchItems].sort((a, b) => {
  const rankDiff = (b.sortRank || 0) - (a.sortRank || 0);
  if (rankDiff !== 0) return rankDiff;
  return String(a.title).localeCompare(String(b.title));
});

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function linkList(links) {
  if (!links || links.length === 0) {
    return "";
  }

  return links
    .map((link) => `<a class="paper-link" href="${escapeHtml(link.url)}" target="_blank" rel="noreferrer">${escapeHtml(link.label)}</a>`)
    .join("");
}

function tags(values) {
  return values.map((value) => `<span class="tag">${escapeHtml(value)}</span>`).join("");
}

function primaryLink(item) {
  if (!item.links || item.links.length === 0) {
    return null;
  }

  return item.links.find((link) => /doi|journal|pnas|economic/i.test(link.label)) || item.links[0];
}

function paperPageUrl(item) {
  return item.detailUrl || `/papers/${encodeURIComponent(item.id)}.html`;
}

function categoryLabel(category) {
  const labels = {
    published: "Published",
    accepted: "Accepted",
    books: "Books and reports",
    working: "Working papers",
    wip: "Work in progress"
  };

  return labels[category] || category;
}

function isRedundantVenue(item) {
  const venue = String(item.venue || "").trim();
  const status = String(item.status || "").trim();
  return !venue || venue === "Working paper" || status.toLowerCase().startsWith(venue.toLowerCase());
}

function paperCard(item, compact = false) {
  const title = escapeHtml(item.title);
  const titleMarkup = `<a class="paper-title-link" href="${escapeHtml(paperPageUrl(item))}">${title}</a>`;
  const dateMarkup = item.category === "working" || item.category === "accepted"
    ? ""
    : `<span>${escapeHtml(item.version || item.year)}</span>`;
  const doiMarkup = item.doi
    ? `<p class="paper-doi">DOI: <a href="${escapeHtml(item.doi)}" target="_blank" rel="noreferrer">${escapeHtml(item.doi.replace(/^https?:\/\/(?:dx\.)?doi\.org\//i, ""))}</a></p>`
    : "";
  const statusMarkup = `<p class="paper-status">${escapeHtml(item.status)}</p>`;
  const badgeMarkup = item.badge ? `<span class="paper-badge">${escapeHtml(item.badge)}</span>` : "";
  const venueMarkup = isRedundantVenue(item)
    ? ""
    : `<p class="paper-venue">${escapeHtml(item.venue)}</p>`;

  return `
    <article class="paper-card reveal" data-category="${escapeHtml(item.category)}">
      <div class="paper-visual" style="--paper-accent: ${escapeHtml(item.visual.accent)}">
        ${paperVisual(item.visual.type, item.visual.label, item.visual.metric)}
      </div>
      <div class="paper-body">
        <div class="paper-kicker">
          <span>${escapeHtml(categoryLabel(item.category))}</span>
          ${dateMarkup}
        </div>
        <h3>${titleMarkup}</h3>
        ${badgeMarkup}
        <p class="paper-authors">${escapeHtml(item.authors)}</p>
        ${venueMarkup}
        ${statusMarkup}
        ${doiMarkup}
        <p>${escapeHtml(item.summary)}</p>
        ${compact ? "" : `<p class="paper-insight">${escapeHtml(item.insight)}</p>`}
        <div class="tag-row">${tags(item.themes)}</div>
        <div class="paper-links">${linkList(item.links)}</div>
      </div>
    </article>
  `;
}

function paperVisual(type, label, metric) {
  const safeLabel = escapeHtml(label);
  const safeMetric = escapeHtml(metric);
  const common = `viewBox="0 0 320 190" aria-hidden="true" focusable="false"`;
  const caption = `<text x="22" y="166" class="viz-label">${safeLabel}</text><text x="230" y="166" class="viz-metric">${safeMetric}</text>`;

  const visuals = {
    news: `
      <svg ${common}>
        <path class="viz-grid" d="M24 126H296M24 91H296M24 56H296"/>
        <path class="viz-line hot" d="M24 122 C55 112 68 61 96 72 S135 148 160 101 207 48 232 63 265 98 296 46"/>
        <path class="viz-line cool" d="M24 78 C52 93 80 107 111 96 S158 74 182 101 227 135 255 112 279 91 296 96"/>
        <circle class="viz-dot hot" cx="96" cy="72" r="6"/>
        <circle class="viz-dot cool" cx="232" cy="63" r="6"/>
        <rect class="viz-box" x="34" y="32" width="72" height="24"/>
        ${caption}
      </svg>`,
    network: `
      <svg ${common}>
        <path class="viz-wire" d="M71 71L153 43L240 76L202 125L105 128Z"/>
        <path class="viz-wire" d="M153 43L202 125M71 71L202 125M105 128L240 76"/>
        <circle class="viz-node hot" cx="71" cy="71" r="16"/>
        <circle class="viz-node cool" cx="153" cy="43" r="12"/>
        <circle class="viz-node" cx="240" cy="76" r="18"/>
        <circle class="viz-node cool" cx="202" cy="125" r="14"/>
        <circle class="viz-node" cx="105" cy="128" r="10"/>
        ${caption}
      </svg>`,
    signal: `
      <svg ${common}>
        <path class="viz-grid" d="M35 132H286"/>
        <path class="viz-wave" d="M62 118C96 42 138 42 172 118"/>
        <path class="viz-wave faint" d="M104 118C130 72 152 72 178 118"/>
        <rect class="viz-bar hot" x="206" y="58" width="22" height="74"/>
        <rect class="viz-bar" x="238" y="86" width="22" height="46"/>
        <circle class="viz-dot cool" cx="118" cy="88" r="10"/>
        ${caption}
      </svg>`,
    teams: `
      <svg ${common}>
        <rect class="viz-bar" x="57" y="76" width="38" height="56"/>
        <rect class="viz-bar hot" x="136" y="50" width="38" height="82"/>
        <rect class="viz-bar cool" x="215" y="62" width="38" height="70"/>
        <path class="viz-wire" d="M76 58L155 34L234 46"/>
        <circle class="viz-node" cx="76" cy="58" r="8"/>
        <circle class="viz-node hot" cx="155" cy="34" r="8"/>
        <circle class="viz-node cool" cx="234" cy="46" r="8"/>
        ${caption}
      </svg>`,
    audit: `
      <svg ${common}>
        <rect class="viz-box wide" x="54" y="42" width="212" height="92"/>
        <path class="viz-check" d="M88 82L110 104L151 61"/>
        <path class="viz-grid" d="M174 70H239M174 94H239M174 118H224"/>
        <circle class="viz-dot hot" cx="247" cy="70" r="5"/>
        <circle class="viz-dot cool" cx="232" cy="118" r="5"/>
        ${caption}
      </svg>`,
    codeAudit: `
      <svg ${common}>
        <rect class="viz-box wide" x="42" y="36" width="236" height="98"/>
        <path class="viz-grid" d="M65 62H138M65 83H119M65 104H151M170 62H246M170 83H228M170 104H250"/>
        <path class="viz-check" d="M76 113L95 129L134 79"/>
        <circle class="viz-dot hot" cx="252" cy="62" r="5"/>
        <circle class="viz-dot cool" cx="253" cy="104" r="5"/>
        ${caption}
      </svg>`,
    commentAudit: `
      <svg ${common}>
        <rect class="viz-box" x="47" y="44" width="82" height="82" rx="4"/>
        <rect class="viz-box wide" x="172" y="38" width="101" height="94" rx="4"/>
        <path class="viz-grid" d="M64 68H111M64 88H104M190 65H253M190 86H240M190 107H257"/>
        <path class="viz-wire" d="M129 78C147 64 157 64 172 76"/>
        <circle class="viz-node hot" cx="147" cy="65" r="11"/>
        <path class="viz-line cool" d="M54 130C88 99 112 99 145 130"/>
        <path class="viz-wave" d="M176 118C202 86 236 87 264 58"/>
        ${caption}
      </svg>`,
    phone: `
      <svg ${common}>
        <rect class="viz-device" x="74" y="35" width="70" height="108" rx="12"/>
        <path class="viz-wave" d="M171 60C211 42 245 51 271 84"/>
        <path class="viz-wave faint" d="M171 88C207 76 234 84 252 108"/>
        <circle class="viz-dot hot" cx="222" cy="78" r="7"/>
        <rect class="viz-bar cool" x="93" y="64" width="32" height="8"/>
        <rect class="viz-bar" x="93" y="84" width="22" height="8"/>
        ${caption}
      </svg>`,
    snowball: `
      <svg ${common}>
        <circle class="viz-ring" cx="158" cy="89" r="18"/>
        <circle class="viz-ring faint" cx="158" cy="89" r="42"/>
        <circle class="viz-ring faint" cx="158" cy="89" r="69"/>
        <circle class="viz-dot hot" cx="199" cy="57" r="8"/>
        <circle class="viz-dot cool" cx="91" cy="101" r="7"/>
        <circle class="viz-dot" cx="213" cy="128" r="6"/>
        ${caption}
      </svg>`,
    radio: `
      <svg ${common}>
        <path class="viz-wave" d="M86 128C112 86 112 72 86 31"/>
        <path class="viz-wave faint" d="M128 128C165 82 165 77 128 31"/>
        <path class="viz-wave faint" d="M170 128C218 83 218 76 170 31"/>
        <circle class="viz-node hot" cx="70" cy="79" r="15"/>
        <circle class="viz-dot cool" cx="238" cy="62" r="7"/>
        <circle class="viz-dot" cx="250" cy="116" r="7"/>
        ${caption}
      </svg>`,
    migration: `
      <svg ${common}>
        <path class="viz-grid" d="M43 130H282M43 46V130"/>
        <path class="viz-line hot" d="M47 122 C84 118 99 73 130 76 S178 139 211 105 246 56 280 62"/>
        <path class="viz-route" d="M73 58C120 38 176 55 222 36"/>
        <path class="viz-arrow" d="M213 28L226 35L214 43"/>
        ${caption}
      </svg>`,
    spectrum: `
      <svg ${common}>
        <path class="viz-grid" d="M42 95H278"/>
        <circle class="viz-node hot" cx="72" cy="95" r="13"/>
        <circle class="viz-node" cx="142" cy="95" r="10"/>
        <circle class="viz-node cool" cx="207" cy="95" r="10"/>
        <circle class="viz-node hot" cx="261" cy="95" r="13"/>
        <path class="viz-line cool" d="M72 63C118 36 218 36 261 63"/>
        ${caption}
      </svg>`,
    demand: `
      <svg ${common}>
        <path class="viz-grid" d="M47 130H276M47 44V130"/>
        <path class="viz-line hot" d="M61 55C117 67 172 93 260 124"/>
        <path class="viz-wire" d="M90 121L143 80L204 103L251 59"/>
        <circle class="viz-node cool" cx="143" cy="80" r="9"/>
        <circle class="viz-node" cx="251" cy="59" r="9"/>
        ${caption}
      </svg>`
  };

  return visuals[type] || visuals.audit;
}

function renderResearch() {
  document.querySelectorAll("[data-research-grid]").forEach((grid) => {
    if (grid.querySelector(".paper-card")) return; // build output is canonical
    const mode = grid.dataset.researchGrid;
    let items = orderedResearchItems;

    if (mode === "featured") {
      items = orderedResearchItems.filter((item) => item.featured).slice(0, 4);
    }

    grid.innerHTML = items.map((item) => paperCard(item, mode === "featured")).join("");
  });
}

function setupFilters() {
  const filterWrap = document.querySelector("[data-filters]");
  const grid = document.querySelector("[data-research-grid='all']");
  if (!filterWrap || !grid) return;

  filterWrap.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-filter]");
    if (!button) return;

    const filter = button.dataset.filter;
    filterWrap.querySelectorAll("button").forEach((item) => {
      item.classList.remove("is-active");
      item.setAttribute("aria-pressed", "false");
    });
    button.classList.add("is-active");
    button.setAttribute("aria-pressed", "true");

    grid.querySelectorAll("[data-research-group]").forEach((group) => {
      group.hidden = filter !== "all" && group.dataset.researchGroup !== filter;
    });

    let visibleCount = 0;
    grid.querySelectorAll(".paper-card").forEach((card) => {
      const isVisible = filter === "all" || card.dataset.category === filter;
      card.hidden = !isVisible;
      if (isVisible) visibleCount += 1;
    });

    const status = filterWrap.querySelector("[data-filter-status]");
    if (status) {
      const label = filter === "all" ? "all research items" : categoryLabel(filter).toLowerCase();
      status.textContent = `Showing ${visibleCount} ${label}.`;
    }
  });
}

function setActiveNav() {
  const page = document.body.dataset.page || "home";
  document.querySelectorAll("[data-nav]").forEach((link) => {
    if (link.dataset.nav === page) {
      link.setAttribute("aria-current", "page");
    }
  });
}

function setupReveal() {
  const items = document.querySelectorAll(".reveal");
  if (!("IntersectionObserver" in window)) {
    items.forEach((item) => item.classList.add("is-visible"));
    return;
  }

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.16 }
  );

  items.forEach((item) => observer.observe(item));
}

function setupVideoFacades() {
  document.querySelectorAll(".video-embed[data-video-id]").forEach((wrap) => {
    const facade = wrap.querySelector(".video-facade");
    if (!facade) return;
    facade.addEventListener("click", (event) => {
      event.preventDefault();
      const iframe = document.createElement("iframe");
      iframe.src = `https://www.youtube-nocookie.com/embed/${wrap.dataset.videoId}?autoplay=1`;
      iframe.title = wrap.dataset.videoTitle || "Video presentation";
      iframe.allowFullscreen = true;
      iframe.allow = "accelerometer; autoplay; encrypted-media; picture-in-picture";
      iframe.tabIndex = -1;
      wrap.replaceChildren(iframe);
      iframe.focus();
    });
  });
}

document.addEventListener("DOMContentLoaded", () => {
  renderResearch();
  setupFilters();
  setActiveNav();
  setupReveal();
  setupVideoFacades();
});
