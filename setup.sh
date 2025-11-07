#!/bin/bash
# YouTubeショート動画自動生成システム セットアップスクリプト

echo "========================================="
echo "YouTubeショート動画自動生成システム"
echo "セットアップスクリプト"
echo "========================================="
echo ""

# .envファイルのチェック
if [ ! -f ".env" ]; then
    echo "[1/5] .envファイルを作成中..."
    cp .env.example .env
    echo "✓ .envファイルを作成しました"
    echo ""
    echo "*** 重要 ***"
    echo ".envファイルを編集して、ANTHROPIC_API_KEYを設定してください:"
    echo "  nano .env"
    echo ""
else
    echo "[1/5] .envファイルは既に存在します"
fi

# Pythonの仮想環境を作成
echo ""
echo "[2/5] Python仮想環境をセットアップ中..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ 仮想環境を作成しました"
else
    echo "✓ 仮想環境は既に存在します"
fi

# 仮想環境を有効化
source venv/bin/activate

# 依存関係をインストール
echo ""
echo "[3/5] 依存関係をインストール中..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ 依存関係のインストール完了"

# サンプル背景画像を生成
echo ""
echo "[4/5] サンプル背景画像を生成中..."
python3 scripts/generate_sample_images.py
echo "✓ サンプル背景画像を生成しました"

# ディレクトリ構造を確認
echo ""
echo "[5/5] セットアップを確認中..."
echo "✓ プロジェクト構造:"
tree -L 2 -I 'venv|__pycache__|*.pyc'

echo ""
echo "========================================="
echo "セットアップ完了！"
echo "========================================="
echo ""
echo "次のステップ:"
echo ""
echo "1. Claude APIキーを設定:"
echo "   nano .env"
echo ""
echo "2. テスト動画を生成（アップロードなし）:"
echo "   python src/main.py --test"
echo ""
echo "3. YouTube API認証を設定（アップロードする場合）:"
echo "   - Google Cloud Consoleで OAuth 2.0 認証情報を作成"
echo "   - client_secrets.json を config/ に配置"
echo ""
echo "4. 動画を生成してYouTubeにアップロード:"
echo "   python src/main.py --upload --privacy private"
echo ""
echo "詳細はREADME.mdを参照してください"
echo ""
