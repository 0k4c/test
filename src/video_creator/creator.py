"""
動画生成モジュール
音声と字幕を組み合わせてYouTubeショート動画を生成
"""

import os
from typing import Dict, List, Optional, Tuple
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from moviepy.editor import (
    VideoClip,
    AudioFileClip,
    TextClip,
    CompositeVideoClip,
    ColorClip,
    ImageClip
)
import textwrap


class VideoCreator:
    """YouTubeショート動画を生成するクラス"""

    def __init__(self, config: Optional[Dict] = None):
        """
        初期化

        Args:
            config: 設定辞書
        """
        self.config = config or {}

        # 動画設定
        self.resolution = tuple(self.config.get('resolution', [1080, 1920]))  # 縦型
        self.fps = self.config.get('fps', 30)
        self.bg_color = tuple(self.config.get('background_color', [30, 30, 40]))

        # 字幕設定
        self.subtitle_config = self.config.get('subtitles', {})
        self.font_size = self.subtitle_config.get('font_size', 80)
        self.font_color = self.subtitle_config.get('font_color', 'white')
        self.stroke_color = self.subtitle_config.get('stroke_color', 'black')
        self.stroke_width = self.subtitle_config.get('stroke_width', 3)
        self.subtitle_position = self.subtitle_config.get('position', 'center')
        self.max_chars_per_line = self.subtitle_config.get('max_chars_per_line', 20)

    def create_video(
        self,
        audio_path: str,
        script_data: Dict,
        output_path: str,
        background_image: Optional[str] = None
    ) -> str:
        """
        動画を生成

        Args:
            audio_path: 音声ファイルのパス
            script_data: 台本データ
            output_path: 出力動画パス
            background_image: 背景画像パス（Noneの場合は単色背景）

        Returns:
            生成された動画のパス
        """
        # 音声をロード
        audio = AudioFileClip(audio_path)
        duration = audio.duration

        # 背景を作成
        if background_image and os.path.exists(background_image):
            background = self._create_image_background(background_image, duration)
        else:
            background = self._create_color_background(duration)

        # 字幕を作成
        subtitle_clips = self._create_subtitles(script_data, duration)

        # 動画を合成
        video = CompositeVideoClip(
            [background] + subtitle_clips,
            size=self.resolution
        )

        # 音声を追加
        video = video.set_audio(audio)
        video = video.set_duration(duration)

        # 出力
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        video.write_videofile(
            output_path,
            fps=self.fps,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True,
            threads=4,
            preset='medium'
        )

        # クリーンアップ
        audio.close()
        video.close()

        return output_path

    def _create_color_background(self, duration: float) -> ColorClip:
        """単色の背景を作成"""
        return ColorClip(
            size=self.resolution,
            color=self.bg_color,
            duration=duration
        )

    def _create_image_background(self, image_path: str, duration: float) -> ImageClip:
        """画像背景を作成"""
        # 画像を読み込み
        img = Image.open(image_path)

        # リサイズ（アスペクト比を保ちつつ、画面を覆うようにクロップ）
        img_resized = self._resize_and_crop(img, self.resolution)

        # NumPy配列に変換
        img_array = np.array(img_resized)

        # ImageClipとして返す
        return ImageClip(img_array).set_duration(duration)

    def _resize_and_crop(self, img: Image.Image, target_size: Tuple[int, int]) -> Image.Image:
        """
        画像をリサイズしてクロップ

        Args:
            img: PIL Image
            target_size: (width, height)

        Returns:
            リサイズ＆クロップされた画像
        """
        target_w, target_h = target_size
        img_w, img_h = img.size

        # アスペクト比を計算
        target_ratio = target_w / target_h
        img_ratio = img_w / img_h

        if img_ratio > target_ratio:
            # 画像が横長 → 高さを合わせる
            new_h = target_h
            new_w = int(target_h * img_ratio)
        else:
            # 画像が縦長 → 幅を合わせる
            new_w = target_w
            new_h = int(target_w / img_ratio)

        # リサイズ
        img_resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

        # 中央でクロップ
        left = (new_w - target_w) // 2
        top = (new_h - target_h) // 2
        right = left + target_w
        bottom = top + target_h

        return img_resized.crop((left, top, right, bottom))

    def _create_subtitles(self, script_data: Dict, total_duration: float) -> List[TextClip]:
        """
        字幕クリップのリストを作成

        Args:
            script_data: 台本データ
            total_duration: 動画の総時間

        Returns:
            TextClipのリスト
        """
        segments = script_data.get('segments', [])
        if not segments:
            # セグメントがない場合は、台本全体を1つのセグメントとして扱う
            script_text = script_data.get('script', '')
            segments = [{'text': script_text, 'duration': total_duration}]

        subtitle_clips = []
        current_time = 0

        for segment in segments:
            text = segment['text']
            duration = segment.get('duration', 3.0)

            # 長すぎる場合は調整
            if current_time + duration > total_duration:
                duration = total_duration - current_time

            if duration <= 0:
                break

            # テキストを折り返し
            wrapped_text = self._wrap_text(text, self.max_chars_per_line)

            # TextClipを作成
            try:
                txt_clip = TextClip(
                    wrapped_text,
                    fontsize=self.font_size,
                    color=self.font_color,
                    stroke_color=self.stroke_color,
                    stroke_width=self.stroke_width,
                    method='caption',
                    size=(self.resolution[0] - 100, None),  # 左右にマージン
                    align='center'
                )

                # 位置を設定
                if self.subtitle_position == 'top':
                    txt_clip = txt_clip.set_position(('center', 100))
                elif self.subtitle_position == 'bottom':
                    txt_clip = txt_clip.set_position(('center', self.resolution[1] - 300))
                else:  # center
                    txt_clip = txt_clip.set_position('center')

                # 時間を設定
                txt_clip = txt_clip.set_start(current_time).set_duration(duration)

                subtitle_clips.append(txt_clip)

            except Exception as e:
                print(f"字幕作成エラー: {e}")
                print(f"テキスト: {text}")

            current_time += duration

        return subtitle_clips

    def _wrap_text(self, text: str, max_chars: int) -> str:
        """
        テキストを指定文字数で折り返し

        Args:
            text: 元のテキスト
            max_chars: 1行の最大文字数

        Returns:
            折り返されたテキスト
        """
        # 日本語対応の簡易折り返し
        lines = []
        current_line = ""

        for char in text:
            if char == '\n':
                lines.append(current_line)
                current_line = ""
            elif len(current_line) >= max_chars:
                lines.append(current_line)
                current_line = char
            else:
                current_line += char

        if current_line:
            lines.append(current_line)

        return '\n'.join(lines)

    def create_thumbnail(
        self,
        title: str,
        output_path: str,
        background_image: Optional[str] = None
    ) -> str:
        """
        サムネイルを生成

        Args:
            title: 動画タイトル
            output_path: 出力パス
            background_image: 背景画像パス

        Returns:
            サムネイルのパス
        """
        # サムネイルサイズ（YouTubeショート用）
        thumb_size = (1080, 1920)

        # 背景を作成
        if background_image and os.path.exists(background_image):
            img = Image.open(background_image)
            img = self._resize_and_crop(img, thumb_size)
        else:
            img = Image.new('RGB', thumb_size, color=self.bg_color)

        # オーバーレイ（暗くする）
        overlay = Image.new('RGBA', thumb_size, (0, 0, 0, 150))
        img = img.convert('RGBA')
        img = Image.alpha_composite(img, overlay)

        # テキストを描画
        draw = ImageDraw.Draw(img)

        # フォント（システムフォントを使用）
        try:
            # 日本語フォントを探す
            font_paths = [
                '/usr/share/fonts/truetype/fonts-japanese-gothic.ttf',
                '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',
                '/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc',
                'C:\\Windows\\Fonts\\msgothic.ttc',
            ]
            font = None
            for font_path in font_paths:
                if os.path.exists(font_path):
                    font = ImageFont.truetype(font_path, 100)
                    break

            if font is None:
                font = ImageFont.load_default()

        except Exception:
            font = ImageFont.load_default()

        # テキストを折り返し
        wrapped_title = self._wrap_text(title, 15)

        # テキストの位置を計算（中央）
        bbox = draw.textbbox((0, 0), wrapped_title, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        x = (thumb_size[0] - text_width) // 2
        y = (thumb_size[1] - text_height) // 2

        # 影を描画
        shadow_offset = 5
        draw.text((x + shadow_offset, y + shadow_offset), wrapped_title, font=font, fill=(0, 0, 0, 255))

        # テキストを描画
        draw.text((x, y), wrapped_title, font=font, fill=(255, 255, 255, 255))

        # 保存
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        img = img.convert('RGB')
        img.save(output_path)

        return output_path


if __name__ == "__main__":
    # テスト実行
    creator = VideoCreator({
        'resolution': [1080, 1920],
        'fps': 30,
        'background_color': [30, 30, 40],
        'subtitles': {
            'font_size': 80,
            'font_color': 'white',
            'stroke_color': 'black',
            'stroke_width': 3,
            'position': 'center',
            'max_chars_per_line': 20
        }
    })

    # サンプルデータ
    script_data = {
        'title': 'テスト動画',
        'script': 'これはテスト動画です。',
        'segments': [
            {'text': 'みなさん、こんにちは！', 'duration': 2.0},
            {'text': '今日は驚きの雑学をお届けします。', 'duration': 3.0},
            {'text': 'バナナは実は草なんです！', 'duration': 3.0}
        ]
    }

    print("動画を生成中...")
    # 注: 実行にはdata/audio/test_audio.mp3が必要
    # creator.create_video(
    #     audio_path="data/audio/test_audio.mp3",
    #     script_data=script_data,
    #     output_path="data/videos/test_video.mp4"
    # )
    print("✓ スクリプトは正常に読み込まれました")
