# Báo cáo nhóm Day 22 OMS

## Seat map và bộ dữ liệu

- **Ca:** ca chiều, `class-b`. Gói `class-b-student.zip` được cài bằng `python -m oms_lab install-pack --pack "../class-b-student"`. Lệnh kiểm SHA-256 và báo `installed 20 work images` (`d22_wb01.jpg`–`d22_wb20.jpg`, đều 960×640). Manifest gói được giữ nguyên ở [qc/pack_manifest.jsonl](../../qc/pack_manifest.jsonl).
- **Phạm vi ảnh:** 20 ảnh OMS, gồm 10 ảnh trống `wb01`–`wb10` và 10 ảnh sửa prelabel `wb11`–`wb20`. Pose trên 8 ảnh `wb01`, `wb03`, `wb04`, `wb05`, `wb08`, `wb09`, `wb13`, `wb20`. Gán độc lập lần hai: OMS `wb08`, `wb11`, `wb13`, `wb15`, `wb17` và pose `wb08`, `wb13`, `wb20`. Ảnh demo `d22_d01`–`d06` và calibration `d22_c01`–`c04` không nằm trong bài nộp.
- **Seat map:** `zoe_rear_v1` ([config/seat_maps/zoe_rear.json](../../config/seat_maps/zoe_rear.json)), camera nhìn băng sau Renault Zoe. Ghế quan sát được là `S3` (trái ảnh), `S4` (giữa) và `S5` (phải ảnh). `S1` và `S2` là `not_present` vì camera không thấy hàng trước, nên gán hai mã này là lỗi `E_SEAT_LAYOUT`. Nhóm xác định ghế theo chỗ hông đặt lên bệ ghế, không theo tọa độ x của box.
- **Prelabel trước khi sửa:** checker trên `work_noisy.xml` báo 10 ảnh, 19 box, 3 `ERROR` và 1 `REVIEW`. Cụ thể: `E_SEAT_LAYOUT` ở `wb11` (gán S1), `E_SCHEMA` thiếu `belt` ở `wb12` và `wb19`, `R_DUP_SEAT` ở `wb14` (hai người cùng ghế S3).
- **Giấy phép:** ảnh là cảnh tổng hợp (render, không phải người thật) từ SVIRO (Dias da Cruz và cộng sự, WACV 2020, https://sviro.kl.dfki.de/), giấy phép **CC BY-NC-SA 4.0**: ghi công DFKI / SVIRO, không dùng thương mại, phát lại thì giữ cùng giấy phép. Xem [data/licenses/SVIRO.md](../../data/licenses/SVIRO.md).
- **Xử lý dữ liệu:** JPEG của lớp, prelabel và file `.env` chỉ giữ trên máy, đã có trong `.gitignore`, không đưa lên fork public và không tải lên dịch vụ ngoài theo [docs/DATA_USAGE.md](../../docs/DATA_USAGE.md). Mỗi thành viên chạy CVAT trên máy mình. Giữa các thành viên chỉ trao đổi XML nhãn, không trao đổi ảnh.

## Before/after và ca khó

Ghi tên ảnh, mã annotation khi có, bất đồng giữa hai lượt gán và cách reviewer xử lý. Nêu trường hợp pose chưa đủ scope kèm bằng chứng.

## QC và quyết định bàn giao

Liên kết phiếu QC và review log. Ghi Release, Hold hoặc Rework cùng căn cứ.

## Phân công và lệnh chạy lại

Liên kết TEAM.md. Ghi lệnh dùng để chuẩn hóa, chạy checker và kiểm bài nộp.
