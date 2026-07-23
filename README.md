# MoodTune

**MoodTune** は、今の気分に合った音楽をSpotifyから提案するスマートフォン向けWebアプリです。
気分タグを選ぶだけで、タグとの一致度でスコアリングされた楽曲を音楽プレイヤー風UIで1曲ずつ提案します。

## 主な機能

- **気分タグで曲を探す**: 8種類の気分タグ（明るい / エモい / 切ない / アゲアゲ / 感動 / エネルギッシュ / 落ち着く / センチメンタル）から複数選択し、一致度の高い順に楽曲を提案
- **Spotify OAuthログイン**: ログインするとお気に入り曲を取得して独自にタグ付け可能
- **未ログイン利用**: ログインしなくても固定50曲（デフォルトタグ付き）からランダムに提案を受けられる
- **タグ登録画面**: ログインユーザーはお気に入り曲に対して最大5つまでタグを登録できる
- **音楽プレイヤー風UI**: アルバムジャケットを背景にした没入感のあるカードUIとスワイプ操作（上/下）で曲を切り替え

## 技術スタック

| レイヤー | 技術 |
|---|---|
| フロントエンド | HTML / CSS / JavaScript（スマホ最優先のレスポンシブデザイン） |
| バックエンド | Python (FastAPI) |
| データ保存 | JSONファイル（サーバー側、DBなし） |
| 音楽API | Spotify Web API（OAuth認証 + 埋め込みプレイヤー） |

## ディレクトリ構成

```
moodtune/
├── main.py                # FastAPIエントリーポイント
├── routers/
│   ├── auth.py             # Spotify OAuthログイン・ログアウト
│   ├── tracks.py           # 楽曲一覧・お気に入り・タグ登録API
│   └── suggest.py          # 気分タグによる楽曲提案（スコアリング）API
├── services/
│   ├── data.py              # 楽曲・ユーザータグデータの読み書き
│   ├── scoring.py           # 気分タグとのスコアリングロジック
│   └── spotify.py           # Spotify Web APIとの連携
├── static/                 # トップ画面・提案画面・タグ登録画面・ログイン画面
└── data/                   # 固定楽曲データ・ユーザータグ登録データ（JSON）
```

詳細な仕様は [docs/spec.md](docs/spec.md) を参照してください。

## セットアップ

```bash
cd moodtune
pip install -r requirements.txt
```

`.env.example` を参考に `.env` を作成し、Spotify APIの認証情報を設定してください。

```bash
cp ../.env.example .env
```

| 環境変数 | 説明 |
|---|---|
| `SPOTIFY_CLIENT_ID` | Spotify Developer DashboardのClient ID |
| `SPOTIFY_CLIENT_SECRET` | Spotify Developer DashboardのClient Secret |
| `SPOTIFY_REDIRECT_URI` | OAuthコールバックURL（例: `http://127.0.0.1:8000/callback`） |
| `SECRET_KEY` | セッション署名用のランダムな文字列 |

## 起動方法

```bash
cd moodtune
uvicorn main:app --reload
```

起動後、`http://127.0.0.1:8000` にアクセスしてください。

## スコアリングロジック

選択した気分タグと楽曲のタグの一致数をスコアとして計算し、スコアの降順で提案順を決定します。スコアが0の楽曲は提案対象外です。

```
選択タグ: [明るい, エネルギッシュ]
曲A タグ: [明るい, エネルギッシュ, アゲアゲ] → スコア 2
曲B タグ: [明るい, 感動]                    → スコア 1
曲C タグ: [切ない, センチメンタル]           → スコア 0（表示対象外）
```

## 今後の拡張予定（フェーズ2）

- 全ユーザーのSpotifyお気に入り曲の取得・表示
- お気に入りボタン（気に入った曲を記録する機能）
- 設定画面（タグリセット、ログアウトなど）とナビゲーションバー
- SQLiteまたは外部DBへの移行
