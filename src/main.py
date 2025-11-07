#!/usr/bin/env python3
"""
YouTubeショート動画自動生成・投稿システム
メインオーケストレーター
"""

import os
import sys
import argparse
import yaml
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# モジュールのインポート
from script_generator import ScriptGenerator
from tts import TTSynthesizer
from video_creator import VideoCreator
from youtube_uploader import YouTubeUploader


class YouTubeShortsPipeline:
    """YouTubeショート動画を自動生成・投稿するパイプライン"""

    def __init__(self, config_path: str = 'config/config.yaml'):
        """
        初期化

        Args:
            config_path: 設定ファイルのパス
        """
        # 環境変数を読み込み
        load_dotenv()

        # 設定を読み込み
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        # 各モジュールを初期化
        self.script_generator = ScriptGenerator(config=self.config.get('content'))
        self.tts_synthesizer = TTSynthesizer(config=self.config.get('tts'))
        self.video_creator = VideoCreator(config=self.config.get('video'))

        # YouTubeアップローダーは初期化を遅延（認証が必要な場合のみ）
        self.youtube_uploader = None

        # パス設定
        self.paths = self.config.get('paths', {})

    def generate_video(
        self,
        genre: str = None,
        topic: str = None,
        upload: bool = False,
        privacy_status: str = "public"
    ) -> dict:
        """
        動画を1本生成

        Args:
            genre: ジャンル
            topic: トピック
            upload: YouTubeにアップロードするか
            privacy_status: 公開設定

        Returns:
            生成結果の辞書
        """
        print("\n" + "=" * 60)
        print("YouTubeショート動画生成パイプライン")
        print("=" * 60 + "\n")

        # タイムスタンプ
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # 1. 台本生成
        print("[1/5] 台本を生成中...")
        if not genre:
            genre = self.config.get('content', {}).get('default_genre', 'trivia')

        script_data = self.script_generator.generate_script(
            genre=genre,
            topic=topic,
            length=self.config.get('content', {}).get('script_length', 'medium')
        )

        print(f"✓ タイトル: {script_data['title']}")
        print(f"  ジャンル: {genre}")

        # 台本を保存
        script_path = os.path.join(self.paths.get('scripts', 'data/scripts'), f"{timestamp}.json")
        self.script_generator.save_script(script_data, script_path)

        # 2. 音声合成
        print("\n[2/5] 音声を合成中...")
        audio_path = os.path.join(self.paths.get('audio', 'data/audio'), f"{timestamp}.mp3")

        audio_info = self.tts_synthesizer.synthesize_from_script(
            script_data=script_data,
            output_path=audio_path
        )

        print(f"✓ 音声生成完了: {audio_info['duration']:.2f}秒")

        # 3. 動画生成
        print("\n[3/5] 動画を生成中...")
        video_path = os.path.join(self.paths.get('videos', 'data/videos'), f"{timestamp}.mp4")

        # 背景画像を選択（ある場合）
        background_image = self._get_random_background_image()

        self.video_creator.create_video(
            audio_path=audio_path,
            script_data=script_data,
            output_path=video_path,
            background_image=background_image
        )

        print(f"✓ 動画生成完了: {video_path}")

        # 4. サムネイル生成
        print("\n[4/5] サムネイルを生成中...")
        thumbnail_path = os.path.join(self.paths.get('thumbnails', 'data/thumbnails'), f"{timestamp}.jpg")

        self.video_creator.create_thumbnail(
            title=script_data['title'],
            output_path=thumbnail_path,
            background_image=background_image
        )

        print(f"✓ サムネイル生成完了: {thumbnail_path}")

        # 5. YouTubeにアップロード
        result = {
            'script_path': script_path,
            'audio_path': audio_path,
            'video_path': video_path,
            'thumbnail_path': thumbnail_path,
            'script_data': script_data,
            'audio_duration': audio_info['duration'],
            'timestamp': timestamp
        }

        if upload:
            print("\n[5/5] YouTubeにアップロード中...")
            if self.youtube_uploader is None:
                youtube_config = self.config.get('api', {})
                client_secrets = youtube_config.get('youtube_client_secrets', 'config/client_secrets.json')
                self.youtube_uploader = YouTubeUploader(client_secrets_file=client_secrets)

            upload_result = self.youtube_uploader.upload_from_script(
                video_path=video_path,
                script_data=script_data,
                thumbnail_path=thumbnail_path,
                privacy_status=privacy_status
            )

            result['upload_result'] = upload_result

            if upload_result.get('status') == 'success':
                print(f"✓ アップロード成功！")
                print(f"  ショートURL: {upload_result['shorts_url']}")
            else:
                print(f"✗ アップロード失敗: {upload_result.get('error', '不明なエラー')}")
        else:
            print("\n[5/5] アップロードはスキップされました")

        print("\n" + "=" * 60)
        print("完了！")
        print("=" * 60 + "\n")

        return result

    def _get_random_background_image(self) -> str:
        """ランダムに背景画像を選択"""
        images_dir = self.paths.get('images', 'data/images')

        if not os.path.exists(images_dir):
            return None

        images = [f for f in os.listdir(images_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]

        if not images:
            return None

        import random
        selected = random.choice(images)
        return os.path.join(images_dir, selected)

    def generate_multiple(
        self,
        count: int,
        genres: list = None,
        upload: bool = False,
        delay: int = 0
    ):
        """
        複数の動画を生成

        Args:
            count: 生成する動画の数
            genres: ジャンルのリスト
            upload: YouTubeにアップロードするか
            delay: 動画生成間の待機時間（秒）
        """
        import time
        import random

        if genres is None:
            genres = ['trivia', 'lifehack', 'history', 'psychology', 'money']

        results = []

        for i in range(count):
            print(f"\n動画 {i+1}/{count} を生成中...")

            genre = random.choice(genres)

            try:
                result = self.generate_video(
                    genre=genre,
                    upload=upload
                )
                results.append(result)

                # 待機
                if delay > 0 and i < count - 1:
                    print(f"\n{delay}秒待機中...")
                    time.sleep(delay)

            except Exception as e:
                print(f"✗ エラーが発生しました: {e}")
                import traceback
                traceback.print_exc()
                continue

        # サマリー
        print("\n" + "=" * 60)
        print(f"完了: {len(results)}/{count} 本の動画を生成しました")
        print("=" * 60)

        return results


def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='YouTubeショート動画自動生成システム')

    parser.add_argument(
        '--config',
        default='config/config.yaml',
        help='設定ファイルのパス'
    )

    parser.add_argument(
        '--genre',
        choices=['trivia', 'lifehack', 'history', 'english', 'business', 'psychology', 'money'],
        help='動画のジャンル'
    )

    parser.add_argument(
        '--topic',
        help='動画のトピック'
    )

    parser.add_argument(
        '--count',
        type=int,
        default=1,
        help='生成する動画の数'
    )

    parser.add_argument(
        '--upload',
        action='store_true',
        help='YouTubeにアップロードする'
    )

    parser.add_argument(
        '--privacy',
        choices=['public', 'unlisted', 'private'],
        default='public',
        help='動画の公開設定'
    )

    parser.add_argument(
        '--delay',
        type=int,
        default=0,
        help='複数生成時の待機時間（秒）'
    )

    parser.add_argument(
        '--test',
        action='store_true',
        help='テストモード（アップロードなし）'
    )

    args = parser.parse_args()

    # パイプラインを初期化
    try:
        pipeline = YouTubeShortsPipeline(config_path=args.config)
    except FileNotFoundError:
        print(f"エラー: 設定ファイルが見つかりません: {args.config}")
        sys.exit(1)
    except Exception as e:
        print(f"エラー: 初期化に失敗しました: {e}")
        sys.exit(1)

    # テストモードの場合はアップロードを無効化
    upload = args.upload and not args.test

    if args.test:
        print("\n*** テストモード: YouTubeへのアップロードはスキップされます ***\n")

    # 動画生成
    try:
        if args.count == 1:
            # 1本だけ生成
            pipeline.generate_video(
                genre=args.genre,
                topic=args.topic,
                upload=upload,
                privacy_status=args.privacy
            )
        else:
            # 複数生成
            genres = [args.genre] if args.genre else None
            pipeline.generate_multiple(
                count=args.count,
                genres=genres,
                upload=upload,
                delay=args.delay
            )

    except KeyboardInterrupt:
        print("\n\n中断されました")
        sys.exit(0)
    except Exception as e:
        print(f"\nエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
