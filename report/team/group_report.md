# Báo cáo nhóm Day 22 OMS

## Seat map và bộ dữ liệu

- **Ca:** ca chiều, `class-b`. Gói `class-b-student.zip` được cài bằng `python -m oms_lab install-pack --pack "../class-b-student"`. Lệnh kiểm SHA-256 và báo `installed 20 work images` (`d22_wb01.jpg`–`d22_wb20.jpg`, đều 960×640). Manifest gói được giữ nguyên ở [qc/pack_manifest.jsonl](../../qc/pack_manifest.jsonl).
- **Phạm vi ảnh:** 20 ảnh OMS, gồm 10 ảnh trống `wb01`–`wb10` và 10 ảnh sửa prelabel `wb11`–`wb20`. Pose trên 8 ảnh `wb01`, `wb03`, `wb04`, `wb05`, `wb08`, `wb09`, `wb13`, `wb20`. Gán độc lập lần hai: OMS `wb08`, `wb11`, `wb13`, `wb15`, `wb17` và pose `wb08`, `wb13`, `wb20`. Ảnh demo `d22_d01`–`d06` và calibration `d22_c01`–`c04` không nằm trong bài nộp.
- **Seat map:** `zoe_rear_v1` ([config/seat_maps/zoe_rear.json](../../config/seat_maps/zoe_rear.json)), camera nhìn băng sau Renault Zoe. Ghế quan sát được là `S3` (trái ảnh), `S4` (giữa) và `S5` (phải ảnh). `S1` và `S2` là `not_present` vì camera không thấy hàng trước, nên gán hai mã này là lỗi `E_SEAT_LAYOUT`. Nhóm xác định ghế theo chỗ hông đặt lên bệ ghế, không theo tọa độ x của box.
- **Prelabel trước khi sửa:** checker trên `work_noisy.xml` báo 10 ảnh, 19 box, 3 `ERROR` và 1 `REVIEW`. Cụ thể: `E_SEAT_LAYOUT` ở `wb11` (gán S1), `E_SCHEMA` thiếu `belt` ở `wb12` và `wb19`, `R_DUP_SEAT` ở `wb14` (hai người cùng ghế S3).
- **Giấy phép:** ảnh là cảnh tổng hợp (render, không phải người thật) từ SVIRO (Dias da Cruz và cộng sự, WACV 2020, https://sviro.kl.dfki.de/), giấy phép **CC BY-NC-SA 4.0**: ghi công DFKI / SVIRO, không dùng thương mại, phát lại thì giữ cùng giấy phép. Xem [data/licenses/SVIRO.md](../../data/licenses/SVIRO.md).
- **Xử lý dữ liệu:** JPEG của lớp, prelabel và file `.env` không đưa lên fork public (đã có trong `.gitignore`). C dùng CVAT chạy trên máy. A dùng **app.cvat.ai** (CVAT online), **được Coach cho phép**, nên ảnh phần của A có được tải lên dịch vụ này. [docs/DATA_USAGE.md](../../docs/DATA_USAGE.md) chỉ cho đăng ảnh lên dịch vụ ngoài khi buổi học cho phép. Giữa các thành viên chỉ trao đổi XML nhãn, không trao đổi ảnh. Khối `<meta>` (chứa tài khoản và email CVAT) được xoá khỏi XML nộp bằng `python -m oms_lab strip-metadata`.

## Before/after và ca khó

Ghi tên ảnh, mã annotation khi có, bất đồng giữa hai lượt gán và cách reviewer xử lý. Nêu trường hợp pose chưa đủ scope kèm bằng chứng.

### Nguồn nhãn khởi tạo

- `wb11`–`wb20`: prelabel `work_noisy.xml` của lớp, B sửa theo ảnh.
- `wb06`–`wb10` (phần OMS của C): pre-label bằng công cụ của nhóm [src/prelabel_yolo.py](../../src/prelabel_yolo.py), dùng YOLO pose `yolo11m-pose.pt` trên ảnh đã tăng sáng. Công cụ được viết với hỗ trợ của AI (Claude). Pre-label có **3 box `person`**: `wb08` có 2 box (một box độ tin cậy 0,48), `wb09` có 1 box. Ba ảnh `wb06`, `wb07`, `wb10` không có box nào. Sau khi C review từng ảnh đã tăng sáng, bản cuối có **9 box**: 3 `person`, 4 `child_seat`, 2 `item`.
  - Thêm 4 `child_seat` (`wb06`, `wb07`, `wb08`, `wb09`) và 2 `item` (`wb10`: túi ở S3, vật tròn ở S5). Công cụ không tạo hai lớp này.
  - Sửa thuộc tính trên cả 3 `person`: `belt` từ `unknown` thành `not_fastened`. Box trẻ ở `wb08` S3 đổi `age=child` và bật `can_review`.
  - Checker trên bản cuối: 0 `ERROR`, 1 `REVIEW` là `R_PENDING` ở `wb08`, do box trẻ đã bật `can_review`.
- Các ảnh còn lại (`wb01`–`wb05`) gán từ ảnh trống. Lượt gán độc lập lần hai (OMS `wb08`, `wb11`, `wb13`, `wb15`, `wb17`, pose `wb08`, `wb13`, `wb20`) gán từ ảnh trống, **không** dùng pre-label nào, để so sánh hai lượt còn ý nghĩa.

## QC và quyết định bàn giao

Liên kết phiếu QC và review log. Ghi Release, Hold hoặc Rework cùng căn cứ.

## Phân công và lệnh chạy lại

Liên kết TEAM.md. Ghi lệnh dùng để chuẩn hóa, chạy checker và kiểm bài nộp.
