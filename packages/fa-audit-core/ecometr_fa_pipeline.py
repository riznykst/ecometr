"""
EcoMetr MVP Pipeline — Fluctuating Asymmetry (FA) Calculator for Acer platanoides
Two-layer architecture for Gemini New Year Hackathon:
  1. Deterministic metrology: OpenCV homography calibration (<1% error gate),
     leaf segmentation with hole subtraction, 5 bilateral features, Palmer FA,
     Zakharov / Anoshkina et al. 1-5 quality grade.
  2. Semantic & Quality Gate layer: Gemini API (Vision + Structured Output)
     for species validation, occlusion/lighting check, damage classification,
     and actionable retake advice. LLM never overrides numeric measurements.

Usage:
    python ecometr_fa_pipeline.py --image path/to/leaf_on_template.jpg
    python ecometr_fa_pipeline.py --demo
"""

import argparse
import json
import os
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

import gemini_schema


# ---------------------------------------------------------------------------
# Configuration & Constants
# ---------------------------------------------------------------------------
TEMPLATE_WIDTH_MM = 210.0   # A4 calibration sheet width
TEMPLATE_HEIGHT_MM = 297.0  # A4 calibration sheet height
PX_PER_MM = 4.0             # Output rectified resolution (~101.6 DPI)
MAX_CALIBRATION_ERR_PCT = 1.0
GEMINI_MODEL_DEFAULT = "gemini-2.5-flash"

# 5-point environmental quality scale (Zakharov / Anoshkina et al.)
QUALITY_GRADES = [
    (0.055, 1, "Чисто (норма)"),
    (0.060, 2, "Незначительные отклонения"),
    (0.065, 3, "Средний уровень загрязнения"),
    (0.070, 4, "Загрязнено / существенно нарушено"),
    (float("inf"), 5, "Очень грязно (критический уровень)"),
]

GEMINI_RESPONSE_SCHEMA: Dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "species_match": {"type": "BOOLEAN"},
        "occlusion_risk": {
            "type": "STRING",
            "enum": ["low", "medium", "high"],
        },
        "damage_type": {"type": "STRING"},
        "field_advice": {"type": "STRING"},
        "confidence": {"type": "NUMBER"},
    },
    "required": [
        "species_match",
        "occlusion_risk",
        "damage_type",
        "field_advice",
        "confidence",
    ],
}


@dataclass
class FeatureMeasurement:
    index: int
    name: str
    left_mm: float
    right_mm: float
    fa_palmer: float


@dataclass
class GeminiAuditResult:
    status: str  # "OK" | "GEMINI_SKIPPED" | "GEMINI_ERROR"
    model: str
    species_match: Optional[bool]
    occlusion_risk: str  # "low" | "medium" | "high" | "unknown"
    damage_type: str
    field_advice: str
    confidence: float
    schema_valid: Optional[bool] = None
    schema_validation_mode: Optional[str] = None  # "jsonschema" | "fallback"


@dataclass
class EcoMetrResult:
    status: str
    record_status: str
    calibration_error_pct: Optional[float]  # None = шаблон A4 не найден
    area_mm2: float
    hole_area_mm2: float
    features: List[FeatureMeasurement]
    fa_integral: float
    quality_grade: int
    quality_label: str
    gemini_audit: GeminiAuditResult
    notes: str = ""
    template_found: bool = True


# ---------------------------------------------------------------------------
# Core CV & Metrology Algorithms
# ---------------------------------------------------------------------------
def compute_palmer_fa(left: float, right: float) -> float:
    """Palmer's formula: FA = 2 * |P - L| / (P + L)."""
    denom = left + right
    if denom <= 1e-9:
        return 0.0
    return 2.0 * abs(right - left) / denom


def grade_environment(fa_value: float) -> Tuple[int, str]:
    for threshold, grade, label in QUALITY_GRADES:
        if fa_value < threshold:
            return grade, label
    return 5, QUALITY_GRADES[-1][2]


def order_quad_points(pts: np.ndarray) -> np.ndarray:
    """Orders 4 corner points as: top-left, top-right, bottom-right, bottom-left."""
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect


