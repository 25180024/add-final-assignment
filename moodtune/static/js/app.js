// ===========================
// MoodTune - 共通JS
// ===========================

/**
 * Spotify画像URLをプロキシ経由URLに変換する
 */
function proxyImageUrl(url) {
  if (!url) return "";
  return `/api/image-proxy?url=${encodeURIComponent(url)}`;
}

/**
 * ログイン状態を取得してUIに反映する
 */
async function fetchMe() {
  try {
    const res = await fetch("/api/me");
    return await res.json();
  } catch {
    return { logged_in: false };
  }
}

/**
 * mm:ss 形式に変換
 */
function formatDuration(ms) {
  const total = Math.floor(ms / 1000);
  const min = Math.floor(total / 60);
  const sec = total % 60;
  return `${min}:${sec.toString().padStart(2, "0")}`;
}

/**
 * トースト通知を表示
 */
function showToast(message, type = "") {
  let toast = document.getElementById("toast");
  if (!toast) {
    toast = document.createElement("div");
    toast.id = "toast";
    toast.className = "toast";
    document.body.appendChild(toast);
  }
  toast.textContent = message;
  toast.className = `toast ${type}`;
  requestAnimationFrame(() => {
    toast.classList.add("show");
  });
  setTimeout(() => {
    toast.classList.remove("show");
  }, 2500);
}
