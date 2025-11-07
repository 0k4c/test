"""
音声合成モジュール
テキストから音声を生成
"""

import os
from typing import Optional, Dict, List
from gtts import gTTS
from pydub import AudioSegment
import tempfile


class TTSynthesizer:
    """テキスト読み上げ（TTS）を行うクラス"""

    def __init__(self, config: Optional[Dict] = None):
        """
        初期化

        Args:
            config: 設定辞書
        """
        self.config = config or {}
        self.engine = self.config.get('engine', 'gtts')
        self.language = self.config.get('language', 'ja')
        self.speed = self.config.get('speed', 1.0)

    def synthesize(
        self,
        text: str,
        output_path: str,
        speed: Optional[float] = None
    ) -> str:
        """
        テキストから音声を生成

        Args:
            text: 読み上げるテキスト
            output_path: 出力ファイルパス
            speed: 再生速度（1.0が標準、1.2で1.2倍速）

        Returns:
            生成された音声ファイルのパス
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        if self.engine == 'gtts':
            return self._synthesize_gtts(text, output_path, speed)
        else:
            raise ValueError(f"サポートされていないTTSエンジン: {self.engine}")

    def _synthesize_gtts(
        self,
        text: str,
        output_path: str,
        speed: Optional[float] = None
    ) -> str:
        """Google TTS (gTTS) で音声を生成"""
        # 一時ファイルに保存
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        temp_path = temp_file.name
        temp_file.close()

        try:
            # gTTSで音声生成
            tts = gTTS(text=text, lang=self.language, slow=False)
            tts.save(temp_path)

            # 速度調整が必要な場合
            speed = speed or self.speed
            if speed != 1.0:
                audio = AudioSegment.from_mp3(temp_path)
                # 速度変更（ピッチは変えずに）
                audio = self._change_speed(audio, speed)
                audio.export(output_path, format='mp3')
            else:
                # そのままコピー
                import shutil
                shutil.copy(temp_path, output_path)

        finally:
            # 一時ファイルを削除
            if os.path.exists(temp_path):
                os.remove(temp_path)

        return output_path

    def _change_speed(self, audio: AudioSegment, speed: float) -> AudioSegment:
        """
        音声の速度を変更（ピッチは維持）

        Args:
            audio: AudioSegmentオブジェクト
            speed: 速度倍率

        Returns:
            速度変更後のAudioSegment
        """
        # サンプルレートを変更して速度調整
        sound_with_altered_frame_rate = audio._spawn(
            audio.raw_data,
            overrides={"frame_rate": int(audio.frame_rate * speed)}
        )
        # 元のサンプルレートに戻す（ピッチ維持）
        return sound_with_altered_frame_rate.set_frame_rate(audio.frame_rate)

    def synthesize_segments(
        self,
        segments: List[Dict],
        output_dir: str,
        speed: Optional[float] = None
    ) -> List[str]:
        """
        複数のセグメントを個別に音声合成

        Args:
            segments: セグメントのリスト [{"text": "...", "duration": 3.5}, ...]
            output_dir: 出力ディレクトリ
            speed: 再生速度

        Returns:
            生成された音声ファイルパスのリスト
        """
        os.makedirs(output_dir, exist_ok=True)

        audio_files = []
        for i, segment in enumerate(segments):
            text = segment['text']
            output_path = os.path.join(output_dir, f"segment_{i:03d}.mp3")

            print(f"セグメント {i+1}/{len(segments)} を音声合成中...")
            self.synthesize(text, output_path, speed)
            audio_files.append(output_path)

        return audio_files

    def combine_audio_files(
        self,
        audio_files: List[str],
        output_path: str,
        silence_duration: int = 300
    ) -> str:
        """
        複数の音声ファイルを結合

        Args:
            audio_files: 音声ファイルパスのリスト
            output_path: 出力ファイルパス
            silence_duration: セグメント間の無音時間（ミリ秒）

        Returns:
            結合された音声ファイルのパス
        """
        combined = AudioSegment.empty()
        silence = AudioSegment.silent(duration=silence_duration)

        for i, audio_file in enumerate(audio_files):
            audio = AudioSegment.from_mp3(audio_file)
            combined += audio

            # 最後以外は無音を追加
            if i < len(audio_files) - 1:
                combined += silence

        # 出力
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        combined.export(output_path, format='mp3')

        return output_path

    def get_audio_duration(self, audio_path: str) -> float:
        """
        音声ファイルの長さを取得（秒）

        Args:
            audio_path: 音声ファイルパス

        Returns:
            音声の長さ（秒）
        """
        audio = AudioSegment.from_mp3(audio_path)
        return len(audio) / 1000.0  # ミリ秒から秒に変換

    def synthesize_from_script(
        self,
        script_data: Dict,
        output_path: str,
        speed: Optional[float] = None
    ) -> Dict:
        """
        台本データから音声を生成

        Args:
            script_data: 台本データ（script_generator の出力）
            output_path: 出力ファイルパス
            speed: 再生速度

        Returns:
            音声情報を含む辞書
        """
        # 台本全体を一つの音声として生成
        script_text = script_data['script']
        self.synthesize(script_text, output_path, speed)

        duration = self.get_audio_duration(output_path)

        return {
            'audio_path': output_path,
            'duration': duration,
            'text': script_text
        }


if __name__ == "__main__":
    # テスト実行
    synthesizer = TTSynthesizer()

    # サンプルテキスト
    test_text = """
    みなさん、こんにちは！
    今日は驚きの雑学をお届けします。
    実は、バナナは木になる果物ではなく、草になる果物なんです。
    信じられますか？
    """

    output_path = "data/audio/test_audio.mp3"
    print("音声を生成中...")
    synthesizer.synthesize(test_text.strip(), output_path)

    duration = synthesizer.get_audio_duration(output_path)
    print(f"✓ 音声生成完了: {output_path}")
    print(f"  長さ: {duration:.2f}秒")