def detect_and_rectify_template(
    image: np.ndarray,
    template_w_mm: float = TEMPLATE_WIDTH_MM,
    template_h_mm: float = TEMPLATE_HEIGHT_MM,
    px_per_mm: float = PX_PER_MM,
) -> Tuple[np.ndarray, Optional[float]]:
    """
    Detects the calibration sheet (largest bright 4-corner contour),
    applies perspective rectification via cv2.findHomography,
    and returns (rectified_image, calibration_error_pct).
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)

    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)

    quad = None
    for cnt in contours[:10]:
        peri = cv2.arcLength(cnt, True)
        approx = cv2.approxPolyDP(cnt, 0.02 * peri, True)
        if len(approx) == 4 and cv2.contourArea(approx) > 0.15 * image.shape[0] * image.shape[1]:
            quad = approx.reshape(4, 2).astype("float32")
            break

    if quad is None:
        return image.copy(), None

    src_pts = order_quad_points(quad)
    out_w = int(round(template_w_mm * px_per_mm))
    out_h = int(round(template_h_mm * px_per_mm))
    dst_pts = np.array(
        [[0, 0], [out_w - 1, 0], [out_w - 1, out_h - 1], [0, out_h - 1]],
        dtype="float32",
    )

    H, _ = cv2.findHomography(src_pts, dst_pts)
    rectified = cv2.warpPerspective(image, H, (out_w, out_h))

    top_w = np.linalg.norm(src_pts[1] - src_pts[0])
    bot_w = np.linalg.norm(src_pts[2] - src_pts[3])
    left_h = np.linalg.norm(src_pts[3] - src_pts[0])
    right_h = np.linalg.norm(src_pts[2] - src_pts[1])
    mean_w = 0.5 * (top_w + bot_w)
    mean_h = 0.5 * (left_h + right_h)

    if mean_h <= 1e-6:
        return rectified, 100.0

    expected_ratio = template_w_mm / template_h_mm
    actual_ratio = mean_w / mean_h
    if actual_ratio > 1.0 and expected_ratio < 1.0:
        actual_ratio = 1.0 / actual_ratio
    err_pct = abs(actual_ratio - expected_ratio) / expected_ratio * 100.0
    return rectified, round(float(err_pct), 3)


def segment_leaf_with_holes(rectified: np.ndarray) -> Tuple[np.ndarray, float, float]:
    """
    Segments a green leaf on a light/white calibration background using HSV.
    Subtracts internal holes/damages from the blade area.
    """
    hsv = cv2.cvtColor(rectified, cv2.COLOR_BGR2HSV)
    lower_green = np.array([25, 40, 30])
    upper_green = np.array([95, 255, 255])
    mask = cv2.inRange(hsv, lower_green, upper_green)

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=1)

    contours, hierarchy = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if not contours or hierarchy is None:
        return mask, 0.0, 0.0

    ext_indices = [i for i in range(len(contours)) if hierarchy[0][i][3] == -1]
    if not ext_indices:
        return mask, 0.0, 0.0

    main_idx = max(ext_indices, key=lambda i: cv2.contourArea(contours[i]))
    outer_area_px = cv2.contourArea(contours[main_idx])

    hole_area_px = 0.0
    child_idx = hierarchy[0][main_idx][2]
    while child_idx != -1:
        hole_area_px += cv2.contourArea(contours[child_idx])
        child_idx = hierarchy[0][child_idx][0]

    net_area_px = max(0.0, outer_area_px - hole_area_px)
    px2_to_mm2 = 1.0 / (PX_PER_MM * PX_PER_MM)
    return mask, round(net_area_px * px2_to_mm2, 2), round(hole_area_px * px2_to_mm2, 2)


def measure_5_paired_features(mask: np.ndarray, px_per_mm: float = PX_PER_MM) -> List[FeatureMeasurement]:
    """Approximates 5 bilateral morphological widths along the leaf axis."""
    ys, xs = np.where(mask > 0)
    if len(xs) == 0:
        return []

    y_min, y_max = int(ys.min()), int(ys.max())
    x_center = int(round(np.median(xs)))
    height = y_max - y_min

    fractions = [0.20, 0.35, 0.50, 0.65, 0.80]
    names = [
        "1. Ширина половины листа (верхняя зона)",
        "2. Расстояние до края (средне-верхняя зона)",
        "3. Ширина половины листа (центральная зона)",
        "4. Расстояние между основаниями лопастей",
        "5. Ширина половины листа (базальная зона)",
    ]

    features: List[FeatureMeasurement] = []
    for idx, (frac, name) in enumerate(zip(fractions, names), start=1):
        y = int(round(y_min + frac * height))
        row = mask[y, :]
        left_pixels = np.where(row[:x_center] > 0)[0]
        right_pixels = np.where(row[x_center:] > 0)[0]

        left_dist_px = float(x_center - left_pixels.min()) if len(left_pixels) > 0 else 0.0
        right_dist_px = float(right_pixels.max()) if len(right_pixels) > 0 else 0.0

        left_mm = round(left_dist_px / px_per_mm, 2)
        right_mm = round(right_dist_px / px_per_mm, 2)
        fa = round(compute_palmer_fa(left_mm, right_mm), 4)
        features.append(FeatureMeasurement(idx, name, left_mm, right_mm, fa))

    return features


# ---------------------------------------------------------------------------
# Gemini Vision + Structured Output Layer
# ---------------------------------------------------------------------------
def audit_leaf_with_gemini(
    image_bgr: np.ndarray,
    cv_metrics: Dict[str, Any],
    model_name: str = GEMINI_MODEL_DEFAULT,
) -> GeminiAuditResult:
    """
    Calls Gemini API with Vision + Structured Output to audit species,
    occlusion/lighting risks, and leaf damage. Safely falls back if
    GEMINI_API_KEY is missing or google-genai is unavailable.
    """
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return GeminiAuditResult(
            status="GEMINI_SKIPPED",
            model=model_name,
            species_match=None,
            occlusion_risk="unknown",
            damage_type="not_evaluated",
            field_advice="Задайте GEMINI_API_KEY для семантического аудита вида, перекрытий и повреждений.",
            confidence=0.0,
        )

    try:
        from google import genai
        from google.genai import types

        ok, encoded = cv2.imencode(".jpg", image_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
        if not ok:
            raise RuntimeError("Не удалось закодировать изображение в JPEG для Gemini API.")

        client = genai.Client(api_key=api_key)
        prompt = (
            "Ты научный ассистент EcoMetr для биомониторинга по листьям Acer platanoides. "
            "Оцени снимок по строгой схеме: "
            "1) species_match — похоже ли на Acer platanoides; "
            "2) occlusion_risk — риск перекрытия пальцами/тенью/мусором/перспективой (low/medium/high); "
            "3) damage_type — краткая классификация повреждений (none, necrosis, pests, mechanical, mixed); "
            "4) field_advice — короткая практическая подсказка по пересъёмке на русском; "
            "5) confidence — уверенность от 0.0 до 1.0. "
            f"Справочные CV-метрики (не пересчитывай их): {json.dumps(cv_metrics, ensure_ascii=False)}"
        )

        response = client.models.generate_content(
            model=model_name,
            contents=[
                types.Part.from_bytes(data=encoded.tobytes(), mime_type="image/jpeg"),
                prompt,
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=GEMINI_RESPONSE_SCHEMA,
                temperature=0.1,
            ),
        )

        text = gemini_schema.strip_markdown_fence(response.text)
        payload = json.loads(text)
        schema_ok, schema_err = gemini_schema.validate_gemini_response(payload)
        mode = "jsonschema" if gemini_schema.jsonschema_available() else "fallback"

        occlusion = payload.get("occlusion_risk", "unknown")
        if occlusion not in ("low", "medium", "high"):
            occlusion = "unknown"

        if not schema_ok:
            return GeminiAuditResult(
                status="GEMINI_ERROR",
                model=model_name,
                species_match=None,
                occlusion_risk="unknown",
                damage_type="error",
                field_advice=f"Ответ Gemini не прошёл валидацию схемы: {schema_err}. Запись требует проверки.",
                confidence=0.0,
                schema_valid=False,
                schema_validation_mode=mode,
            )

        return GeminiAuditResult(
            status="OK",
            model=model_name,
            species_match=bool(payload.get("species_match", False)),
            occlusion_risk=occlusion,
            damage_type=str(payload.get("damage_type", "unknown")),
            field_advice=str(payload.get("field_advice", "")),
            confidence=round(float(payload.get("confidence", 0.0)), 3),
            schema_valid=True,
            schema_validation_mode=mode,
        )
    except Exception as exc:
        return GeminiAuditResult(
            status="GEMINI_ERROR",
            model=model_name,
            species_match=None,
            occlusion_risk="unknown",
            damage_type="error",
            field_advice=f"Ошибка вызова Gemini API: {exc}. Семантическая проверка не выполнена.",
            confidence=0.0,
        )


def evaluate_quality_gate(
    calibration_error_pct: float,
    gemini_audit: GeminiAuditResult,
) -> Tuple[str, str]:
    """
    Combines deterministic calibration gate and Gemini semantic audit.
    Returns (record_status, notes).
    """
    reasons: List[str] = []
    if calibration_error_pct > MAX_CALIBRATION_ERR_PCT:
        reasons.append(
            f"погрешность калибровки {calibration_error_pct}% > {MAX_CALIBRATION_ERR_PCT}%"
        )
    if gemini_audit.species_match is False:
        reasons.append("вид не подтверждён как Acer platanoides")
    if gemini_audit.occlusion_risk == "high":
        reasons.append("высокий риск перекрытия/брака съёмки по данным Gemini")
    if gemini_audit.schema_valid is False:
        reasons.append("ответ Gemini не прошёл валидацию схемы")

    if reasons:
        advice = gemini_audit.field_advice or "Повторите съёмку на ровном шаблоне A4 при рассеянном свете."
        return "needs_review", f"Требуется пересъёмка ({'; '.join(reasons)}). Совет: {advice}"

    if gemini_audit.status == "OK":
        return "accepted", "Замер прошёл метрологическую и семантическую проверку."
    return "accepted", (
        "Замер прошёл метрологическую проверку; семантическая проверка Gemini не проводилась "
        f"(gemini_audit.status = {gemini_audit.status})."
    )


# ---------------------------------------------------------------------------
# Pipelines & CLI
# ---------------------------------------------------------------------------
def analyze_leaf_image(image_path: str, model_name: str = GEMINI_MODEL_DEFAULT) -> EcoMetrResult:
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Не удалось открыть изображение: {image_path}")

    rectified, cal_err = detect_and_rectify_template(image)
    mask, area_mm2, hole_mm2 = segment_leaf_with_holes(rectified)
    features = measure_5_paired_features(mask)
    fa_integral = round(float(np.mean([f.fa_palmer for f in features])), 4) if features else 0.0
    grade, label = grade_environment(fa_integral)

    cv_summary = {
        "calibration_error_pct": cal_err,
        "area_mm2": area_mm2,
        "hole_area_mm2": hole_mm2,
        "fa_integral": fa_integral,
        "quality_grade": grade,
    }
    gemini_audit = audit_leaf_with_gemini(rectified, cv_summary, model_name=model_name)
    template_found = cal_err is not None
    if not template_found:
        record_status = "needs_review"
        notes = "Шаблон A4 не найден (TEMPLATE_NOT_FOUND): калибровка не выполнена. Требуется пересъёмка."
    else:
        record_status, notes = evaluate_quality_gate(cal_err, gemini_audit)
    status = "OK" if (template_found and cal_err <= MAX_CALIBRATION_ERR_PCT) else "REJECTED_CALIBRATION"

    return EcoMetrResult(
        status=status,
        record_status=record_status,
        calibration_error_pct=cal_err,
        area_mm2=area_mm2,
        hole_area_mm2=hole_mm2,
        features=features,
        fa_integral=fa_integral,
        quality_grade=grade,
        quality_label=label,
        gemini_audit=gemini_audit,
        notes=notes,
        template_found=template_found,
    )


def run_synthetic_demo(model_name: str = GEMINI_MODEL_DEFAULT) -> EcoMetrResult:
    """Creates a synthetic asymmetric green leaf on a white canvas and runs the pipeline."""
    h, w = int(TEMPLATE_HEIGHT_MM * PX_PER_MM), int(TEMPLATE_WIDTH_MM * PX_PER_MM)
    canvas = np.full((h, w, 3), 255, dtype=np.uint8)

    cx, cy = w // 2, h // 2
    pts = np.array(
        [
            [cx, cy - 260],
            [cx + 120, cy - 160],
            [cx + 210, cy - 40],
            [cx + 165, cy + 120],
            [cx + 55, cy + 210],
            [cx, cy + 260],
            [cx - 50, cy + 205],
            [cx - 150, cy + 115],
            [cx - 190, cy - 35],
            [cx - 110, cy - 155],
        ],
        dtype=np.int32,
    )
    cv2.fillPoly(canvas, [pts], (45, 160, 55))
    cv2.circle(canvas, (cx + 70, cy + 10), 18, (255, 255, 255), -1)

    mask, area_mm2, hole_mm2 = segment_leaf_with_holes(canvas)
    features = measure_5_paired_features(mask)
    fa_integral = round(float(np.mean([f.fa_palmer for f in features])), 4)
    grade, label = grade_environment(fa_integral)

    cv_summary = {
        "calibration_error_pct": 0.0,
        "area_mm2": area_mm2,
        "hole_area_mm2": hole_mm2,
        "fa_integral": fa_integral,
        "quality_grade": grade,
    }
    gemini_audit = audit_leaf_with_gemini(canvas, cv_summary, model_name=model_name)
    record_status, notes = evaluate_quality_gate(0.0, gemini_audit)

    return EcoMetrResult(
        status="OK_DEMO",
        record_status=record_status,
        calibration_error_pct=0.0,
        area_mm2=area_mm2,
        hole_area_mm2=hole_mm2,
        features=features,
        fa_integral=fa_integral,
        quality_grade=grade,
        quality_label=label,
        gemini_audit=gemini_audit,
        notes=notes,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="EcoMetr FA Pipeline (OpenCV + Palmer + Gemini)")
    parser.add_argument("--image", type=str, help="Путь к фото листа на калибровочном шаблоне A4")
    parser.add_argument("--demo", action="store_true", help="Запустить синтетический тест без фото")
    parser.add_argument("--model", type=str, default=GEMINI_MODEL_DEFAULT, help="Модель Gemini API")
    args = parser.parse_args()

    if args.demo or not args.image:
        res = run_synthetic_demo(model_name=args.model)
    else:
        res = analyze_leaf_image(args.image, model_name=args.model)

    print(json.dumps(asdict(res), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
