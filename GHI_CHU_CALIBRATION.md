# Ghi chú calibration · Day 22 OMS (đã chốt)

Ghi chú này dùng nội bộ, không phải tệp nộp và không có trong cây bài nộp. Nhận định dưới đây là quan sát bằng mắt trên 4 ảnh `d22_c01`–`c04`, đối chiếu với [docs/GUIDELINE.md](docs/GUIDELINE.md) và `config/seat_maps/zoe_rear.json`. Ảnh tối đã được tăng sáng và tương phản trước khi kết luận. Mục [Quy ước đã chốt](#quy-ước-đã-chốt) áp dụng cho cả 20 ảnh bài làm. Đáp án calibration chỉ có ở repo của Coach, nên nếu Coach chữa calibration khác đi thì sửa theo Coach.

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

| Ảnh | Thấy gì | Nhãn chốt |
|---|---|---|
| `d22_c01` (sáng) | Ghế sơ sinh quay mặt về sau ở **trái ảnh**, có em bé nằm trong. Thân em bé lộ rõ, không có dây chéo vai–hông của xe. Giữa và phải ảnh trống. Khóa dây ở giữa ghế là bộ phận xe, không gán. | `child_seat` S3 · `person` S3, `age=child`, `can_review` bật, `belt=not_fastened` |
| `d22_c02` (tối) | Sau khi tăng sáng: người lớn (nữ) ngồi **trái ảnh**, thân trên lộ rõ, **không có dây chéo trên ngực**. Dây xe vẫn nằm ở cột, sau vai. Đầu gối bị cắt ở mép dưới khung, không có vật nào che người. | `person` S3, `age=adult`, `belt=not_fastened`, `occluded` **tắt** |
| `d22_c03` (tối) | Ghế sơ sinh **trống** ở trái ảnh. Không có người. | `child_seat` S3 |
| `d22_c04` (rất tối) | Sau khi tăng sáng: trẻ nhỏ đội băng đô ngồi **phải ảnh**, trong **ghế trẻ lưng cao** vải hoa văn (cùng loại vải với ghế ở `c01` và `c03`), lưng ghế cao hơn đầu trẻ. Thân trẻ lộ rõ, không có dây chéo. | `child_seat` S5 · `person` S5, `age=child`, `can_review` bật, `belt=not_fastened` |

## Quy ước đã chốt

1. **Belt khi thân người nhìn rõ mà không thấy dây chéo vai–hông của xe: `not_fastened`.** Áp dụng cả khi trẻ nằm trong ghế sơ sinh: đai riêng của ghế trẻ không tính là dây an toàn của xe, đúng câu chữ trong guideline ("chỉ khi thấy dây chéo vai–hông"). Ghi "trẻ trong ghế sơ sinh, đai ghế trẻ không phải belt xe" vào bằng chứng câu QC 5.
2. **Chỉ chọn `unknown` khi đã tăng sáng mà vẫn không thấy vùng ngực và vai**, ví dụ bị tay, vật hay người khác che, hoặc quá tối. Ảnh tối chưa phải lý do để chọn `unknown`: ở `c02`, ảnh gốc rất tối nhưng tăng sáng lên thì thấy rõ không có dây.
3. **Bị cắt ở mép khung thì không bật `occluded`.** Chỉ bật khi một vật hay người khác che một phần người hoặc ghế. Box vẫn chỉ ôm phần nằm trong khung. **Trẻ ngồi trong `child_seat` không tính là che ghế**, nên `child_seat` có trẻ vẫn để `occluded=0`, trừ khi có vật bên ngoài che. C chốt quy ước này khi review.
4. **Gán `age=child` cần căn cứ: thường là người nhỏ ngồi trong ghế trẻ hoặc ghế sơ sinh.** Ảnh tối thì tăng sáng để xác nhận có `child_seat` rồi mới gán `child`. Ngoại lệ là trẻ được người lớn bế: không có ghế trẻ, hai `person` cùng ghế, ghi lý do vào review log. Box nào gán `child` cũng phải bật `can_review`.

## Bài học dùng cho ảnh bài làm

- Nhiều ảnh rất tối. Dùng chỉnh độ sáng và tương phản trong CVAT (**Image settings**) trước khi kết luận ảnh không có người hay không có ghế. Checker **không** báo thiếu người.
- Ghế sơ sinh trống vẫn phải gán, như ở `c03`.
- Belt: tăng sáng trước, rồi chọn theo quy ước 1–2. Ghi lý do vào bằng chứng của câu QC 5, nhất là các ca `unknown`. Gold của Coach không chấm độ chính xác của belt, nhưng Coach có duyệt bằng chứng.
- Cách tăng sáng trong CVAT: khi mở job, tìm mục chỉnh **Brightness** và **Contrast** của ảnh. Tùy phiên bản CVAT, mục này nằm trên thanh công cụ hoặc trong Settings. Cách này chỉ đổi hiển thị, không đổi ảnh gốc.
- Prelabel `work_noisy.xml` có sẵn 4 lỗi checker bắt được: `wb11` gán ghế S1, `wb12` và `wb19` thiếu belt, `wb14` hai người cùng ghế S3. Ngoài 4 lỗi đó vẫn còn lỗi mà checker không bắt được, nên phải xem từng ảnh.
