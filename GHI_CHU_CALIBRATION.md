# Ghi chú calibration · Day 22 OMS (bản nháp, nhóm cần xác nhận)

Ghi chú này dùng nội bộ, không phải tệp nộp và không có trong cây bài nộp. Nhận định dưới đây là quan sát bằng mắt trên 4 ảnh `d22_c01`–`c04`, đối chiếu với [docs/GUIDELINE.md](docs/GUIDELINE.md) và `config/seat_maps/zoe_rear.json`. **Cả nhóm xem lại ảnh và chốt các mục "Cần chốt" trước khi bắt đầu gán ảnh bài làm.** Đáp án calibration chỉ có ở repo của Coach.

## Quy ước chung

| Mục | Quy ước |
|---|---|
| Ghế hợp lệ | Chỉ `S3` (trái ảnh), `S4` (giữa), `S5` (phải ảnh). Camera không thấy hàng trước nên gán `S1` hoặc `S2` là lỗi `E_SEAT_LAYOUT`. |
| Xác định ghế | Theo chỗ **hông** đặt lên bệ ghế, không theo đầu hay tay, và không suy từ tọa độ x của box. `S4` chỉ dùng khi hông nằm giữa băng sau. |
| `child_seat` | Ghế trẻ hoặc ghế sơ sinh luôn gán, **kể cả khi trống**. `child_seat` và `person` cùng ghế là bình thường. |
| `age=child` | Chỉ gán khi có căn cứ (người nhỏ ngồi trong ghế trẻ hoặc ghế sơ sinh), không đoán theo kích thước pixel. Box nào là `child` thì **bật `can_review`**. |
| `belt` | `fastened` chỉ khi thấy dây chéo từ vai xuống hông. Không thấy dây ở vùng quan sát được thì `not_fastened`. Thiếu bằng chứng (ảnh tối, bị che) thì `unknown`. Không gán `fastened` chỉ vì box bị `occluded`. |
| Box | Chỉ ôm phần nhìn thấy, không vẽ nốt phần khuất. Bật cờ `occluded` khi có phần bị che. |
| `item` | Không gán bộ phận cố định của xe như khóa dây an toàn, tựa đầu hay tay nắm. Item có cạnh ngắn dưới 20 px thì đưa vào danh sách review. |
| Hai người cùng ghế | Checker báo `R_DUP_SEAT` (REVIEW). Nếu là người lớn bế trẻ thì giữ cả hai box, trẻ gán `child`, và ghi lý do vào review log. |

## Quan sát từng ảnh

| Ảnh | Thấy gì | Nhãn dự kiến | Cần chốt |
|---|---|---|---|
| `d22_c01` (sáng) | Ghế sơ sinh quay mặt về sau ở **trái ảnh**, có em bé nằm trong. Giữa và phải ảnh trống. Khóa dây ở giữa ghế là bộ phận xe. | `child_seat` S3 · `person` S3, `age=child`, `can_review` bật | **Belt của em bé:** em bé được giữ bằng đai của ghế sơ sinh, không phải dây chéo vai–hông của xe. Chọn `not_fastened` hay `unknown`? |
| `d22_c02` (tối) | Người lớn (nữ) ngồi **trái ảnh**, phần dưới bị cắt ở mép dưới khung. Giữa và phải ảnh trống. | `person` S3, `age=adult` | **Belt:** dây chỉ thấy ở cột xe, không thấy rõ dây chéo trên người vì ảnh tối, nghiêng về `unknown`. Có bật `occluded` cho phần bị cắt mép không? |
| `d22_c03` (tối) | Ghế sơ sinh **trống** ở trái ảnh. Không có người. | `child_seat` S3 | Không có |
| `d22_c04` (rất tối) | Một trẻ nhỏ đội băng đô ngồi **phải ảnh**. Ghế bên dưới khó thấy. | `person` S5, `age=child`, `can_review` bật. Có thể thêm `child_seat` S5 | **Có `child_seat` ở S5 không?** Cần tăng sáng hoặc zoom trong CVAT để xem. Căn cứ để gán `child` là "người nhỏ trên ghế trẻ", nên phải xác nhận ghế. Belt nhiều khả năng là `unknown`. |

## Bài học dùng cho ảnh bài làm

- Nhiều ảnh rất tối. Dùng chỉnh độ sáng và tương phản trong CVAT (**Image settings**) trước khi kết luận ảnh không có người hay không có ghế. Checker **không** báo thiếu người.
- Ghế sơ sinh trống vẫn phải gán, như ở `c03`.
- Belt thường chỉ chọn được `unknown` vì thiếu bằng chứng. Ghi lý do vào bằng chứng của câu QC 5. Gold của Coach không chấm độ chính xác của belt, nhưng Coach có duyệt bằng chứng.
- Prelabel `work_noisy.xml` có sẵn 4 lỗi checker bắt được: `wb11` gán ghế S1, `wb12` và `wb19` thiếu belt, `wb14` hai người cùng ghế S3. Ngoài 4 lỗi đó vẫn còn lỗi mà checker không bắt được, nên phải xem từng ảnh.
