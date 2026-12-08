# Hướng dẫn tạo task CVAT trên máy mỗi người · Day 22 OMS

Nhóm không dùng chung một CVAT, nên mỗi người tự chạy CVAT trên máy mình và chỉ tạo task cho phần ảnh của mình. Cách làm:

1. Mỗi người gán phần ảnh của mình rồi xuất XML.
2. Gửi XML cho C.
3. C gộp XML lại, nạp vào task đầy đủ, review, rồi xuất bản `before` / `after` để nộp.

Phân công chi tiết ở [PHAN_CONG.md](PHAN_CONG.md).

## 1. Chuẩn bị (A, B làm một lần)

1. **Repo**: `git clone https://github.com/longnguyen3204/K5-L2-DAY22-Nhom999-OMS.git`. Nếu đã clone rồi thì `git pull`. Sau đó tạo `.venv` và cài thư viện theo [README](README.md#cài-và-kiểm-tra).
2. **Gói ảnh ca chiều**: lấy `class-b-student.zip` từ Coach hoặc kênh của lớp. **Không** chuyển ảnh qua Drive hay dịch vụ ngoài ([docs/DATA_USAGE.md](docs/DATA_USAGE.md)). Nếu cần lấy từ bạn trong nhóm thì chép trực tiếp bằng USB hoặc qua mạng nội bộ của phòng lab. Giải nén **ra ngoài thư mục repo**, rồi từ gốc repo chạy:
   ```text
   python -m oms_lab install-pack --pack "../class-b-student"
   ```
   Thấy dòng `installed 20 work images` là xong.
3. **CVAT trên máy**: cần Docker Desktop. Làm theo [hướng dẫn cài CVAT](https://docs.cvat.ai/docs/administration/basics/installation/):
   ```text
   git clone https://github.com/cvat-ai/cvat
   cd cvat
   docker compose up -d
   docker exec -it cvat_server bash -ic "python3 ~/manage.py createsuperuser"
   ```
   Mở http://localhost:8080 và đăng nhập bằng tài khoản vừa tạo.
4. **File `.env`** ở gốc repo, sao chép từ `.env.example`. Điền tài khoản CVAT trên máy mình:
   ```text
   CVAT_URL=http://localhost:8080
   CVAT_USER=ten_dang_nhap
   CVAT_PASSWORD=mat_khau
   ```
   `.env` đã có trong `.gitignore`, nhưng đừng gửi file này cho ai.

## 2. Tạo task bằng script

Từ gốc repo, trong terminal đã kích hoạt `.venv`:

```text
python scripts/tao_task_cvat.py --nguoi A
```

B thay bằng `--nguoi B`. Script tự dán nhãn Raw từ `config/`, tải ảnh giữ nguyên tên, và với B thì nạp sẵn prelabel. Task đã tồn tại thì script bỏ qua, nên chạy lại không bị trùng.

| Người | Task được tạo | Ảnh | Ghi chú |
|---|---|---|---|
| **A** | `class-b-Nhom999-OMS-A` | `wb01`–`wb05` | Ảnh trống, vẽ OMS |
| | `class-b-Nhom999-Pose-A` | `wb01`, `03`, `04`, `05` | Pose 17 điểm |
| | `class-b-Nhom999-OMS-lan2-A` | `wb11`, `13`, `15`, `17` | **Gán độc lập lần hai**, ảnh trống |
| | `class-b-Nhom999-Pose-lan2-A` | `wb08`, `13`, `20` | **Pose độc lập lần hai** |
| **B** | `class-b-Nhom999-OMS-B` | `wb11`–`wb20` | Đã nạp prelabel (19 box, cố ý có lỗi), sửa theo ảnh |
| | `class-b-Nhom999-Pose-B` | `wb08`, `09`, `13`, `20` | Pose 17 điểm |
| | `class-b-Nhom999-OMS-lan2-B` | `wb08` | **Gán độc lập lần hai**, ảnh trống |
| **C** | `class-b-Nhom999-OMS-C` | `wb06`–`wb10` | Ảnh trống, vẽ OMS |
| | `class-b-Nhom999-OMS`, `class-b-Nhom999-Pose` (`--nguoi full`) | 20 ảnh và 8 ảnh | Task đầy đủ để C nạp file gộp, review và xuất bài nộp |

Nếu không chạy được script, có thể tạo tay theo [Tạo task CVAT](STUDENT_LAB.md#tạo-task-cvat) với đúng danh sách ảnh ở bảng trên.

**Lượt gán lần hai:** gán lại từ ảnh, **không mở XML hay task của người kia** cho tới khi cả hai đã export.

## 3. Gán nhãn

- Đọc [docs/GUIDELINE.md](docs/GUIDELINE.md) và ghi chú calibration chung của nhóm trước khi gán.
- Gán bằng **Shape**. Seat theo `config/seat_maps/zoe_rear.json`, không suy ghế từ vị trí x. Ghế trẻ trống vẫn cần `child_seat`.
- Pose: mỗi người đủ scope có một skeleton 17 điểm, thuộc tính `seat` trùng với box `person` ở cùng ảnh. Điểm nằm ngoài khung thì để `outside`, không đặt ở (0, 0).
- Nhớ bấm **Save** thường xuyên.

## 4. Xuất XML và gửi cho C

1. Trên trang task, chọn **Actions → Export task dataset → CVAT for images 1.1**, tắt **Save images**.
2. Mở file ZIP, lấy `annotations.xml` rồi đổi tên theo bảng sau:

   | Task | Tên file gửi |
   |---|---|
   | OMS-A / OMS-B / OMS-C | `oms_A.xml` / `oms_B.xml` / `oms_C.xml` |
   | Pose-A / Pose-B | `pose_A.xml` / `pose_B.xml` |
   | OMS-lan2-A / OMS-lan2-B | `oms_lan2_A.xml` / `oms_lan2_B.xml` |
   | Pose-lan2-A | `pose_lan2_A.xml` |

3. Tự kiểm trước khi gửi, ví dụ với file OMS của B (thay đường dẫn cho đúng file của mình):
   ```text
   python -m oms_lab normalize --input duong_dan/oms_B.xml --manifest work/images.jsonl --out work/tu_kiem
   python -m oms_lab check --input work/tu_kiem --out reports/tu_kiem --config config/lab.yaml
   ```
   Mở `reports/tu_kiem/issues.csv` và sửa các dòng `ERROR`.
4. Gửi các file XML cho C qua nhóm chat hoặc Drive của nhóm. **Không commit** các file này lên repo.

## 5. C gộp và xuất bài nộp

1. Đặt các file nhận được vào `work/nhan/`. Thư mục `work/` đã có trong `.gitignore`.
2. Gộp các file lượt đầu:
   ```text
   python scripts/gop_xml.py --out work/gop/oms.xml  work/nhan/oms_A.xml work/nhan/oms_B.xml work/nhan/oms_C.xml
   python scripts/gop_xml.py --out work/gop/pose.xml work/nhan/pose_A.xml work/nhan/pose_B.xml --pose
   ```
   Script báo lỗi nếu một ảnh nằm trong hai file, nếu tên hoặc kích thước lệch manifest, và cảnh báo nếu còn thiếu ảnh.
3. Trong CVAT, mở task `class-b-Nhom999-OMS`, chọn **Actions → Upload annotations → CVAT 1.1**, nạp `work/gop/oms.xml`. Làm tương tự với task Pose và `pose.xml`. Bước nạp sẽ thay toàn bộ nhãn cũ của task.
4. Export hai task thành `exports/before/oms.xml` và `exports/before/pose.xml`.
5. Mở các file lượt hai (`oms_lan2_*.xml`, `pose_lan2_A.xml`) để đối chiếu với lượt đầu, sửa trực tiếp trong task đầy đủ, ghi bất đồng vào `qc/review_log.csv`. Riêng OMS `wb08` do A phân xử, vì C là một trong hai người gán ảnh này.
6. Export lại thành `exports/after/`, rồi chạy các lệnh kiểm và nộp theo [SUBMISSION.md](SUBMISSION.md#kiểm-tra-và-nộp).
