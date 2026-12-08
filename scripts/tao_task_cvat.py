"""Tạo task CVAT cho từng thành viên nhóm Day 22 OMS (chỉ dùng thư viện chuẩn).

Ví dụ (chạy từ gốc repo, trong .venv):
    python scripts/tao_task_cvat.py --nguoi A
    python scripts/tao_task_cvat.py --nguoi B --ca class-b --nhom Nhom999

Đọc CVAT_URL và CVAT_TOKEN hoặc CVAT_USER/CVAT_PASSWORD từ .env ở gốc repo.
Task trùng tên đã có thì bỏ qua, nên chạy lại không tạo trùng.
Phân công ảnh theo từng người nằm trong PLAN bên dưới.
"""
import argparse, base64, json, time, uuid
import urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OMS = "config/cvat_oms_labels.json"
POSE = "config/cvat_pose_labels.json"
PRELABEL = "data/prelabels/work_noisy.xml"  # chỉ chứa w11–w20

# (hậu tố tên task, file nhãn, số ảnh, segment size, có nạp prelabel?)
PLAN = {
    "A": [
        ("OMS-A", OMS, [1, 2, 3, 4, 5], 5, False),
        ("Pose-A", POSE, [1, 3, 4, 5], 4, False),
        ("OMS-lan2-A", OMS, [11, 13, 15, 17], 5, False),
        ("Pose-lan2-A", POSE, [8, 13, 20], 4, False),
    ],
    "B": [
        ("OMS-B", OMS, list(range(11, 21)), 5, True),
        ("Pose-B", POSE, [8, 9, 13, 20], 4, False),
        ("OMS-lan2-B", OMS, [8], 5, False),
    ],
    "C": [
        ("OMS-C", OMS, [6, 7, 8, 9, 10], 5, False),
    ],
    # Task đầy đủ của reviewer: nạp XML đã gộp để review và xuất before/after.
    "full": [
        ("OMS", OMS, list(range(1, 21)), 5, False),
        ("Pose", POSE, [1, 3, 4, 5, 8, 9, 13, 20], 4, False),
    ],
}


def load_env():
    path = ROOT / ".env"
    if not path.exists():
        raise SystemExit("Thiếu .env ở gốc repo. Sao chép .env.example rồi điền CVAT_URL và tài khoản.")
    env = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


class Cvat:
    def __init__(self, env):
        self.url = env.get("CVAT_URL", "http://localhost:8080").rstrip("/")
        if env.get("CVAT_TOKEN"):
            self.auth = "Bearer " + env["CVAT_TOKEN"]
        elif env.get("CVAT_USER") and env.get("CVAT_PASSWORD"):
            raw = f"{env['CVAT_USER']}:{env['CVAT_PASSWORD']}".encode()
            self.auth = "Basic " + base64.b64encode(raw).decode()
        else:
            raise SystemExit(".env cần CVAT_TOKEN hoặc CVAT_USER + CVAT_PASSWORD.")

    def call(self, method, path, body=None, ctype="application/json"):
        data = json.dumps(body).encode() if ctype == "application/json" and body is not None else body
        req = urllib.request.Request(self.url + path, data=data, method=method)
        req.add_header("Authorization", self.auth)
        if data is not None:
            req.add_header("Content-Type", ctype)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            raise SystemExit(f"{method} {path} -> {e.code}: {e.read().decode()[:500]}")
        except urllib.error.URLError as e:
            raise SystemExit(f"Không kết nối được {self.url}: {e.reason}. CVAT đã bật chưa?")

    def wait(self, rq_id, what):
        for _ in range(300):
            r = self.call("GET", f"/api/requests/{rq_id}")
            if r.get("status") == "finished":
                return
            if r.get("status") == "failed":
                raise SystemExit(f"{what} lỗi: {r.get('message')}")
            time.sleep(1)
        raise SystemExit(f"{what} quá thời gian chờ")


def multipart(fields, files):
    b = uuid.uuid4().hex
    out = bytearray()
    for k, v in fields.items():
        out += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k, path in files:
        out += (f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{path.name}"\r\n'
                "Content-Type: application/octet-stream\r\n\r\n").encode()
        out += path.read_bytes() + b"\r\n"
    out += f"--{b}--\r\n".encode()
    return bytes(out), f"multipart/form-data; boundary={b}"


def create(cv, name, labels_file, images, segment, prelabel):
    have = {t["name"]: t["id"] for t in cv.call("GET", "/api/tasks?page_size=500")["results"]}
    if name in have:
        print(f"bỏ qua  {name} (đã có, id={have[name]})")
        return
    missing = [f for f in images if not (ROOT / "data" / "images" / f).exists()]
    if missing:
        raise SystemExit(f"Thiếu ảnh {missing}. Chạy install-pack với gói đúng ca trước.")
    labels = json.loads((ROOT / labels_file).read_text(encoding="utf-8"))
    tid = cv.call("POST", "/api/tasks", {"name": name, "labels": labels,
                                          "segment_size": segment, "overlap": 0})["id"]
    files = [(f"client_files[{i}]", ROOT / "data" / "images" / f) for i, f in enumerate(images)]
    body, ct = multipart({"image_quality": 95, "sorting_method": "predefined"}, files)
    cv.wait(cv.call("POST", f"/api/tasks/{tid}/data", body, ct)["rq_id"], f"{name}: tải ảnh")
    if prelabel:
        body, ct = multipart({}, [("annotation_file", ROOT / PRELABEL)])
        r = cv.call("POST", f"/api/tasks/{tid}/annotations?format=CVAT%201.1", body, ct)
        cv.wait(r["rq_id"], f"{name}: nạp prelabel")
    n_shapes = len(cv.call("GET", f"/api/tasks/{tid}/annotations")["shapes"])
    print(f"đã tạo  {name} id={tid} ảnh={len(images)} box sẵn có={n_shapes}")
    print(f"        {cv.url}/tasks/{tid}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nguoi", required=True, choices=sorted(PLAN), help="A, B, C hoặc full (task đầy đủ của reviewer)")
    ap.add_argument("--ca", default="class-b", choices=["class-a", "class-b"])
    ap.add_argument("--nhom", default="Nhom999")
    args = ap.parse_args()

    prefix = "d22_wa" if args.ca == "class-a" else "d22_wb"
    cv = Cvat(load_env())
    print(f"đăng nhập: {cv.call('GET', '/api/users/self')['username']} @ {cv.url}")
    for suffix, labels, nums, seg, pre in PLAN[args.nguoi]:
        images = [f"{prefix}{n:02d}.jpg" for n in nums]
        create(cv, f"{args.ca}-{args.nhom}-{suffix}", labels, images, seg, pre)


if __name__ == "__main__":
    main()
