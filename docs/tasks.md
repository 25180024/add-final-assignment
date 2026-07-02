# MoodTune - 開発タスクリスト

## 凡例

- `[ ]` 未着手
- `[x]` 完了
- `[~]` 進行中
- `[-]` スキップ / 将来対応

ブロッカーがある場合は ⚠️ で明記する。

---

## フェーズ0: 事前準備

### 0-1. Spotify Developer App 登録
- [ ] [Spotify Developer Dashboard](https://developer.spotify.com/dashboard) にアクセス
- [ ] 「Create App」でアプリを新規作成
  - App name: `MoodTune`
  - Redirect URI: `http://localhost:8000/callback`（開発用）
- [ ] `Client ID` と `Client Secret` を控える
- [ ] `.env` ファイルを作成し、以下を記載
  ```
  SPOTIFY_CLIENT_ID=xxxxxxxx
  SPOTIFY_CLIENT_SECRET=xxxxxxxx
  SPOTIFY_REDIRECT_URI=http://localhost:8000/callback
  SECRET_KEY=xxxxxxxx（セッション用ランダム文字列）
  ```
- [ ] `.env` を `.gitignore` に追加する ⚠️ 必須（秘密情報の漏洩防止）

### 0-2. 開発環境セットアップ
- [ ] Python 3.10 以上がインストールされているか確認
- [ ] プロジェクトルートで仮想環境を作成
  ```bash
  python -m venv venv
  source venv/bin/activate  # Windows: venv\Scripts\activate
  ```
- [ ] 必要パッケージをインストール
  ```bash
  pip install fastapi uvicorn python-dotenv httpx itsdangerous
  ```
- [ ] `requirements.txt` を生成
  ```bash
  pip freeze > requirements.txt
  ```

### 0-3. ディレクトリ構成を作成
```
moodtune/
├── main.py                  # FastAPI エントリーポイント
├── routers/
│   ├── auth.py              # Spotify OAuth ルート
│   ├── tracks.py            # 楽曲・タグ API ルート
│   └── suggest.py           # 気分提案 API ルート
├── services/
│   ├── spotify.py           # Spotify API クライアント
│   ├── scoring.py           # スコアリングロジック
│   └── data.py              # JSONファイル読み書き
├── data/
│   ├── tracks.json          # 固定楽曲データ
│   └── user_tags.json       # ユーザータグ登録データ
├── static/
│   ├── index.html           # トップ画面（気分選択）
│   ├── suggest.html         # 提案画面
│   ├── register.html        # タグ登録画面
│   ├── login.html           # ログイン画面
│   ├── css/
│   │   └── style.css        # 共通スタイル
│   └── js/
│       ├── app.js           # 共通JS
│       ├── suggest.js       # 提案画面スワイプUI
│       └── register.js      # タグ登録画面JS
├── .env                     # 環境変数（git管理外）
├── .gitignore
└── requirements.txt
```
- [ ] 上記ディレクトリ・空ファイルを作成する

---

## フェーズ1: バックエンド実装

### 1-1. FastAPI 基盤
- [ ] `main.py` を作成
  - FastAPI インスタンス生成
  - `static/` を静的ファイルとしてマウント
  - `index.html` をルート（`/`）で返す
  - セッションミドルウェアを追加（`itsdangerous` または `starlette`）
- [ ] サーバー起動確認
  ```bash
  uvicorn main:app --reload
  ```

### 1-2. データ層（JSONファイル）
- [ ] `data/tracks.json` にダミーデータ10曲を作成
  - 有名曲の Spotify ID・曲名・アーティスト・アルバム・ジャケットURL・タグを手動で記載
  - 各曲に3〜5個のタグを設定
- [ ] `data/user_tags.json` を空の初期状態で作成
  ```json
  { "user_tags": {} }
  ```
- [ ] `services/data.py` を実装
  - `tracks.json` の読み込み
  - `user_tags.json` の読み書き（追加・更新）

### 1-3. Spotify OAuth 認証（`routers/auth.py`）
- [ ] `GET /login` → Spotify 認証ページへリダイレクト
  - スコープ: `user-library-read`
- [ ] `GET /callback` → アクセストークンを取得してセッションに保存
- [ ] `GET /logout` → セッションを破棄してトップへリダイレクト
- [ ] `GET /me` → ログイン状態・ユーザー情報を返すAPI（フロントエンドから参照用）

### 1-4. Spotify API クライアント（`services/spotify.py`）
- [ ] アクセストークンを使って Spotify API を叩く共通関数を実装
- [ ] `GET /me/tracks` → お気に入り曲一覧を取得（最大50件）
- [ ] `GET /tracks/{id}` → 曲の詳細情報を取得
- [ ] トークン期限切れ時のエラーハンドリング

### 1-5. 楽曲・タグ API（`routers/tracks.py`）
- [ ] `GET /api/tracks` → 固定楽曲一覧を返す
- [ ] `GET /api/tracks/favorites` → ログインユーザーのお気に入り曲を返す（未ログインは固定50曲をシャッフルして返す）
- [ ] `POST /api/tracks/{track_id}/tags` → タグを登録する（ログインユーザーのみ）
  - リクエストボディ: `{ "tags": ["明るい", "エモい"] }`
  - バリデーション: タグは8種類の中から、最大5つまで
- [ ] `GET /api/tracks/{track_id}/tags` → 曲のタグを返す

### 1-6. 気分提案 API（`routers/suggest.py`）
- [ ] `POST /api/suggest` → 選択された気分タグを受け取りスコアリングして曲リストを返す
  - リクエストボディ: `{ "moods": ["明るい", "エネルギッシュ"] }`
  - スコア0の曲は除外
  - 同スコアはシャッフル
- [ ] `services/scoring.py` にスコアリングロジックを実装
  - ユーザーがログインしている場合：ユーザー登録タグを優先、なければデフォルトタグを使用

---

## フェーズ2: フロントエンド実装

### 2-1. 共通CSS（`static/css/style.css`）
- [ ] CSS変数でカラーパレットを定義
  ```css
  --bg: #0a0a0a;
  --surface: #1a1a1a;
  --accent-pink: #FE4880;
  --accent-purple: #9001E2;
  --text: #ffffff;
  --text-muted: #888888;
  ```
- [ ] リセットCSS・ベーススタイル
- [ ] スマホ最優先（375px〜430px基準）のレイアウト基盤
- [ ] ボタン・カード・チェックボックスの共通スタイル

### 2-2. ログイン画面（`static/login.html`）
- [ ] Spotify ログインボタン（`/login` へ遷移）
- [ ] 「ログインせずに使う」ボタン（トップへ遷移）
- [ ] デザイン: ダークネオンスタイル適用

### 2-3. トップ画面（`static/index.html`）
- [ ] 「今の気分は？」テキスト（上部）
- [ ] 8つの気分タグボタンを円形に配置
  - タップでON/OFF（選択状態はネオンカラーで強調）
  - 複数選択可能
- [ ] 「決定」ボタン（1つ以上選択時に有効化）
  - 押すと選択タグをクエリパラメータに乗せて提案画面へ遷移
- [ ] ログインユーザーのみ「タグを登録する」ボタンを表示
- [ ] Spotifyログイン/ログアウトボタン（右上）
- [ ] `/me` APIを叩いてログイン状態を確認・UIに反映

### 2-4. 提案画面（`static/suggest.html` + `static/js/suggest.js`）
- [ ] `/api/suggest` を叩いて曲リストを取得
- [ ] 音楽プレイヤー風カードUI
  - 背景: アルバムジャケットを強くぼかしたフルスクリーン（`filter: blur(40px)`）
  - 中央カード: アルバムジャケット画像
  - カード下部: 曲名・アーティスト名・アルバム名・曲の長さ（mm:ss形式）
- [ ] Spotify 埋め込みプレイヤーをタップで表示・再生
- [ ] 上下スワイプ操作の実装
  - `touchstart` / `touchend` イベントで検出
  - 下スワイプ → 次の曲
  - 上スワイプ → 前の曲
  - カード切り替えアニメーション
- [ ] 「気分を選び直す」ボタン（トップへ戻る）
- [ ] 曲が0件のときの空状態表示

### 2-5. タグ登録画面（`static/register.html` + `static/js/register.js`）
- [ ] ログイン未確認の場合はログイン画面へリダイレクト
- [ ] `/api/tracks/favorites` を叩いてお気に入り曲を取得
- [ ] 1曲ずつカード形式で表示
  - アルバムジャケット・曲名・アーティスト名
  - 8つのタグのチェックボックス（最大5つまで選択、5つ超えたら追加選択を無効化）
  - すでに登録済みのタグはあらかじめチェック済みで表示
- [ ] 「登録」ボタン → `/api/tracks/{id}/tags` にPOST → 下スワイプで次の曲へ
- [ ] 「スキップ」ボタン（タグを付けずに次の曲へ）
- [ ] 全曲終了時の完了メッセージ

---

## フェーズ3: 結合・動作確認

### 3-1. 未ログインフローの確認
- [ ] トップ画面で気分を選択 → 提案画面で固定曲が表示される
- [ ] スワイプで曲が切り替わる
- [ ] 曲をタップして Spotify 埋め込みプレイヤーが起動する

### 3-2. ログインフローの確認
- [ ] Spotify ログインボタン → 認証 → コールバック → トップ画面に戻る
- [ ] ログイン状態でトップ画面に「タグを登録する」ボタンが表示される
- [ ] タグ登録画面でお気に入り曲が表示・タグ登録できる
- [ ] 登録後、気分提案でそのタグが反映された曲が優先表示される

### 3-3. エッジケースの確認
- [ ] 気分タグを1つだけ選択した場合
- [ ] 一致する曲が0件の場合（空状態表示）
- [ ] セッション切れ・トークン期限切れの場合
- [ ] スマホ実機（またはブラウザの開発者ツールでスマホビュー）での表示確認

---

## フェーズ4: データ本番化

### 4-1. 固定50曲データの作成
- [ ] Spotify の自分のライブラリ・お気に入り・フォルダから50曲を選定
- [ ] 各曲の Spotify ID を取得
  - 曲のURLの末尾 `spotify.com/track/XXXXXXXX` の `XXXXXXXX` 部分
- [ ] `data/tracks.json` をダミーデータから本番50曲に差し替え
- [ ] 各曲に3〜5個のデフォルトタグを手動で設定
- [ ] 提案画面で全曲の表示・再生を確認

---

## フェーズ5: 仕上げ・ポリッシュ

### 5-1. UIブラッシュアップ
- [ ] スワイプアニメーションのチューニング（`fixing-motion-performance` スキル適用）
- [ ] アクセシビリティチェック（`fixing-accessibility` スキル適用）
- [ ] メタデータ設定（`fixing-metadata` スキル適用）
  - タイトル: `MoodTune`
  - OGP画像・説明文
  - favicon

### 5-2. セキュリティ確認
- [ ] `.env` が `.gitignore` に含まれているか確認
- [ ] `Client Secret` がフロントエンドのコードに露出していないか確認
- [ ] セッションキーが十分にランダムか確認

### 5-3. コード整理
- [ ] 不要なコンソールログの削除
- [ ] `requirements.txt` の最終更新

---

## フェーズ6: デプロイ（将来検討）

- [-] デプロイ先を決定（Render / Railway / Fly.io など）
- [-] 環境変数をホスティングサービスに設定
- [-] Spotify Developer Dashboard のリダイレクトURIに本番URLを追加
- [-] 本番環境での動作確認

---

## 依存関係マップ

```
0-1 (Spotify App登録)
  └── 1-3 (OAuth実装)
        └── 1-4 (Spotify APIクライアント)
              └── 1-5 (楽曲API)
                    └── 2-5 (タグ登録画面)

0-2 (環境構築)
  └── 0-3 (ディレクトリ作成)
        └── 1-1 (FastAPI基盤)
              ├── 1-2 (データ層)
              │     └── 1-6 (提案API)
              │           └── 2-4 (提案画面)
              └── 2-1 (共通CSS)
                    ├── 2-2 (ログイン画面)
                    ├── 2-3 (トップ画面)
                    ├── 2-4 (提案画面)
                    └── 2-5 (タグ登録画面)
```
