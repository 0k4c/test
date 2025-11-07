#!/usr/bin/env python3
"""
サンプル背景画像を生成するスクリプト
グラデーション背景を作成
"""

import os
from PIL import Image, ImageDraw
import numpy as np


def create_gradient_image(width, height, color1, color2, output_path):
    """
    グラデーション背景画像を生成

    Args:
        width: 幅
        height: 高さ
        color1: 開始色 (R, G, B)
        color2: 終了色 (R, G, B)
        output_path: 出力パス
    """
    # 画像を作成
    img = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(img)

    # グラデーションを描画
    for y in range(height):
        # 線形補間で色を計算
        ratio = y / height
        r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
        b = int(color1[2] * (1 - ratio) + color2[2] * ratio)

        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # 保存
    img.save(output_path)
    print(f"✓ 生成: {output_path}")


def main():
    """メイン関数"""
    output_dir = "data/images"
    os.makedirs(output_dir, exist_ok=True)

    # YouTubeショート用のサイズ（縦型 9:16）
    width, height = 1080, 1920

    # サンプル背景パターン
    backgrounds = [
        {
            'name': 'blue_gradient.jpg',
            'color1': (30, 60, 114),
            'color2': (42, 82, 152)
        },
        {
            'name': 'purple_gradient.jpg',
            'color1': (88, 28, 135),
            'color2': (139, 92, 246)
        },
        {
            'name': 'orange_gradient.jpg',
            'color1': (194, 65, 12),
            'color2': (251, 146, 60)
        },
        {
            'name': 'green_gradient.jpg',
            'color1': (21, 94, 117),
            'color2': (74, 222, 128)
        },
        {
            'name': 'red_gradient.jpg',
            'color1': (127, 29, 29),
            'color2': (239, 68, 68)
        },
        {
            'name': 'dark_gradient.jpg',
            'color1': (15, 23, 42),
            'color2': (51, 65, 85)
        }
    ]

    print("サンプル背景画像を生成中...\n")

    for bg in backgrounds:
        output_path = os.path.join(output_dir, bg['name'])
        create_gradient_image(
            width=width,
            height=height,
            color1=bg['color1'],
            color2=bg['color2'],
            output_path=output_path
        )

    print(f"\n合計 {len(backgrounds)} 枚の背景画像を生成しました")
    print(f"保存先: {output_dir}/")


if __name__ == "__main__":
    main()
