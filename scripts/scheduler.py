#!/usr/bin/env python3
"""
スケジュール実行スクリプト
定期的にYouTubeショート動画を生成・投稿
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import schedule
import time
import yaml
from datetime import datetime
from main import YouTubeShortsPipeline


def job(pipeline, genres, upload=True):
    """
    定期実行するジョブ

    Args:
        pipeline: YouTubeShortsPipelineインスタンス
        genres: ジャンルのリスト
        upload: YouTubeにアップロードするか
    """
    print(f"\n{'='*60}")
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] スケジュール実行開始")
    print(f"{'='*60}\n")

    try:
        import random
        genre = random.choice(genres)

        result = pipeline.generate_video(
            genre=genre,
            upload=upload,
            privacy_status="public"
        )

        print(f"\n✓ 動画生成完了")
        if upload and result.get('upload_result', {}).get('status') == 'success':
            print(f"✓ YouTubeにアップロード済み")
            print(f"  URL: {result['upload_result']['shorts_url']}")

    except Exception as e:
        print(f"\n✗ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()


def main():
    """メイン関数"""
    # 設定を読み込み
    config_path = 'config/config.yaml'
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    # スケジュール設定を取得
    schedule_config = config.get('schedule', {})
    auto_mode = schedule_config.get('auto_mode', False)
    times = schedule_config.get('times', ['08:00', '12:00', '18:00'])

    if not auto_mode:
        print("自動モードが無効です。config/config.yaml で auto_mode: true に設定してください。")
        return

    # パイプラインを初期化
    pipeline = YouTubeShortsPipeline(config_path=config_path)

    # ジャンルを設定
    genres = ['trivia', 'lifehack', 'history', 'psychology', 'money']

    # スケジュールを登録
    print("=" * 60)
    print("YouTubeショート動画自動投稿スケジューラー")
    print("=" * 60)
    print(f"\n投稿スケジュール:")

    for time_str in times:
        schedule.every().day.at(time_str).do(job, pipeline, genres, upload=True)
        print(f"  - 毎日 {time_str}")

    print(f"\n対象ジャンル: {', '.join(genres)}")
    print(f"\nスケジューラーを起動しました...")
    print(f"終了するには Ctrl+C を押してください\n")

    # スケジュールを実行
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # 1分ごとにチェック

    except KeyboardInterrupt:
        print("\n\nスケジューラーを停止しました")


if __name__ == "__main__":
    main()
