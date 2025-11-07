# セットアップガイド

YouTubeショート動画自動生成システムのセットアップ手順を説明します。

## 📋 前提条件

- Python 3.9 以上
- ffmpeg（動画処理用）
- 十分なディスク容量（動画ファイル保存用）

## 🚀 クイックスタート

### 1. リポジトリのクローン

```bash
cd youtube-shorts-generator
```

### 2. セットアップスクリプトの実行

```bash
chmod +x setup.sh
./setup.sh
```

### 3. Claude APIキーの設定

`.env` ファイルを編集してAPIキーを設定:

```bash
nano .env
```

以下を追加:
```
ANTHROPIC_API_KEY=your_actual_api_key_here
```

### 4. テスト実行

YouTubeにアップロードせずに動画を生成してテスト:

```bash
source venv/bin/activate
python src/main.py --test
```

成功すれば、`data/videos/` に動画が生成されます。

## 🎬 YouTube API の設定（アップロードする場合）

### ステップ1: Google Cloud Projectの作成

1. [Google Cloud Console](https://console.cloud.google.com/) にアクセス
2. 新しいプロジェクトを作成
3. プロジェクト名: 例）「YouTube Shorts Generator」

### ステップ2: YouTube Data API v3 を有効化

1. 「APIとサービス」→「ライブラリ」を開く
2. 「YouTube Data API v3」を検索
3. 「有効にする」をクリック

### ステップ3: OAuth 2.0 認証情報を作成

1. 「APIとサービス」→「認証情報」を開く
2. 「認証情報を作成」→「OAuth クライアント ID」を選択
3. アプリケーションの種類: 「デスクトップアプリ」
4. 名前: 任意（例：YouTube Shorts Uploader）
5. 「作成」をクリック

### ステップ4: client_secrets.json をダウンロード

1. 作成した認証情報の右側の「ダウンロード」アイコンをクリック
2. JSONファイルをダウンロード
3. ファイル名を `client_secrets.json` に変更
4. `config/` ディレクトリに配置

```bash
mv ~/Downloads/client_secret_*.json config/client_secrets.json
```

### ステップ5: 初回認証

初めてアップロードする際、ブラウザが開いて認証を求められます:

```bash
python src/main.py --upload --privacy private
```

1. ブラウザが自動で開く
2. Googleアカウントでログイン
3. アクセス許可を承認
4. 「認証が完了しました」と表示されればOK

認証情報は `config/youtube_credentials.pickle` に保存され、次回以降は再認証不要です。

## 🎮 使い方

### 基本的な使い方

#### 1本の動画を生成（テスト、アップロードなし）

```bash
python src/main.py --test
```

#### 1本の動画を生成してYouTubeにアップロード

```bash
python src/main.py --upload
```

#### ジャンルを指定して生成

```bash
python src/main.py --genre trivia --upload
```

利用可能なジャンル:
- `trivia` - 雑学・豆知識
- `lifehack` - ライフハック
- `history` - 歴史の面白話
- `english` - 英語学習
- `business` - ビジネス知識
- `psychology` - 心理学
- `money` - お金の知識

#### 複数の動画を一度に生成

```bash
python src/main.py --count 5 --upload
```

#### プライベート動画としてアップロード

```bash
python src/main.py --upload --privacy private
```

### スケジュール実行

定期的に自動投稿する場合:

1. `config/config.yaml` を編集:

```yaml
schedule:
  auto_mode: true
  videos_per_day: 3
  times:
    - "08:00"
    - "12:00"
    - "18:00"
```

2. スケジューラーを起動:

```bash
python scripts/scheduler.py
```

バックグラウンドで実行する場合:

```bash
nohup python scripts/scheduler.py > scheduler.log 2>&1 &
```

### Docker で実行

```bash
# イメージをビルド
docker-compose build

# 実行
docker-compose run youtube-shorts-generator python src/main.py --test

# アップロード付き
docker-compose run youtube-shorts-generator python src/main.py --upload
```

## ⚙️ カスタマイズ

### 動画の設定を変更

`config/config.yaml` を編集:

```yaml
video:
  resolution: [1080, 1920]  # 解像度
  fps: 30                   # フレームレート
  background_color: [30, 30, 40]  # 背景色

subtitles:
  font_size: 80             # フォントサイズ
  font_color: [255, 255, 255]  # 白
  position: center          # 字幕位置
```

### トピックを追加

`config/topics.yaml` を編集して、新しいジャンルやトピックを追加できます。

### 背景画像を追加

`data/images/` に画像ファイルを追加すると、ランダムに背景として使用されます。

推奨サイズ: 1080x1920 (縦型)

## 🔍 トラブルシューティング

### ffmpegが見つからない

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

### ImageMagickのエラー

**Linux:**
```bash
sudo apt-get install imagemagick
```

ポリシーエラーが出る場合:
```bash
sudo sed -i 's/rights="none" pattern="@\*"/rights="read|write" pattern="@*"/' /etc/ImageMagick-6/policy.xml
```

### YouTube API クォータ制限

YouTube Data API には1日あたりのクォータ制限（デフォルト10,000ユニット）があります。

- 動画アップロード: 約1,600ユニット
- 1日あたり約6本の動画をアップロード可能

クォータを増やしたい場合は、Google Cloud Consoleから申請できます。

### 認証エラー

`config/youtube_credentials.pickle` を削除して再認証:

```bash
rm config/youtube_credentials.pickle
python src/main.py --upload --privacy private
```

## 📊 収益化までのロードマップ

### フェーズ1: チャンネル成長（0-1000登録者）

- 1日3-5本の動画を投稿
- バイラル性の高いトピックを選ぶ
- タイトル・説明文のSEO最適化

### フェーズ2: 収益化申請（1000登録者達成後）

YouTubeパートナープログラムの条件:
- チャンネル登録者数: 1,000人以上
- 過去12ヶ月の総再生時間: 4,000時間以上

### フェーズ3: 収益最大化

- 広告収益
- アフィリエイトリンク
- スポンサーシップ

## 🛡️ 注意事項

- YouTube利用規約を遵守
- 著作権に注意
- スパム投稿にならないよう投稿頻度を調整
- 虚偽情報の拡散を避ける

## 🆘 サポート

問題が発生した場合は、以下を確認してください:

1. Python、ffmpeg、ImageMagickが正しくインストールされているか
2. `.env` ファイルにAPIキーが正しく設定されているか
3. `config/client_secrets.json` が正しく配置されているか

それでも解決しない場合は、エラーメッセージを確認してください。
