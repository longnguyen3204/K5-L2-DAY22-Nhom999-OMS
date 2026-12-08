"""Gộp các XML "CVAT for images 1.1" của từng thành viên thành một file.

Ví dụ (chạy từ gốc repo):
    python scripts/gop_xml.py --out work/gop/oms.xml   nop/oms_A.xml nop/oms_B.xml nop/oms_C.xml
    python scripts/gop_xml.py --out work/gop/pose.xml  nop/pose_A.xml nop/pose_B.xml --pose

Mỗi ảnh chỉ được có trong đúng một file vào. Ảnh trùng giữa hai file là lỗi,
vì mỗi người gán phần ảnh riêng. Kiểm tên và kích thước ảnh theo work/images.jsonl
và báo ảnh còn thiếu. File gộp dùng để nạp vào task đầy đủ trong CVAT
(Actions → Upload annotations → CVAT 1.1), rồi xuất lại bản before từ CVAT.
"""
import argparse, json, sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--pose", action="store_true", help="kiểm theo danh sách 8 ảnh pose_required")
    ap.add_argument("--manifest", type=Path, default=ROOT / "work" / "images.jsonl")
    args = ap.parse_args()

    manifest = {}
    for line in args.manifest.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        if rec.get("split") == "work":
            manifest[rec["file_name"]] = rec
    expected = sorted(n for n, r in manifest.items() if r["pose_required"] or not args.pose)

    first_root, images, problems = None, {}, []
    for path in args.inputs:
        root = ET.parse(path).getroot()
        if first_root is None:
            first_root = root
        for img in root.findall("image"):
            name = img.get("name").split("/")[-1]
            img.set("name", name)
            if name in images:
                problems.append(f"{name} có trong cả {images[name][0]} và {path.name}")
                continue
            rec = manifest.get(name)
            if rec is None:
                problems.append(f"{name} ({path.name}) không thuộc 20 ảnh bài làm của ca")
            elif (int(img.get("width")), int(img.get("height"))) != (rec["width"], rec["height"]):
                problems.append(f"{name} ({path.name}) kích thước lệch manifest")
            images[name] = (path.name, img)

    missing = [n for n in expected if n not in images]
    extra = [n for n in images if n not in expected]
    if args.pose and extra:
        problems.append(f"ảnh ngoài phạm vi pose: {extra}")
    if problems:
        sys.exit("Không gộp được:\n  " + "\n  ".join(problems))

    out = ET.Element("annotations")
    for child in first_root:
        if child.tag in ("version", "meta"):
            out.append(child)
    for i, name in enumerate(sorted(images)):
        img = images[name][1]
        img.set("id", str(i))
        out.append(img)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(out).write(args.out, encoding="utf-8", xml_declaration=True)

    for name in sorted(images):
        src, img = images[name]
        print(f"{name}  <- {src}  ({len(list(img))} đối tượng)")
    print(f"đã ghi {args.out} với {len(images)}/{len(expected)} ảnh")
    if missing:
        print(f"CẢNH BÁO: còn thiếu {missing}")


if __name__ == "__main__":
    main()
