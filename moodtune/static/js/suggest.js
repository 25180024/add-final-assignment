// ===========================
// MoodTune - 提案画面JS
// ===========================

// 画像をプロキシ経由で取得（app.jsのproxyImageUrlが使えない場合の保険）
function getImageUrl(url) {
  if (!url) return "";
  return `/api/image-proxy?url=${encodeURIComponent(url)}`;
}

let tracks = [];
let currentIndex = 0;
let isAnimating = false;
let playerVisible = false;

// URLパラメータからmoodsを取得
const params = new URLSearchParams(window.location.search);
const moodsParam = params.get("moods") || "";
const moods = moodsParam.split(",").filter(Boolean);

async function init() {
  if (moods.length === 0) {
    window.location.href = "/";
    return;
  }

  try {
    const res = await fetch("/api/suggest", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ moods }),
    });
    const data = await res.json();
    tracks = data.tracks || [];
  } catch (e) {
    tracks = [];
  }

  document.getElementById("loadingState").style.display = "none";

  if (tracks.length === 0) {
    document.getElementById("emptyState").style.display = "flex";
    return;
  }

  document.getElementById("trackCard").style.display = "block";
  document.getElementById("swipeHint").style.display = "flex";
  renderTrack(currentIndex);
  setupSwipe();
}

function renderTrack(index) {
  const track = tracks[index];
  if (!track) return;

  // 背景ぼかし
  const bg = document.getElementById("bgBlur");
  if (track.jacket_url) {
    bg.style.backgroundImage = `url(${getImageUrl(track.jacket_url)})`;
  } else {
    bg.style.backgroundImage = "none";
  }

  // ジャケット
  const jacket = document.getElementById("jacket");
  const placeholder = document.getElementById("jacketPlaceholder");
  if (track.jacket_url) {
    jacket.alt = `${track.title} - ${track.artist} のアルバムジャケット`;
    jacket.onerror = () => {
      jacket.style.display = "none";
      placeholder.style.display = "flex";
    };
    jacket.onload = () => {
      placeholder.style.display = "none";
      jacket.style.display = "block";
    };
    jacket.src = getImageUrl(track.jacket_url);
  } else {
    jacket.style.display = "none";
    placeholder.style.display = "flex";
  }

  document.getElementById("trackTitle").textContent = track.title;
  document.getElementById("trackArtist").textContent = track.artist;

  // カードのaria-labelを更新
  document.getElementById("trackCard").setAttribute("aria-label", `${track.title} by ${track.artist}`);
  document.getElementById("trackAlbum").textContent = track.album;
  document.getElementById("trackDuration").textContent = formatDuration(track.duration_ms);
  document.getElementById("counter").textContent = `${index + 1} / ${tracks.length}`;

  // プレイヤーリセット
  hidePlayer();
}

function showPlayer(trackId) {
  const area = document.getElementById("playerArea");
  area.innerHTML = `<iframe
    src="https://open.spotify.com/embed/track/${trackId}?utm_source=generator&theme=0"
    width="100%"
    height="80"
    frameborder="0"
    allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture"
    loading="lazy"
    title="Spotify プレイヤー"
  ></iframe>`;
  area.classList.add("visible");
  playerVisible = true;

  // 再生ボタンを停止アイコンに変更（aria-pressed / aria-label 更新）
  const btn = document.getElementById("playBtn");
  btn.setAttribute("aria-pressed", "true");
  btn.setAttribute("aria-label", "停止");
  btn.innerHTML = `
    <svg width="22" height="22" viewBox="0 0 24 24" fill="white" aria-hidden="true">
      <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>
    </svg>`;
}

function hidePlayer() {
  const area = document.getElementById("playerArea");
  area.innerHTML = "";
  area.classList.remove("visible");
  playerVisible = false;

  const btn = document.getElementById("playBtn");
  btn.setAttribute("aria-pressed", "false");
  btn.setAttribute("aria-label", "再生");
  btn.innerHTML = `
    <svg width="22" height="22" viewBox="0 0 24 24" fill="white" aria-hidden="true">
      <path d="M8 5v14l11-7z"/>
    </svg>`;
}

// 再生ボタン
document.getElementById("playBtn").addEventListener("click", () => {
  const track = tracks[currentIndex];
  if (!track) return;
  if (playerVisible) {
    hidePlayer();
  } else {
    showPlayer(track.spotify_id);
  }
});

// 曲切り替えアニメーション（transform/opacity のみ使用）
function changeTrack(direction) {
  if (isAnimating) return;

  const nextIndex = currentIndex + direction;
  if (nextIndex < 0 || nextIndex >= tracks.length) {
    showToast(direction < 0 ? "最初の曲です" : "最後の曲です");
    return;
  }

  isAnimating = true;
  const card = document.getElementById("trackCard");

  // アウトアニメーション（transform + opacity のみ、レイアウト変更なし）
  const outClass = direction > 0 ? "slide-up" : "slide-down";
  const inClass = direction > 0 ? "slide-in-up" : "slide-in-down";

  card.classList.add(outClass);

  // animationend を使い、タイマーとの競合を防ぐ
  card.addEventListener("animationend", function onOut() {
    card.removeEventListener("animationend", onOut);
    card.classList.remove(outClass);

    // コンテンツ更新（アニメーション停止中に実施）
    currentIndex = nextIndex;
    renderTrack(currentIndex);

    // インアニメーション
    card.classList.add(inClass);
    card.addEventListener("animationend", function onIn() {
      card.removeEventListener("animationend", onIn);
      card.classList.remove(inClass);
      isAnimating = false;
    }, { once: true });
  }, { once: true });
}

// スワイプ操作
function setupSwipe() {
  const page = document.querySelector(".suggest-page");
  let startY = 0;
  let startTime = 0;

  page.addEventListener("touchstart", (e) => {
    startY = e.touches[0].clientY;
    startTime = Date.now();
  }, { passive: true });

  page.addEventListener("touchend", (e) => {
    const endY = e.changedTouches[0].clientY;
    const deltaY = startY - endY;
    const elapsed = Date.now() - startTime;

    // 50px以上かつ300ms以内のスワイプを検出
    if (Math.abs(deltaY) > 50 && elapsed < 300) {
      if (deltaY > 0) {
        // 上方向スワイプ（指が上に動く）→ 前の曲
        changeTrack(-1);
      } else {
        // 下方向スワイプ（指が下に動く）→ 次の曲
        changeTrack(1);
      }
    }
  }, { passive: true });

  // キーボード対応
  document.addEventListener("keydown", (e) => {
    if (e.key === "ArrowUp") changeTrack(-1);
    if (e.key === "ArrowDown") changeTrack(1);
  });
}

init();
