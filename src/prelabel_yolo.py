"""Pre-label OMS (box person) và Pose 17 bằng YOLO pose, để người gán review lại trong CVAT.

Chạy từ gốc repo, trong .venv-prelabel (xem src/README.md):
    python src/prelabel_yolo.py --images d22_wb06 d22_wb07 d22_wb08 d22_wb09 d22_wb10 \
        --out-dir work/prelabel_C

Đầu ra trong --out-dir:
    oms.xml     box `person` cho mọi ảnh được chọn (CVAT for images 1.1)
    pose.xml    skeleton 17 điểm, chỉ cho ảnh pose_required trong manifest
    review.csv  từng box/skeleton kèm cờ cần người kiểm

Script KHÔNG tự gán: child_seat, item, age=child, belt, can_review, occluded.
Mặc định mọi person là adult, belt=unknown, can_review=false. Người gán phải sửa theo ảnh.
Ảnh chỉ xử lý trên máy, không gửi đi đâu.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from oms_lab.xmlio import write_images_xml  # noqa: E402

# Thứ tự 17 điểm COCO (theo giải phẫu của người trong ảnh).
COCO = ["nose", "l_eye", "r_eye", "l_ear", "r_ear", "l_sho", "r_sho", "l_elb", "r_elb",
        "l_wri", "r_wri", "l_hip", "r_hip", "l_knee", "r_knee", "l_ank", "r_ank"]
# Cặp ID lab: (ID chẵn = bên PHẢI ảnh, ID lẻ = bên TRÁI ảnh, tên phần cơ thể).
LAB_PAIRS = [(2, 3, "eye"), (4, 5, "ear"), (6, 7, "sho"), (8, 9, "elb"),
             (10, 11, "wri"), (12, 13, "hip"), (14, 15, "knee"), (16, 17, "ank")]

VISIBLE_CONF = 0.5
OCCLUDED_CONF = 0.2
HIP_CONF = 0.3


def load_seat_map(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def seat_from_x(x_frac: float, seat_map: dict) -> tuple[str, bool]:
    """Ghế theo vị trí x (tỉ lệ 0..1) của hông. Trả (seat, gần ranh giới?)."""
    bands = seat_map["bands_x_fraction"]
    half = float(seat_map.get("ambiguous_band_half_width", 0.0))
    seat = None
    for code, (lo, hi) in bands.items():
        if seat_map["seats"].get(code) != "observable":
            continue
        if lo <= x_frac < hi or (hi == 1.0 and x_frac == 1.0):
            seat = code
    if seat is None:  # ngoài mọi band: lấy band gần nhất
        seat = min(bands, key=lambda c: min(abs(x_frac - bands[c][0]), abs(x_frac - bands[c][1])))
    edges = {v for lo_hi in bands.values() for v in lo_hi if 0.0 < v < 1.0}
    near_edge = any(abs(x_frac - e) <= half for e in edges)
    return seat, near_edge


def _state(x: float, y: float, conf: float, w: int, h: int) -> str:
    inside = 0 <= x < w and 0 <= y < h
    if not inside:
        return "outside"
    if conf >= VISIBLE_CONF:
        return "visible"
    if conf >= OCCLUDED_CONF:
        return "occluded"
    return "outside"


def coco_to_lab(kpts: list[tuple[float, float, float]], w: int, h: int) -> tuple[list[dict], bool]:
    """Đổi 17 điểm COCO (x, y, conf) sang 17 điểm lab ID 1..17 theo bên ảnh.

    Hướng người xác định bằng cặp vai: vai trái giải phẫu nằm bên phải ảnh
    nghĩa là người quay mặt về camera. Trả (points, quay_mặt_về_camera).
    """
    k = dict(zip(COCO, kpts))
    ls, rs = k["l_sho"], k["r_sho"]
    facing = True  # mặc định: hành khách hàng sau nhìn về camera
    if min(ls[2], rs[2]) >= OCCLUDED_CONF:
        facing = ls[0] >= rs[0]

    def pt(pid: int, src: tuple[float, float, float]) -> dict:
        x, y, c = src
        state = _state(x, y, c, w, h)
        cx = min(max(x, 0.0), w - 1.0)
        cy = min(max(y, 0.0), h - 1.0)
        return {"id": pid, "x": cx, "y": cy, "state": state}

    points = [pt(1, k["nose"])]
    for even, odd, part in LAB_PAIRS:
        left, right = k["l_" + part], k["r_" + part]
        img_right, img_left = (left, right) if facing else (right, left)
        points += [pt(even, img_right), pt(odd, img_left)]
    points.sort(key=lambda p: p["id"])
    return points, facing


def pose_scope(points: list[dict]) -> str:
    """'in' nếu ≥6 visible và có mốc đầu; 'uncertain' nếu có mốc đầu nhưng <6 visible; 'out' nếu không có mốc đầu."""
    n_vis = sum(p["state"] == "visible" for p in points)
    head = any(p["id"] <= 5 and p["state"] in ("visible", "occluded") for p in points)
    if not head:
        return "out"
    return "in" if n_vis >= 6 else "uncertain"


def build_image(name: str, w: int, h: int, dets: list[dict], seat_map: dict,
                want_pose: bool, min_conf: float) -> tuple[dict, dict, list[dict]]:
    """Từ kết quả detector tạo (ảnh OMS, ảnh Pose, các dòng review)."""
    oms = {"name": name, "width": w, "height": h, "boxes": [], "poses": []}
    pose = {"name": name, "width": w, "height": h, "boxes": [], "poses": []}
    rows = []
    for i, det in enumerate(sorted(dets, key=lambda d: d["box"][0])):
        if det["conf"] < min_conf:
            continue
        x1, y1, x2, y2 = det["box"]
        x1, y1 = max(0.0, x1), max(0.0, y1)
        x2, y2 = min(w - 1.0, x2), min(h - 1.0, y2)
        flags = []
        k = dict(zip(COCO, det["kpts"]))
        hips = [k[n] for n in ("l_hip", "r_hip") if k[n][2] >= HIP_CONF]
        if hips:
            hip_x = sum(p[0] for p in hips) / len(hips)
            basis = "hông"
        else:
            hip_x = (x1 + x2) / 2
            basis = "tâm box"
            flags.append("không thấy hông: kiểm ghế bằng mắt")
        seat, near = seat_from_x(hip_x / w, seat_map)
        if near:
            flags.append("hông gần ranh giới hai ghế")
        if det["conf"] < 0.5:
            flags.append(f"độ tin cậy thấp {det['conf']:.2f}: có thể là box thừa")
        if (y2 - y1) < 0.45 * h:
            flags.append("box nhỏ: kiểm có phải trẻ và có child_seat không")
        oms["boxes"].append({
            "label": "person", "bbox": (x1, y1, x2, y2), "occluded": False,
            "attributes": {"seat": seat, "age": "adult", "belt": "unknown", "can_review": "false"},
        })
        scope = ""
        if want_pose:
            points, facing = coco_to_lab(det["kpts"], w, h)
            scope = pose_scope(points)
            if not facing:
                flags.append("người quay lưng/nghiêng: kiểm lại trái/phải ảnh")
            if scope == "in":
                pose["poses"].append({"label": "person", "points": points, "attributes": {"seat": seat}})
            elif scope == "uncertain":
                flags.append("UNCERTAIN_SCOPE: có mốc đầu nhưng <6 điểm visible, người phụ trách quyết")
            else:
                flags.append("không có mốc đầu: ngoài scope pose, chưa vẽ skeleton")
        rows.append({
            "image": name, "det": i, "conf": f"{det['conf']:.2f}", "seat": seat, "seat_basis": basis,
            "box": f"{x1:.0f},{y1:.0f},{x2:.0f},{y2:.0f}", "pose_scope": scope or "-",
            "flags": "; ".join(flags),
        })
    if not rows:
        rows.append({"image": name, "det": "-", "conf": "-", "seat": "-", "seat_basis": "-", "box": "-",
                     "pose_scope": "-", "flags": "không phát hiện người: kiểm bằng mắt (tăng sáng)"})
    return oms, pose, rows


def enhance(img):
    """Tăng tương phản và độ sáng cho ảnh tối trước khi đưa vào model. Tọa độ giữ nguyên."""
    from PIL import ImageEnhance, ImageOps
    out = ImageOps.autocontrast(img.convert("RGB"), cutoff=1)
    return ImageEnhance.Brightness(out).enhance(2.0)


def detect(model, path: Path, use_enhance: bool, conf: float) -> list[dict]:
    from PIL import Image
    img = Image.open(path).convert("RGB")
    src = enhance(img) if use_enhance else img
    res = model.predict(src, conf=conf, classes=[0], verbose=False)[0]
    dets = []
    if res.boxes is None:
        return dets
    kp = res.keypoints.data.tolist() if res.keypoints is not None else None
    for j, (box, c) in enumerate(zip(res.boxes.xyxy.tolist(), res.boxes.conf.tolist())):
        kpts = [tuple(p) for p in kp[j]] if kp else [(0.0, 0.0, 0.0)] * 17
        dets.append({"box": box, "conf": float(c), "kpts": kpts})
    return dets


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--images", nargs="+", required=True, help="tên ảnh, có hoặc không có đuôi .jpg")
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--model", default="yolo11m-pose.pt", help="model pose của ultralytics")
    ap.add_argument("--conf", type=float, default=0.25, help="ngưỡng độ tin cậy của detector")
    ap.add_argument("--no-enhance", action="store_true", help="không tăng sáng trước khi chạy model")
    ap.add_argument("--manifest", type=Path, default=ROOT / "work" / "images.jsonl")
    ap.add_argument("--seat-map", type=Path, default=ROOT / "config" / "seat_maps" / "zoe_rear.json")
    args = ap.parse_args(argv)

    manifest = {}
    for line in args.manifest.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        manifest[rec["file_name"]] = rec
    names = [n if n.endswith(".jpg") else n + ".jpg" for n in args.images]
    unknown = [n for n in names if n not in manifest or manifest[n].get("split") != "work"]
    if unknown:
        sys.exit(f"Không phải ảnh bài làm trong manifest: {unknown}")
    seat_map = load_seat_map(args.seat_map)

    from ultralytics import YOLO
    model = YOLO(args.model)

    oms_imgs, pose_imgs, rows = [], [], []
    for name in names:
        rec = manifest[name]
        dets = detect(model, ROOT / "data" / "images" / name, not args.no_enhance, args.conf)
        oms, pose, r = build_image(name, rec["width"], rec["height"], dets, seat_map,
                                   bool(rec.get("pose_required")), args.conf)
        oms_imgs.append(oms)
        if rec.get("pose_required"):
            pose_imgs.append(pose)
        rows += r
        print(f"{name}: {len(oms['boxes'])} person, {len(pose['poses'])} skeleton")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    write_images_xml(oms_imgs, args.out_dir / "oms.xml")
    if pose_imgs:
        write_images_xml(pose_imgs, args.out_dir / "pose.xml")
    with open(args.out_dir / "review.csv", "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print(f"đã ghi {args.out_dir}/oms.xml" + (", pose.xml" if pose_imgs else "") + ", review.csv")
    print("Nhắc: tự thêm child_seat, item; sửa age/belt/can_review/occluded theo ảnh trước khi export.")


if __name__ == "__main__":
    main()
