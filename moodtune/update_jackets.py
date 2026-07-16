"""
Spotify oEmbed APIからジャケットURLを取得してtracks.jsonを更新するスクリプト。
認証不要の公開APIを使用。
moodtune/ ディレクトリで実行: python update_jackets.py
"""
import urllib.request
import json
import time
from pathlib import Path

TRACKS_PATH = Path(__file__).parent / "data" / "tracks.json"


def get_jacket_from_oembed(spotify_id):
    """
    Spotify oEmbed API（認証不要）からジャケット画像URLを取得する。
    """
    url = f"https://open.spotify.com/oembed?url=https://open.spotify.com/track/{spotify_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read())
            # thumbnail_url は通常 300x300 のジャケット画像
            return data.get("thumbnail_url", "")
    except Exception as e:
        print(f"  エラー ({spotify_id}): {e}")
        return ""


def main():
    with open(TRACKS_PATH, encoding="utf-8") as f:
        data = json.load(f)

    tracks = data["tracks"]
    print(f"曲数: {len(tracks)}")
    print("oEmbed APIでジャケットURLを取得中...\n")

    updated = 0
    failed = []

    for i, track in enumerate(tracks):
        sid = track["spotify_id"]
        print(f"[{i+1:2d}/{len(tracks)}] {track['title']} - {track['artist']}", end=" ... ")

        jacket_url = get_jacket_from_oembed(sid)
        if jacket_url:
            track["jacket_url"] = jacket_url
            updated += 1
            print(f"OK")
        else:
            failed.append(track["title"])
            print("失敗（既存URLを維持）")

        # レート制限対策
        time.sleep(0.3)

    with open(TRACKS_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"\n完了: {updated}/{len(tracks)} 曲のジャケットURLを更新しました。")
    if failed:
        print(f"取得失敗: {failed}")


if __name__ == "__main__":
    main()
