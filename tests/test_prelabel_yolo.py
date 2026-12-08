"""Test phần logic của src/prelabel_yolo.py (không cần torch/ultralytics)."""
import importlib.util
import json
from pathlib import Path

from oms_lab.xmlio import parse_cvat_images, write_images_xml

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("prelabel_yolo", ROOT / "src" / "prelabel_yolo.py")
pl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pl)

SEAT_MAP = json.loads((ROOT / "config" / "seat_maps" / "zoe_rear.json").read_text(encoding="utf-8"))
W, H = 960, 640


def _kpts(**over):
    """17 điểm COCO của một người quay mặt về camera, đều visible."""
    base = {
        "nose": (480, 120), "l_eye": (495, 110), "r_eye": (465, 110), "l_ear": (510, 115), "r_ear": (450, 115),
        "l_sho": (540, 200), "r_sho": (420, 200), "l_elb": (560, 280), "r_elb": (400, 280),
        "l_wri": (565, 350), "r_wri": (395, 350), "l_hip": (520, 380), "r_hip": (440, 380),
        "l_knee": (525, 480), "r_knee": (435, 480), "l_ank": (530, 600), "r_ank": (430, 600),
    }
    out = []
    for name in pl.COCO:
        x, y = base[name]
        c = 0.9
        if name in over:
            v = over[name]
            x, y, c = v if len(v) == 3 else (*v, c)
        out.append((float(x), float(y), float(c)))
    return out


def test_seat_from_x_bands_and_edges():
    assert pl.seat_from_x(0.10, SEAT_MAP) == ("S3", False)
    assert pl.seat_from_x(0.50, SEAT_MAP) == ("S4", False)
    assert pl.seat_from_x(0.90, SEAT_MAP) == ("S5", False)
    assert pl.seat_from_x(0.36, SEAT_MAP) == ("S4", True)
    assert pl.seat_from_x(0.64, SEAT_MAP) == ("S4", True)


def test_never_assigns_front_seats():
    for x in [i / 100 for i in range(101)]:
        assert pl.seat_from_x(x, SEAT_MAP)[0] in {"S3", "S4", "S5"}


def test_facing_camera_maps_anatomical_left_to_image_right():
    points, facing = pl.coco_to_lab(_kpts(), W, H)
    by_id = {p["id"]: p for p in points}
    assert facing is True
    assert [p["id"] for p in points] == list(range(1, 18))
    # ID chẵn = bên phải ảnh = x lớn hơn
    for even, odd, _ in pl.LAB_PAIRS:
        assert by_id[even]["x"] > by_id[odd]["x"]
    assert by_id[6]["x"] == 540.0  # vai trái giải phẫu nằm bên phải ảnh


def test_facing_away_swaps_sides():
    k = _kpts(l_sho=(420, 200), r_sho=(540, 200))
    points, facing = pl.coco_to_lab(k, W, H)
    by_id = {p["id"]: p for p in points}
    assert facing is False
    assert by_id[6]["x"] == 540.0  # bên phải ảnh lấy vai phải giải phẫu


def test_point_states_and_clipping():
    k = _kpts(l_ank=(530, 700, 0.9), r_ank=(430, 600, 0.3), nose=(480, 120, 0.1))
    by_id = {p["id"]: p for p in pl.coco_to_lab(k, W, H)[0]}
    assert by_id[16]["state"] == "outside"  # ngoài khung
    assert by_id[16]["y"] <= H - 1
    assert by_id[17]["state"] == "occluded"  # conf trung bình
    assert by_id[1]["state"] == "outside"  # conf quá thấp


def test_pose_scope():
    pts, _ = pl.coco_to_lab(_kpts(), W, H)
    assert pl.pose_scope(pts) == "in"
    low = {n: (0, 0, 0.0) for n in pl.COCO if n not in ("nose", "l_sho", "r_sho")}
    assert pl.pose_scope(pl.coco_to_lab(_kpts(**low), W, H)[0]) == "uncertain"
    no_head = {n: (0, 0, 0.0) for n in pl.COCO[:5]}
    assert pl.pose_scope(pl.coco_to_lab(_kpts(**no_head), W, H)[0]) == "out"


def test_build_image_roundtrip_through_oms_lab(tmp_path):
    det = {"box": [380.0, 90.0, 600.0, 639.0], "conf": 0.88, "kpts": _kpts()}
    oms, pose, rows = pl.build_image("d22_wb01.jpg", W, H, [det], SEAT_MAP, True, 0.25)
    write_images_xml([oms], tmp_path / "oms.xml")
    write_images_xml([pose], tmp_path / "pose.xml")
    o = parse_cvat_images(tmp_path / "oms.xml")["images"][0]
    p = parse_cvat_images(tmp_path / "pose.xml")["images"][0]
    box = o["boxes"][0]
    attrs = box["attributes"]
    assert box["label"] == "person"
    assert attrs["seat"] == "S4"  # hông ở giữa ảnh (x=480)
    assert attrs == {"seat": "S4", "age": "adult", "belt": "unknown", "can_review": "false"}
    assert len(p["poses"]) == 1 and len(p["poses"][0]["points"]) == 17
    assert p["poses"][0]["attributes"]["seat"] == attrs["seat"]
    assert rows[0]["seat_basis"] == "hông"


def test_empty_image_is_flagged_for_human():
    oms, pose, rows = pl.build_image("d22_wb02.jpg", W, H, [], SEAT_MAP, False, 0.25)
    assert oms["boxes"] == [] and pose["poses"] == []
    assert "không phát hiện người" in rows[0]["flags"]


def test_low_conf_detection_dropped_and_missing_hips_flagged():
    weak = {"box": [0, 0, 100, 100], "conf": 0.1, "kpts": _kpts()}
    no_hip = {"box": [700.0, 150.0, 900.0, 600.0], "conf": 0.4,
              "kpts": _kpts(l_hip=(0, 0, 0.0), r_hip=(0, 0, 0.0))}
    oms, _, rows = pl.build_image("d22_wb03.jpg", W, H, [weak, no_hip], SEAT_MAP, False, 0.25)
    assert len(oms["boxes"]) == 1
    assert oms["boxes"][0]["attributes"]["seat"] == "S5"
    assert "không thấy hông" in rows[0]["flags"] and "độ tin cậy thấp" in rows[0]["flags"]
