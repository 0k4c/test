"""
YouTubeアップロードモジュール
YouTube Data API v3を使用して動画をアップロード
"""

import os
import pickle
from typing import Dict, List, Optional
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError


class YouTubeUploader:
    """YouTube動画をアップロードするクラス"""

    # OAuth 2.0 スコープ
    SCOPES = ['https://www.googleapis.com/auth/youtube.upload']

    def __init__(self, client_secrets_file: str, credentials_file: str = 'config/youtube_credentials.pickle'):
        """
        初期化

        Args:
            client_secrets_file: OAuth 2.0クライアントシークレットファイルのパス
            credentials_file: 認証情報を保存するファイルのパス
        """
        self.client_secrets_file = client_secrets_file
        self.credentials_file = credentials_file
        self.youtube = None

        # 認証
        self._authenticate()

    def _authenticate(self):
        """YouTube APIの認証を行う"""
        creds = None

        # 保存済みの認証情報を読み込み
        if os.path.exists(self.credentials_file):
            with open(self.credentials_file, 'rb') as token:
                creds = pickle.load(token)

        # 認証情報が無効な場合は再認証
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    print(f"認証情報のリフレッシュに失敗: {e}")
                    creds = None

            if not creds:
                if not os.path.exists(self.client_secrets_file):
                    raise FileNotFoundError(
                        f"クライアントシークレットファイルが見つかりません: {self.client_secrets_file}\n"
                        "Google Cloud Consoleで OAuth 2.0 認証情報を作成し、ダウンロードしてください。"
                    )

                flow = InstalledAppFlow.from_client_secrets_file(
                    self.client_secrets_file,
                    self.SCOPES
                )
                creds = flow.run_local_server(port=0)

            # 認証情報を保存
            os.makedirs(os.path.dirname(self.credentials_file), exist_ok=True)
            with open(self.credentials_file, 'wb') as token:
                pickle.dump(creds, token)

        # YouTube APIクライアントを構築
        self.youtube = build('youtube', 'v3', credentials=creds)

    def upload_video(
        self,
        video_path: str,
        title: str,
        description: str = "",
        tags: Optional[List[str]] = None,
        category_id: str = "27",  # Education
        privacy_status: str = "public",
        thumbnail_path: Optional[str] = None
    ) -> Dict:
        """
        動画をYouTubeにアップロード

        Args:
            video_path: 動画ファイルのパス
            title: 動画のタイトル
            description: 動画の説明
            tags: タグのリスト
            category_id: カテゴリID（27=Education）
            privacy_status: 公開設定（public, unlisted, private）
            thumbnail_path: サムネイル画像のパス

        Returns:
            アップロード結果の辞書
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"動画ファイルが見つかりません: {video_path}")

        # タグのデフォルト値
        if tags is None:
            tags = ["shorts", "ショート動画"]

        # #Shorts を説明文に追加（必須）
        if "#Shorts" not in description and "#shorts" not in description:
            description = "#Shorts\n\n" + description

        # リクエストボディ
        body = {
            'snippet': {
                'title': title,
                'description': description,
                'tags': tags,
                'categoryId': category_id
            },
            'status': {
                'privacyStatus': privacy_status,
                'selfDeclaredMadeForKids': False
            }
        }

        # メディアファイル
        media = MediaFileUpload(
            video_path,
            chunksize=-1,
            resumable=True,
            mimetype='video/mp4'
        )

        try:
            # アップロードリクエスト
            request = self.youtube.videos().insert(
                part='snippet,status',
                body=body,
                media_body=media
            )

            # アップロード実行
            response = None
            print(f"'{title}' をアップロード中...")

            while response is None:
                status, response = request.next_chunk()
                if status:
                    progress = int(status.progress() * 100)
                    print(f"進捗: {progress}%")

            print(f"✓ アップロード完了！")
            print(f"  動画ID: {response['id']}")
            print(f"  URL: https://www.youtube.com/watch?v={response['id']}")
            print(f"  ショートURL: https://youtube.com/shorts/{response['id']}")

            # サムネイルをアップロード
            if thumbnail_path and os.path.exists(thumbnail_path):
                self._upload_thumbnail(response['id'], thumbnail_path)

            return {
                'video_id': response['id'],
                'url': f"https://www.youtube.com/watch?v={response['id']}",
                'shorts_url': f"https://youtube.com/shorts/{response['id']}",
                'title': title,
                'status': 'success'
            }

        except HttpError as e:
            error_message = f"アップロードエラー: {e}"
            print(f"✗ {error_message}")

            return {
                'status': 'error',
                'error': error_message
            }

    def _upload_thumbnail(self, video_id: str, thumbnail_path: str):
        """
        サムネイルをアップロード

        Args:
            video_id: 動画ID
            thumbnail_path: サムネイル画像のパス
        """
        try:
            self.youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(thumbnail_path)
            ).execute()
            print(f"✓ サムネイルをアップロードしました")
        except HttpError as e:
            print(f"✗ サムネイルのアップロードに失敗: {e}")

    def upload_from_script(
        self,
        video_path: str,
        script_data: Dict,
        thumbnail_path: Optional[str] = None,
        privacy_status: str = "public"
    ) -> Dict:
        """
        台本データを使用して動画をアップロード

        Args:
            video_path: 動画ファイルのパス
            script_data: 台本データ
            thumbnail_path: サムネイル画像のパス
            privacy_status: 公開設定

        Returns:
            アップロード結果
        """
        title = script_data.get('title', '無題の動画')
        description = script_data.get('description', '')
        tags = script_data.get('tags', [])

        # ハッシュタグを追加
        if not description:
            description = script_data.get('script', '')[:200] + "..."

        return self.upload_video(
            video_path=video_path,
            title=title,
            description=description,
            tags=tags,
            privacy_status=privacy_status,
            thumbnail_path=thumbnail_path
        )

    def get_channel_info(self) -> Dict:
        """
        チャンネル情報を取得

        Returns:
            チャンネル情報の辞書
        """
        try:
            response = self.youtube.channels().list(
                part='snippet,statistics',
                mine=True
            ).execute()

            if 'items' in response and len(response['items']) > 0:
                channel = response['items'][0]
                return {
                    'title': channel['snippet']['title'],
                    'channel_id': channel['id'],
                    'subscriber_count': channel['statistics'].get('subscriberCount', 'N/A'),
                    'view_count': channel['statistics'].get('viewCount', 'N/A'),
                    'video_count': channel['statistics'].get('videoCount', 'N/A')
                }
            else:
                return {'error': 'チャンネルが見つかりませんでした'}

        except HttpError as e:
            return {'error': f'エラー: {e}'}


if __name__ == "__main__":
    # テスト実行
    import sys

    if len(sys.argv) < 2:
        print("使い方: python uploader.py <video_path>")
        sys.exit(1)

    video_path = sys.argv[1]

    try:
        uploader = YouTubeUploader(
            client_secrets_file='config/client_secrets.json'
        )

        # チャンネル情報を表示
        channel_info = uploader.get_channel_info()
        print(f"\nチャンネル: {channel_info.get('title', 'N/A')}")
        print(f"登録者数: {channel_info.get('subscriber_count', 'N/A')}")
        print(f"総再生回数: {channel_info.get('view_count', 'N/A')}\n")

        # 動画をアップロード（テスト）
        result = uploader.upload_video(
            video_path=video_path,
            title="テスト動画",
            description="#Shorts\n\nこれはテスト動画です。",
            tags=["test", "shorts"],
            privacy_status="private"  # テストなのでprivate
        )

        if result['status'] == 'success':
            print(f"\n動画URL: {result['url']}")
        else:
            print(f"\nエラー: {result.get('error', '不明なエラー')}")

    except FileNotFoundError as e:
        print(f"\nエラー: {e}")
        print("\nYouTube Data API の設定が必要です:")
        print("1. https://console.cloud.google.com/ にアクセス")
        print("2. 新しいプロジェクトを作成")
        print("3. YouTube Data API v3 を有効化")
        print("4. OAuth 2.0 認証情報を作成")
        print("5. client_secrets.json をダウンロードして config/ に配置")
