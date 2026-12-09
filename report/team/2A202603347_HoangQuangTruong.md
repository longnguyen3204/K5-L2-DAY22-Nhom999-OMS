# Báo cáo cá nhân Day 22 OMS · Hoàng Quang Trường

**MSSV `2A202603347` · Người B · Nhóm 999 · L2 ca chiều**

## Phần việc phụ trách

- Rà và sửa prelabel OMS trên 10 ảnh `d22_wb11.jpg`–`d22_wb20.jpg`.
- Gán Pose theo hệ 17 điểm trên `wb08`, `wb09`, `wb13`, `wb20`.
- Gán OMS độc lập trên `wb08` từ ảnh gốc rồi xuất `oms_lan2_B.xml` trước khi xem bản của C.
- Cung cấp bằng chứng cho QC 3, 4 và 6 về seat map, nhãn tuổi và vật rời.

## Đóng góp và kiểm chéo

**OMS lượt đầu.** Prelabel có 19 box, 3 `ERROR` và 1 `REVIEW`. Trên `wb11`, sửa người bên trái từ S1 sang S3 và bổ sung người bên phải ở S5. Trên `wb12` và `wb19`, bổ sung `belt` cho người và gán hộp hoặc túi thành `item`. Trên `wb14`, hai box prelabel phủ lên cùng một người ở S3, nên giữ một box. Bản bàn giao OMS có 24 box gồm 11 `person`, 9 `child_seat` và 4 `item`.

**OMS độc lập trên `wb08`.** Đối chiếu XML lượt hai của B với lượt đầu trong bản before của nhóm, ghép được 3/3 box. IoU lần lượt là **0,95** cho `child_seat` S3, **0,87** cho `person` S3 và **0,97** cho `person` S5. Hai bản khớp thuộc tính của cả ba box. Điểm khác là cờ `occluded` của ghế trẻ S3. Bản after dùng `occluded=0` theo quy ước nhóm vì trẻ ngồi trong ghế. Ảnh gốc cho thấy trẻ ở S3 ngồi trong ghế trẻ lưng cao, nên giữ `age=child` và `can_review=true`. Ca này đã được ghi `confirmed` trong [review log](../../qc/review_log.csv).

**Kiểm chéo liên quan đến phần B.** Hai lượt OMS trên `wb11` ghép đúng vị trí box nhưng lượt hai đảo mã ghế. Nhóm giữ cách gán của B theo seat map `zoe_rear_v1` với S3 bên trái ảnh và S5 bên phải ảnh. Trên `wb13`, ảnh tăng sáng cho thấy trẻ trong ghế sơ sinh nhưng vùng đầu không đủ rõ để xác định các mốc ID 1–5. Hai lượt cùng giữ box OMS và để trống skeleton. Trên `wb20`, bản after giữ skeleton S5 có mốc đầu và 15 điểm `visible`, đủ phạm vi theo [guideline](../../docs/GUIDELINE.md#pose-17). C đã hiệu chỉnh vị trí hoặc trạng thái điểm ở `wb08`, `wb09` và `wb20` trong bản after.

## Bằng chứng

| Mục | Kết quả |
|---|---|
| Export của B | `oms_B.xml` gồm 10 ảnh và 24 box. `pose_B.xml` gồm 4 ảnh, 4 skeleton và 68 điểm. `oms_lan2_B.xml` chỉ gồm `wb08` và 3 box. Cả ba bản qua checker với 0 `ERROR`. |
| QC 3 · Ghế | 24 box OMS lượt đầu gồm 13 box S3 và 11 box S5. Ca `wb11` được chốt theo seat map. Ca `wb14` đã bỏ box người trùng. |
| QC 4 · Tuổi | `wb13`/S3, `wb15`/S5, `wb17`/S3, `wb18`/S3, `wb20`/S5 và `wb08`/S3 đều có bằng chứng trẻ trong ghế. Cả sáu ca giữ `can_review=true` và đã có xác nhận tuổi. |
| QC 6 · Item | Hộp trên `wb12` và `wb13` ở S5 đều có cạnh ngắn 241 px. Túi ở S3 trên `wb16` và `wb19` có cạnh ngắn lần lượt 197 px và 209 px. |
| Bản nhóm | [OMS after](../../exports/after/oms.xml) có 20 ảnh và 41 box. [Pose after](../../exports/after/pose.xml) có 8 ảnh và 9 skeleton. Checker báo 0 `ERROR`. Xem [phiếu QC](../../qc/qc_form.csv), [review log](../../qc/review_log.csv) và [báo cáo nhóm](group_report.md). |

Codex hỗ trợ đề xuất nhãn, đối chiếu ảnh và ghi hồ sơ. Công cụ [YOLO pose của nhóm](../../src/prelabel_yolo.py) được chạy cục bộ để chọn điểm cần kiểm ở Pose lượt đầu. Sau khi đối chiếu ảnh gốc, B cập nhật 6 điểm trên `wb08` và `wb20` trước khi xuất lại. OMS lượt độc lập trên `wb08` được gán từ ảnh gốc, không dùng prelabel YOLO.
