# YouTube Shorts 自動生成システム 🎬

AIを使用してYouTubeショート動画を完全自動生成・投稿するシステム

## 🌟 機能

- 📝 **AIによる台本自動生成** - Claude APIで魅力的なコンテンツを生成
- 🎙️ **音声合成** - テキストから自然な日本語音声を生成
- 🎥 **動画自動生成** - 画像・字幕・音声を合成してショート動画を作成
- 📤 **YouTube自動アップロード** - 生成した動画を自動投稿
- ⏰ **スケジュール投稿** - 定期的に新しい動画を自動投稿

## 🏗️ システム構成

```
youtube-shorts-generator/
├── src/
│   ├── script_generator/      # 台本生成モジュール
│   ├── tts/                    # 音声合成モジュール
│   ├── video_creator/          # 動画生成モジュール
│   ├── youtube_uploader/       # YouTubeアップローダー
│   └── main.py                 # メインオーケストレーター
├── config/
│   ├── config.yaml            # 設定ファイル
│   └── topics.yaml            # トピック/ジャンル設定
├── data/
│   ├── scripts/               # 生成された台本
│   ├── audio/                 # 生成された音声
│   ├── videos/                # 生成された動画
│   └── images/                # 背景画像素材
└── requirements.txt
```

## 🚀 セットアップ

### 1. 依存関係のインストール

```bash
cd youtube-shorts-generator
pip install -r requirements.txt
```

### 2. 必要なAPI設定

#### Claude API
1. https://console.anthropic.com/ でAPIキーを取得
2. `.env` ファイルに `ANTHROPIC_API_KEY` を設定

#### YouTube Data API
1. Google Cloud Consoleで新しいプロジェクトを作成
2. YouTube Data API v3 を有効化
3. OAuth 2.0 認証情報を作成
4. `config/client_secrets.json` に認証情報を配置

### 3. 設定ファイルの編集

`config/config.yaml` を編集して、動画のジャンル、投稿頻度などを設定

## 📖 使い方

### 単発動画生成
```bash
python src/main.py --generate-one
```

### 自動投稿モード（スケジュール実行）
```bash
python src/main.py --auto-mode
```

### テストモード（アップロードなし）
```bash
python src/main.py --test
```

## 💰 収益化戦略

1. **初期フェーズ（0-1000登録者）**
   - 1日3-5本投稿
   - バイラル性の高いトピック（雑学・ライフハック）
   - SEO最適化したタイトル・説明文

2. **成長フェーズ（1000登録者以上）**
   - YouTube収益化プログラム申請
   - 1日2-3本の高品質コンテンツ
   - 視聴者エンゲージメント重視

3. **収益最大化フェーズ**
   - 広告収益
   - アフィリエイトリンク（商品紹介動画）
   - スポンサーシップ

## 🎯 推奨ジャンル

- 📚 雑学・豆知識
- 💡 ライフハック
- 🌍 歴史の面白話
- 🇬🇧 英語学習
- 💼 ビジネス知識
- 🧠 心理学トリビア
- 🍳 簡単レシピ
- 💰 お金の知識

## ⚠️ 注意事項

- YouTube利用規約を遵守してください
- 著作権に配慮したコンテンツ作成
- スパム投稿にならないよう投稿頻度に注意
- 虚偽情報の拡散を避ける

## 📝 ライセンス

MIT License

## 🤝 コントリビューション

Issue・PRを歓迎します！
