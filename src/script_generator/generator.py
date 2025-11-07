"""
台本生成モジュール
Claude APIを使用してYouTubeショート用の台本を自動生成
"""

import os
import json
import random
from datetime import datetime
from typing import Dict, List, Optional
from anthropic import Anthropic


class ScriptGenerator:
    """YouTubeショート動画の台本を生成するクラス"""

    def __init__(self, api_key: Optional[str] = None, config: Optional[Dict] = None):
        """
        初期化

        Args:
            api_key: Anthropic APIキー（Noneの場合は環境変数から取得）
            config: 設定辞書
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY が設定されていません")

        self.client = Anthropic(api_key=self.api_key)
        self.config = config or {}

    def generate_script(
        self,
        genre: str,
        topic: Optional[str] = None,
        length: str = "medium",
        style: str = "engaging"
    ) -> Dict:
        """
        台本を生成

        Args:
            genre: ジャンル (trivia, lifehack, history, etc.)
            topic: 具体的なトピック（Noneの場合は自動生成）
            length: 長さ (short=20-30s, medium=40-50s, long=50-60s)
            style: スタイル (engaging, educational, casual)

        Returns:
            台本情報を含む辞書
        """
        # 長さに応じた文字数の目安
        length_mapping = {
            "short": (100, 150),
            "medium": (200, 250),
            "long": (250, 300)
        }

        min_chars, max_chars = length_mapping.get(length, (200, 250))

        # プロンプト作成
        prompt = self._create_prompt(genre, topic, min_chars, max_chars, style)

        # Claude APIで生成
        response = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        # レスポンスをパース
        content = response.content[0].text
        script_data = self._parse_response(content)

        # メタデータを追加
        script_data['metadata'] = {
            'genre': genre,
            'topic': topic,
            'length': length,
            'style': style,
            'generated_at': datetime.now().isoformat(),
            'model': 'claude-3-5-sonnet-20241022'
        }

        return script_data

    def _create_prompt(
        self,
        genre: str,
        topic: Optional[str],
        min_chars: int,
        max_chars: int,
        style: str
    ) -> str:
        """プロンプトを作成"""

        genre_descriptions = {
            'trivia': '面白くて役立つ雑学・豆知識',
            'lifehack': '生活を便利にするライフハック',
            'history': '歴史の知られざる面白い話',
            'english': '実用的な英語学習コンテンツ',
            'business': 'ビジネスに役立つ知識',
            'psychology': '心理学の面白い話',
            'money': 'お金に関する賢い知識'
        }

        genre_desc = genre_descriptions.get(genre, '教育的で面白いコンテンツ')

        topic_instruction = f"トピック: {topic}" if topic else "魅力的で視聴者が興味を持つトピックを選んでください"

        prompt = f"""あなたはYouTubeショート動画の台本ライターです。
以下の条件で、バズる可能性の高い魅力的な台本を作成してください。

【条件】
- ジャンル: {genre_desc}
- {topic_instruction}
- 長さ: {min_chars}〜{max_chars}文字程度
- スタイル: {style}（視聴者を引き込む語り口）
- 対象: 日本のYouTubeショート視聴者

【重要なポイント】
1. **冒頭3秒が勝負**: 最初の一文で視聴者の興味を引く
2. **簡潔で分かりやすい**: 1文は短く、リズム良く
3. **意外性と驚き**: 「え、そうなの！？」と思わせる内容
4. **具体的な数字や事例**: 抽象的でなく具体的に
5. **最後にフック**: 「いいねとフォローお願いします」などは不要。内容で締める

【出力形式】
以下のJSON形式で出力してください：

{{
  "title": "魅力的なタイトル（30文字以内）",
  "hook": "冒頭の引きのセリフ（20文字程度）",
  "script": "台本の本文全体",
  "segments": [
    {{"text": "セグメント1のテキスト", "duration": 3.5}},
    {{"text": "セグメント2のテキスト", "duration": 4.0}},
    ...
  ],
  "tags": ["関連タグ1", "関連タグ2", "関連タグ3"],
  "description": "動画説明文（100文字程度）"
}}

注意: JSON以外のテキストは出力しないでください。"""

        return prompt

    def _parse_response(self, content: str) -> Dict:
        """Claude APIのレスポンスをパース"""
        try:
            # JSONブロックを抽出
            if '```json' in content:
                content = content.split('```json')[1].split('```')[0]
            elif '```' in content:
                content = content.split('```')[1].split('```')[0]

            data = json.loads(content.strip())

            # 必須フィールドのチェック
            required_fields = ['title', 'script', 'segments']
            for field in required_fields:
                if field not in data:
                    raise ValueError(f"必須フィールド '{field}' が見つかりません")

            return data

        except json.JSONDecodeError as e:
            raise ValueError(f"JSONのパースに失敗しました: {e}\n\nContent: {content}")

    def save_script(self, script_data: Dict, output_path: str):
        """台本をJSONファイルとして保存"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(script_data, f, ensure_ascii=False, indent=2)

        print(f"台本を保存しました: {output_path}")

    def generate_multiple(
        self,
        count: int,
        genres: Optional[List[str]] = None,
        **kwargs
    ) -> List[Dict]:
        """
        複数の台本を生成

        Args:
            count: 生成する台本の数
            genres: ジャンルのリスト（Noneの場合はランダム）
            **kwargs: generate_scriptに渡す追加パラメータ

        Returns:
            台本データのリスト
        """
        if genres is None:
            genres = ['trivia', 'lifehack', 'history', 'psychology', 'money']

        scripts = []
        for i in range(count):
            genre = random.choice(genres)
            print(f"\n[{i+1}/{count}] {genre} の台本を生成中...")

            try:
                script = self.generate_script(genre=genre, **kwargs)
                scripts.append(script)
                print(f"✓ タイトル: {script['title']}")
            except Exception as e:
                print(f"✗ エラー: {e}")
                continue

        return scripts


if __name__ == "__main__":
    # テスト実行
    from dotenv import load_dotenv
    load_dotenv()

    generator = ScriptGenerator()

    # 1つ生成
    print("=== 台本生成テスト ===\n")
    script = generator.generate_script(
        genre="trivia",
        length="medium"
    )

    print(f"\nタイトル: {script['title']}")
    print(f"\n台本:\n{script['script']}")
    print(f"\nセグメント数: {len(script['segments'])}")

    # 保存
    generator.save_script(script, "data/scripts/test_script.json")
