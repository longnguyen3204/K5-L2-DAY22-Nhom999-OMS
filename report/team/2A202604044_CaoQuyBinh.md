# Báo cáo cá nhân Day 22 OMS

Cao Quý Bình · 2A202604044 · Annotator 1 (vai A)

## Phần việc phụ trách

- **Setup và calibration chung:** tham gia cài gói `class-b-student` gồm 20 ảnh `d22_wb01`–`d22_wb20`, chạy các bước chuẩn bị theo hướng dẫn và xem ảnh calibration cùng nhóm.
- **Gán OMS lượt đầu:** `wb01`–`wb05`; gán box và thuộc tính theo guideline.
- **Gán pose lượt đầu:** `wb01`, `wb03`, `wb04`, `wb05`; mỗi skeleton dùng đủ 17 ID và thuộc tính `seat` phải khớp box `person`.
- **Gán độc lập lần hai:** tự gán lại từ ảnh, không xem nhãn lượt đầu trước khi export: OMS `wb11`, `wb13`, `wb15`, `wb17`; pose `wb08`, `wb13`, `wb20`.
- **Review và QC theo phân công:** phân xử bất đồng OMS `wb08`; kiểm các câu 1, 2, 7 của phiếu QC; sửa nhãn trong job phụ trách theo review log.
- **Báo cáo nhóm:** phụ trách phần pose chưa đủ scope, tập trung giải thích trường hợp `wb13`.

## Đóng góp và kiểm chéo

- Ở lượt OMS độc lập `wb11`, hai người được gán lại ghế ngược nhau. Đối chiếu seat map `zoe_rear_v1` cho thấy trái ảnh là S3, phải ảnh là S5; bản cuối giữ ghế theo seat map.
- Ở `wb13`, lượt đầu và lượt hai đều không vẽ skeleton cho trẻ chỉ thấy phần chân. Hai lượt thống nhất ảnh ngoài scope pose vì không thấy mốc đầu ID 1–5.
- Ở `wb20`, lượt đầu có skeleton S5 còn lượt hai của A không vẽ. Review xác định ảnh đủ scope; skeleton được giữ trong bản cuối và chỉnh lại một điểm.
- Review log ghi nhận các bất đồng OMS ở `wb13`, `wb15`, `wb17` về belt, `can_review` và `occluded`. Quyết định cuối giữ `belt=unknown` ở `wb13` vì chỉ thấy chân; bật `can_review` cho các box trẻ; chỉ bật `occluded` khi có vật bên ngoài che.
- Với pose `wb08`, so sánh hai lượt ghi nhận độ lệch trung bình 10,6 px và 12,8 px; lượt hai gán nhầm seat S3 cho skeleton người phải ảnh, trong khi box tương ứng là S5. Bản cuối giữ skeleton khớp seat với box.
- Phiếu QC cuối có câu 1, 2, 7 là `yes`. Tệp ghi người reviewer là C; vì vậy các câu này được nêu như phần QC được phân công và kết quả chung, không nhận là người ký duyệt cuối.

## Bằng chứng

- Phân công: [PHAN_CONG.md](../../PHAN_CONG.md), [TEAM.md](../../TEAM.md).
- So sánh lượt gán và quyết định review: [qc/review_log.csv](../../qc/review_log.csv), các mục `wb11`, `wb13`, `wb15`, `wb17` (OMS) và `wb08`, `wb13`, `wb20` (pose).
- QC được phân công: [qc/qc_form.csv](../../qc/qc_form.csv), câu 1, 2, 7.
- Kết quả tổng thể nhóm: [report/team/group_report.md](group_report.md), phần “Before/after và ca khó”, “Pose chưa đủ scope” và “QC và quyết định bàn giao”. Các chỉ số trong đó là kết quả chung của nhóm, không phải số đo riêng của A.
