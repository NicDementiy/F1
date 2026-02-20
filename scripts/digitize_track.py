#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

import cv2
import numpy as np


def largest_component(mask: np.ndarray) -> np.ndarray:
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if num_labels <= 1:
        return mask

    largest_label = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    component = np.zeros_like(mask)
    component[labels == largest_label] = 255
    return component


def preprocess(image_path: Path, blur_kernel: int, threshold: int) -> tuple[np.ndarray, np.ndarray]:
    image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise FileNotFoundError(f"Image not found: {image_path}")

    kernel = max(3, blur_kernel | 1)
    blurred = cv2.GaussianBlur(image, (kernel, kernel), 0)

    if threshold < 0:
        _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    else:
        _, binary = cv2.threshold(blurred, threshold, 255, cv2.THRESH_BINARY_INV)

    close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    open_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, close_kernel)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, open_kernel)
    cleaned = largest_component(cleaned)
    return image, cleaned


def build_render_image(mask: np.ndarray, color: tuple[int, int, int]) -> np.ndarray:
    h, w = mask.shape
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, 0] = color[2]
    rgba[:, :, 1] = color[1]
    rgba[:, :, 2] = color[0]
    rgba[:, :, 3] = mask
    return rgba


def save_preview(preview_path: Path, image: np.ndarray, cleaned_mask: np.ndarray) -> None:
    preview = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    overlay = np.zeros_like(preview)
    overlay[:, :, 1] = cleaned_mask
    preview = cv2.addWeighted(preview, 0.8, overlay, 0.3, 0)
    cv2.imwrite(str(preview_path), preview)


def main() -> None:
    parser = argparse.ArgumentParser(description="Digitize a black track on white background.")
    parser.add_argument("--input", required=True, help="Path to source image (e.g. BelgiaSPA.jpg)")
    parser.add_argument("--output", default="track_data.json", help="Output JSON metadata path")
    parser.add_argument("--render-image", default="track_render.png", help="Output transparent PNG for game rendering")
    parser.add_argument("--preview", default="track_preview.png", help="Diagnostic preview path")
    parser.add_argument("--threshold", type=int, default=-1, help="0..255, -1 means Otsu auto threshold")
    parser.add_argument("--blur-kernel", type=int, default=5, help="Gaussian blur kernel size")
    parser.add_argument("--track-color", default="60,60,60", help="RGB track color for render image")
    args = parser.parse_args()

    color = tuple(int(v.strip()) for v in args.track_color.split(","))
    if len(color) != 3:
        raise ValueError("--track-color must be in RGB format, e.g. 60,60,60")

    input_path = Path(args.input)
    image, cleaned_mask = preprocess(input_path, args.blur_kernel, args.threshold)
    render_image = build_render_image(cleaned_mask, color)

    render_path = Path(args.render_image)
    cv2.imwrite(str(render_path), render_image)
    save_preview(Path(args.preview), image, cleaned_mask)

    payload = {
        "format": "mask_v1",
        "version": 1,
        "source_image": input_path.name,
        "image_size": [int(image.shape[1]), int(image.shape[0])],
        "render_image": render_path.name,
        "world_origin": [0, 0],
    }
    output_path = Path(args.output)
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Saved metadata: {output_path}")
    print(f"Saved render image: {render_path}")
    print(f"Saved preview: {args.preview}")


if __name__ == "__main__":
    main()
