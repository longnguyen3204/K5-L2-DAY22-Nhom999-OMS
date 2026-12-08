# Báo cáo nhóm Day 22 OMS

## Seat map và bộ dữ liệu

- **Ca:** ca chiều, `class-b`. Gói `class-b-student.zip` được cài bằng `python -m oms_lab install-pack --pack "../class-b-student"`. Lệnh kiểm SHA-256 và báo `installed 20 work images` (`d22_wb01.jpg`–`d22_wb20.jpg`, đều 960×640). Manifest gói được giữ nguyên ở [qc/pack_manifest.jsonl](../../qc/pack_manifest.jsonl).
- **Phạm vi ảnh:** 20 ảnh OMS, gồm 10 ảnh trống `wb01`–`wb10` và 10 ảnh sửa prelabel `wb11`–`wb20`. Pose trên 8 ảnh `wb01`, `wb03`, `wb04`, `wb05`, `wb08`, `wb09`, `wb13`, `wb20`. Gán độc lập lần hai: OMS `wb08`, `wb11`, `wb13`, `wb15`, `wb17` và pose `wb08`, `wb13`, `wb20`. Ảnh demo `d22_d01`–`d06` và calibration `d22_c01`–`c04` không nằm trong bài nộp.
- **Seat map:** `zoe_rear_v1` ([config/seat_maps/zoe_rear.json](../../config/seat_maps/zoe_rear.json)), camera nhìn băng sau Renault Zoe. Ghế quan sát được là `S3` (trái ảnh), `S4` (giữa) và `S5` (phải ảnh). `S1` và `S2` là `not_present` vì camera không thấy hàng trước, nên gán hai mã này là lỗi `E_SEAT_LAYOUT`. Nhóm xác định ghế theo chỗ hông đặt lên bệ ghế, không theo tọa độ x của box.
- **Prelabel trước khi sửa:** checker trên `work_noisy.xml` báo 10 ảnh, 19 box, 3 `ERROR` và 1 `REVIEW`. Cụ thể: `E_SEAT_LAYOUT` ở `wb11` (gán S1), `E_SCHEMA` thiếu `belt` ở `wb12` và `wb19`, `R_DUP_SEAT` ở `wb14` (hai người cùng ghế S3).
- **Giấy phép:** ảnh là cảnh tổng hợp (render, không phải người thật) từ SVIRO (Dias da Cruz và cộng sự, WACV 2020, https://sviro.kl.dfki.de/), giấy phép **CC BY-NC-SA 4.0**: ghi công DFKI / SVIRO, không dùng thương mại, phát lại thì giữ cùng giấy phép. Xem [data/licenses/SVIRO.md](../../data/licenses/SVIRO.md).
- **Xử lý dữ liệu:** JPEG của lớp, prelabel và file `.env` không đưa lên fork public (đã có trong `.gitignore`). C dùng CVAT chạy trên máy. A dùng **app.cvat.ai** (CVAT online), **được Coach cho phép**, nên ảnh phần của A có được tải lên dịch vụ này. [docs/DATA_USAGE.md](../../docs/DATA_USAGE.md) chỉ cho đăng ảnh lên dịch vụ ngoài khi buổi học cho phép. Giữa các thành viên chỉ trao đổi XML nhãn, không trao đổi ảnh. Khối `<meta>` (chứa tài khoản và email CVAT) được xoá khỏi XML nộp bằng `python -m oms_lab strip-metadata`.

## Before/after và ca khó

### Nguồn nhãn khởi tạo

- `wb11`–`wb20`: prelabel `work_noisy.xml` của lớp, B sửa theo ảnh.
- `wb06`–`wb10` (phần OMS của C): pre-label bằng công cụ của nhóm [src/prelabel_yolo.py](../../src/prelabel_yolo.py), dùng YOLO pose `yolo11m-pose.pt` trên ảnh đã tăng sáng. Công cụ được viết với hỗ trợ của AI (Claude). Pre-label có **3 box `person`**: `wb08` có 2 box (một box độ tin cậy 0,48), `wb09` có 1 box. Ba ảnh `wb06`, `wb07`, `wb10` không có box nào. Sau khi C review từng ảnh đã tăng sáng, bản cuối có **9 box**: 3 `person`, 4 `child_seat`, 2 `item`.
  - Thêm 4 `child_seat` (`wb06`, `wb07`, `wb08`, `wb09`) và 2 `item` (`wb10`: túi ở S3, vật tròn ở S5). Công cụ không tạo hai lớp này.
  - Sửa thuộc tính trên cả 3 `person`: `belt` từ `unknown` thành `not_fastened`. Box trẻ ở `wb08` S3 đổi `age=child` và bật `can_review`.
  - Checker trên bản cuối: 0 `ERROR`, 1 `REVIEW` là `R_PENDING` ở `wb08`, do box trẻ đã bật `can_review`.
- Các ảnh còn lại (`wb01`–`wb05`) gán từ ảnh trống. Lượt gán độc lập lần hai (OMS `wb08`, `wb11`, `wb13`, `wb15`, `wb17`, pose `wb08`, `wb13`, `wb20`) gán từ ảnh trống, **không** dùng pre-label nào, để so sánh hai lượt còn ý nghĩa.

### Hai lượt gán độc lập

**OMS** (`wb08`, `wb11`, `wb13`, `wb15`, `wb17`; ghép box theo IoU ≥ 0,5):
- Lượt đầu 14 box, lượt hai 14 box, ghép được **14/14 cặp**, không có box thừa hay thiếu. IoU trung bình 0,90, thấp nhất 0,74 (person `wb13`).
- Lớp khớp 14/14. Seat khớp 12/14. Trên 8 cặp person: age khớp 8/8, belt khớp 6/8, `can_review` khớp 5/8. Cờ `occluded` khớp 9/14.

**Pose** (`wb08`, `wb13`, `wb20`):
- `wb08`: 2/2 skeleton ghép được. Độ lệch trung bình 10,6 px (người phải ảnh) và 12,8 px (người trái ảnh). Trạng thái điểm khớp 14/17 ở mỗi người.
- `wb13`: cả hai lượt đều không vẽ skeleton.
- `wb20`: lượt đầu có skeleton, lượt hai không vẽ.

| Ảnh | Bất đồng | Cách reviewer (C) xử lý |
|---|---|---|
| `wb11` | Hai lượt gán ngược ghế (trái/phải) cho cả hai người | Chốt theo seat map: trái ảnh = S3, phải ảnh = S5, giữ bản lượt đầu |
| `wb13`, `wb15`, `wb17` | belt, `can_review`, `occluded` | Box trẻ giữ `can_review=true`. Belt chọn sau khi tăng sáng: `not_fastened` khi thấy rõ ngực mà không có dây chéo, `unknown` khi không thấy vai và ngực (`wb13` chỉ thấy phần chân). Bỏ `occluded` khi không có vật che |
| `wb08` (OMS) | `occluded` của `child_seat` S3 | Chốt quy ước nhóm: trẻ ngồi trong ghế không tính là che ghế, nên `occluded=0`. Áp dụng đồng bộ cho mọi `child_seat` có trẻ (`wb04`, `wb05`, `wb08`, `wb13`, `wb15`, `wb17`, `wb18`, `wb20`) |
| `wb08` (pose) | Lượt hai gán `seat=S3` cho skeleton người phải ảnh | Giữ skeleton lượt đầu (seat S5/S3 trùng box), chỉnh lại vị trí điểm |
| `wb20` (pose) | Lượt hai không vẽ skeleton | Giữ skeleton: bản after có 15 điểm visible và có mốc đầu, nên đủ scope |

### Lỗi phát hiện ở bản before và đã sửa ở after

- `wb01`: OMS **thiếu box person S3**, trong khi pose có skeleton S3. Thêm box person S3 (adult).
- `wb03`: hai skeleton cùng `seat=S3`. Đổi skeleton người phải ảnh thành S5 cho trùng box.
- `wb04`, `wb05`: box trẻ chưa bật `can_review` (`R_CHILD_REVIEW_FLAG`). Đã bật.
- `wb02`, `wb03`, `wb04`, `wb05`, `wb15`: belt đổi từ `unknown` thành `not_fastened` sau khi tăng sáng thấy không có dây chéo vai–hông.
- Pose `wb08`, `wb09`, `wb20`: chỉnh vị trí và trạng thái điểm đánh ban đầu chưa chính xác. Lớn nhất là ID 8 ở `wb09`, dịch 90 px.

### Pose chưa đủ scope

- `wb13`: trẻ S3 trong ghế trẻ chỉ thấy phần chân, không có mốc đầu ID 1–5 visible hay occluded, nên ngoài scope. Không vẽ skeleton, giữ box OMS. Hai lượt thống nhất.
- 8/8 ảnh pose: mỗi skeleton có đủ 17 ID và có box person cùng ảnh, cùng ghế. 10 person trong 8 ảnh pose: 9 có skeleton, 1 ngoài scope (`wb13`).
- Cả 9 skeleton đều đúng phía ảnh: với mọi cặp điểm, ID chẵn có x lớn hơn ID lẻ khi cả hai không outside.
- Điểm `outside` (ra ngoài khung hoặc không suy được, đặt cờ `outside=1`, không dùng tọa độ giả):

  | Ảnh | Skeleton | Visible | Outside |
  |---|---|---:|---:|
  | `wb01` | S3 | 7 | 7 |
  | `wb03` | S3 | 12 | 3 |
  | `wb03` | S5 | 13 | 2 |
  | `wb04` | S3 | 12 | 1 |
  | `wb05` | S3 | 12 | 1 |
  | `wb08` | S5 | 13 | 3 |
  | `wb08` | S3 | 15 | 1 |
  | `wb09` | S5 | 10 | 4 |
  | `wb20` | S5 | 15 | 1 |

  `wb01` có 7 điểm outside nhưng vẫn có 7 điểm visible kèm mốc đầu, nên vẫn đủ scope (≥ 6 visible).

## QC và quyết định bàn giao

Phiếu QC 4: [qc/qc_form.csv](../../qc/qc_form.csv), 8/8 mục `yes` kèm bằng chứng. Review log: [qc/review_log.csv](../../qc/review_log.csv), 25 dòng, gồm 14 `fixed` và 11 `confirmed`, không còn `open`.

| Chỉ số | before | after |
|---|---:|---:|
| Ảnh OMS / box | 20 / 40 | 20 / 41 |
| Ảnh pose / skeleton | 8 / 9 | 8 / 9 |
| `ERROR` của checker | 0 | 0 |
| `R_CHILD_REVIEW_FLAG` | 2 | 0 |
| Skeleton không có box person cùng ghế | 1 (`wb01`) | 0 |
| Skeleton sai seat so với box | 1 (`wb03`) | 0 |
| `R_PENDING` (box trẻ đã bật `can_review`) | 6 | 8, đều đã xác nhận trong review log |

**Đề xuất: Release.**

Căn cứ:
- Bản after qua schema với 0 `ERROR`.
- Mọi lỗi tìm thấy ở before và mọi bất đồng giữa hai lượt đều đã xử lý và ghi lý do trong review log, không còn mục `open`.
- 8/8 trẻ có căn cứ (ngồi trong `child_seat` cùng ghế) và đã bật `can_review`.
- Hai lượt OMS khớp 14/14 box (IoU trung bình 0,90), seat sai lệch duy nhất ở `wb11` và đã chốt theo seat map.
- Phiếu QC 4 đạt 8/8.

Giới hạn:
- Tỷ lệ lỗi box `n_bad/n` và độ chính xác thuộc tính do Coach tính theo gold riêng của ca. Release chỉ đúng nếu tỷ lệ lỗi ≤ 5% và thuộc tính đạt ≥ 98% ([RUBRIC.md](../../RUBRIC.md#release-hold-và-rework)). Nhóm không có gold nên không tự đo được.
- Belt dựa trên bằng chứng nhìn thấy (18 `not_fastened`, 2 `unknown`). Gold không chấm belt.

## Phân công và lệnh chạy lại

Phân công xem [TEAM.md](../../TEAM.md). C (Nguyễn Nhân Thành Long) là trưởng nhóm kiêm reviewer: gán OMS `wb06`–`wb10`, gộp bản before, review và xuất bản after, lập phiếu QC và review log.

Lệnh chạy lại (từ gốc repo, trong `.venv`):

```text
python -m oms_lab install-pack --pack "../class-b-student"
python -m oms_lab preflight --config config/lab.yaml
python -m oms_lab normalize --input data/prelabels/work_noisy.xml --manifest work/images.jsonl --out work/noisy
python -m oms_lab check --input work/noisy --out reports/noisy --config config/lab.yaml
python scripts/gop_xml.py --out work/gop/oms.xml  work/nhan/oms_A.xml work/nhan/oms_B.xml work/nhan/oms_C.xml
python scripts/gop_xml.py --out work/gop/pose.xml work/nhan/pose_A.xml work/nhan/pose_B.xml --pose
python -m oms_lab strip-metadata
python -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
python -m oms_lab check --input work/before --out reports/before --config config/lab.yaml
python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml
python -m oms_lab compare --before reports/before --after reports/after --out reports/compare
python -m oms_lab verify-submission
```

Công cụ của nhóm: [scripts/tao_task_cvat.py](../../scripts/tao_task_cvat.py) tạo task CVAT theo người, [scripts/gop_xml.py](../../scripts/gop_xml.py) gộp XML của từng người và kiểm theo manifest, [src/prelabel_yolo.py](../../src/prelabel_yolo.py) pre-label (test: `python -m pytest -q tests/test_prelabel_yolo.py`). Cả ba script được viết với hỗ trợ của AI (Claude). Nhóm đã kiểm lại từng nhãn trên ảnh.
