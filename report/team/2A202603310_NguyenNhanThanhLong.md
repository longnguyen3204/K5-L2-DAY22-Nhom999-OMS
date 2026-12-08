# Báo cáo cá nhân Day 22 OMS

Nguyễn Nhân Thành Long · 2A202603310 · trưởng nhóm, reviewer (vai C trong phân công)

## Phần việc phụ trách

- **Setup:** fork và đặt tên repo theo quy ước, cài gói `class-b-student` (20 ảnh `d22_wb01`–`wb20`), chạy preflight và checker trên prelabel `work_noisy.xml` (10 ảnh, 19 box, 3 `ERROR`, 1 `REVIEW`).
- **Gán nhãn OMS `wb06`–`wb10`** (box `person`, `child_seat`, `item` và thuộc tính seat, age, belt, `can_review`, occluded). Bản cuối có 9 box: 3 person, 4 child_seat, 2 item.
- **Reviewer:**
  - Gộp XML của ba người thành bản before (20 ảnh OMS / 40 box, 8 ảnh pose / 9 skeleton).
  - Đối chiếu hai lượt gán độc lập: OMS `wb08`, `wb11`, `wb13`, `wb15`, `wb17` và pose `wb08`, `wb13`, `wb20`.
  - Sửa trong task review rồi xuất bản after (20 ảnh / 41 box, 8 ảnh / 9 skeleton).
- **Hồ sơ QC:** phiếu QC 4, review log (25 dòng), các mục before/after, QC và quyết định, lệnh chạy lại trong báo cáo nhóm.

## Đóng góp và kiểm chéo

- **Kiểm chéo phần của thành viên khác:**
  - Đối chiếu box OMS với skeleton pose của từng ảnh. Phát hiện `wb01` có skeleton S3 nhưng OMS thiếu box person, và `wb03` có hai skeleton cùng `seat=S3`. Đã sửa cả hai ở bản after.
  - Kiểm `R_CHILD_REVIEW_FLAG` ở `wb04`, `wb05` và bật `can_review` cho hai box trẻ.
  - Chỉnh lại vị trí điểm pose ở `wb08`, `wb09`, `wb20`, nơi điểm đánh ban đầu chưa chính xác.
  - Tăng sáng để kiểm belt. Đổi `wb02`, `wb03`, `wb04`, `wb05`, `wb15` từ `unknown` sang `not_fastened` vì không thấy dây chéo vai–hông.
- **Ca đã giải quyết (`wb11`):** lượt đầu gán người trái ảnh S3, người phải ảnh S5. Lượt hai gán ngược lại. Hai box khớp vị trí (IoU 0,98 và 0,93) nên chỉ lệch ghế. Tôi chốt theo seat map `zoe_rear_v1` (trái ảnh = S3, phải ảnh = S5) và giữ bản lượt đầu, ghi lý do trong review log.
- **Quy ước `occluded` cho `child_seat`:** bốn ghế có trẻ ngồi được gán cờ khác nhau. Tôi chốt quy ước "trẻ ngồi trong ghế không tính là che ghế" và áp đồng bộ cho 8 `child_seat` có trẻ. Quy ước được ghi vào review log và ghi chú calibration.
- **Quyết định bàn giao:** đề xuất Release dựa trên bản after 0 `ERROR`, review log không còn mục `open`, phiếu QC 8/8. Tỷ lệ lỗi box cuối cùng do Coach đo theo gold.

## Bằng chứng

- Review log: [qc/review_log.csv](../../qc/review_log.csv), các dòng `wb01`, `wb03`, `wb04`, `wb05`, `wb11`, `wb08` (OMS và pose), `wb20` (pose), `wb18`.
- Phiếu QC: [qc/qc_form.csv](../../qc/qc_form.csv).
- Bản xuất: `exports/before/oms.xml`, `exports/before/pose.xml`, `exports/after/oms.xml`, `exports/after/pose.xml`. Checker after: 0 `ERROR`, 8 `R_PENDING` (box trẻ đã bật `can_review`).
- Báo cáo nhóm: [group_report.md](group_report.md), các mục "Nguồn nhãn khởi tạo", "Hai lượt gán độc lập", "QC và quyết định bàn giao".
- Sử dụng AI: các script `scripts/tao_task_cvat.py`, `scripts/gop_xml.py`, `src/prelabel_yolo.py` được viết với hỗ trợ của AI (Claude). `wb06`–`wb10` dùng pre-label YOLO, sau đó tôi review và sửa từng ảnh (từ 3 lên 9 box).
