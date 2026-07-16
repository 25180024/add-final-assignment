// ===========================
// MoodTune - タグ登録画面JS
// ===========================

function getImageUrl(url) {
  if (!url) return "";
  return `/api/image-proxy?url=${encodeURIComponent(url)}`;
}

const TAGS = ["明るい", "エモい", "切ない", "アゲアゲ", "感動", "エネルギッシュ", "落ち着く", "センチメンタル"];
const MAX_TAGS = 5;

let tracks = [];
let currentIndex = 0;
let selectedTags = new Set();
let playerVisible = false;

function showRegPlayer(spotifyId) {
  const area = document.getElementById("regPlayerArea");
  area.innerHTML = `<iframe
    src="https://open.spotify.com/embed/track/${spotifyId}?utm_source=generator&theme=0"
    width="100%"
    height="80"
    frameborder="0"
    allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture"
    loading="lazy"
    title="Spotifyプレイヤー"
  ></iframe>`;
  area.classList.add("visible");
  playerVisible = true;
  const btn = document.getElementById("regPlayBtn");
  btn.setAttribute("aria-pressed", "true");
  btn.setAttribute("aria-label", "停止");
  btn.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="white" aria-hidden="true">
    <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>
  </svg>`;
}

function hideRegPlayer() {
  const area = document.getElementById("regPlayerArea");
  area.innerHTML = "";
  area.classList.remove("visible");
  playerVisible = false;
  const btn = document.getElementById("regPlayBtn");
  btn.setAttribute("aria-pressed", "false");
  btn.setAttribute("aria-label", "再生");
  btn.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="white" aria-hidden="true">
    <path d="M8 5v14l11-7z"/>
  </svg>`;
}

document.getElementById("regPlayBtn").addEventListener("click", () => {
  const track = tracks[currentIndex];
  if (!track) return;
  if (playerVisible) {
    hideRegPlayer();
  } else {
    showRegPlayer(track.spotify_id);
  }
});

async function init() {
  // ログイン確認
  const me = await fetchMe();
  if (!me.logged_in) {
    window.location.href = "/login";
    return;
  }

  // お気に入り曲取得
  try {
    const res = await fetch("/api/tracks/favorites");
    tracks = await res.json();
  } catch (e) {
    tracks = [];
  }

  document.getElementById("loadingState").style.display = "none";

  if (tracks.length === 0) {
    showComplete();
    return;
  }

  document.getElementById("cardArea").style.display = "flex";
  document.getElementById("regBottom").style.display = "flex";
  renderTrack(currentIndex);
  setupSwipe();
}

function renderTrack(index) {
  const track = tracks[index];
  if (!track) return;

  // 曲が変わったらプレイヤーをリセット
  hideRegPlayer();

  selectedTags = new Set(track.tags || []);

  // UI更新
  const jacket = document.getElementById("regJacket");
  jacket.onerror = () => {
    jacket.src = "";
    jacket.style.background = "var(--surface2)";
  };
  jacket.src = track.jacket_url ? getImageUrl(track.jacket_url) : "";
  document.getElementById("regTitle").textContent = track.title;
  document.getElementById("regArtist").textContent = track.artist;
  document.getElementById("regCounter").textContent = `${index + 1} / ${tracks.length}`;

  // プログレスバー
  const progress = ((index) / tracks.length) * 100;
  document.getElementById("progressFill").style.width = `${progress}%`;

  renderTagList();
}

function renderTagList() {
  const list = document.getElementById("tagList");
  list.innerHTML = "";

  TAGS.forEach((tag) => {
    const isChecked = selectedTags.has(tag);
    const isDisabled = !isChecked && selectedTags.size >= MAX_TAGS;

    const label = document.createElement("label");
    label.className = `tag-checkbox ${isChecked ? "checked" : ""} ${isDisabled ? "disabled" : ""}`;

    label.innerHTML = `
      <input type="checkbox" ${isChecked ? "checked" : ""} ${isDisabled ? "disabled" : ""} />
      <span class="checkmark">${isChecked ? "✓" : ""}</span>
      <span class="tag-checkbox-label">${tag}</span>
    `;

    if (!isDisabled) {
      label.addEventListener("click", (e) => {
        e.preventDefault();
        toggleTag(tag);
      });
    }

    list.appendChild(label);
  });

  updateCountUI();
}

function toggleTag(tag) {
  if (selectedTags.has(tag)) {
    selectedTags.delete(tag);
  } else {
    if (selectedTags.size >= MAX_TAGS) return;
    selectedTags.add(tag);
  }
  renderTagList();
}

function updateCountUI() {
  const count = selectedTags.size;
  document.getElementById("tagCount").textContent = count;
  document.getElementById("registerBtn").disabled = count === 0;
}

// 登録ボタン
document.getElementById("registerBtn").addEventListener("click", async () => {
  const track = tracks[currentIndex];
  if (!track) return;

  try {
    await fetch(`/api/tracks/${track.spotify_id}/tags`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ tags: Array.from(selectedTags) }),
    });
    showToast("登録しました", "success");
  } catch (e) {
    showToast("登録に失敗しました");
  }

  nextTrack();
});

// スキップボタン
document.getElementById("skipBtn").addEventListener("click", () => {
  nextTrack();
});

function nextTrack() {
  currentIndex++;
  if (currentIndex >= tracks.length) {
    showComplete();
    return;
  }
  renderTrack(currentIndex);
}

function showComplete() {
  document.getElementById("cardArea").style.display = "none";
  document.getElementById("regBottom").style.display = "none";
  document.getElementById("completeState").style.display = "flex";
  document.getElementById("progressFill").style.width = "100%";
}

// スワイプ操作（下スワイプ→次の曲へ）
function setupSwipe() {
  const page = document.querySelector(".register-page");
  let startY = 0;

  page.addEventListener("touchstart", (e) => {
    startY = e.touches[0].clientY;
  }, { passive: true });

  page.addEventListener("touchend", (e) => {
    const endY = e.changedTouches[0].clientY;
    const deltaY = startY - endY;
    // 下スワイプ（指が下に動く）→ スキップして次へ
    if (deltaY < -60) {
      nextTrack();
    }
  }, { passive: true });
}

init();
