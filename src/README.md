# Mã bài làm

Đặt mã công cụ hoặc thí nghiệm bonus trong thư mục này nếu nhóm thực hiện. Ghi lệnh chạy, đầu vào và kết quả có thể tái hiện trong báo cáo.

## `prelabel_yolo.py`: pre-label person và pose bằng YOLO

Công cụ tạo nhãn khởi tạo để người gán **review và sửa trong CVAT**. Đây không phải nhãn cuối. Script được viết với sự hỗ trợ của AI (Claude), nhóm chịu trách nhiệm kiểm từng nhãn trên ảnh.

**Làm gì:**
- Chạy model pose của ultralytics (mặc định `yolo11m-pose.pt`, tự tải lần đầu) trên ảnh đã tăng sáng, vì nhiều ảnh SVIRO rất tối. Ảnh chỉ xử lý trên máy.
- Mỗi người phát hiện được tạo một box `person` với `seat` lấy theo vị trí x của **hông** so với các band trong `config/seat_maps/zoe_rear.json`. Nếu không thấy hông thì lấy tâm box và gắn cờ để người kiểm.
- Với ảnh `pose_required`: đổi 17 điểm COCO sang ID lab theo **bên ảnh** (ID chẵn là bên phải ảnh). Hướng người xác định bằng cặp vai. Trạng thái điểm: `visible` khi conf ≥ 0,5, `occluded` khi conf từ 0,2 đến dưới 0,5, còn lại là `outside`. Chỉ vẽ skeleton khi đủ scope (≥ 6 điểm visible và có mốc đầu). Ca `UNCERTAIN_SCOPE` chỉ ghi vào review, không vẽ.
- `review.csv` liệt kê từng box kèm cờ: hông gần ranh giới hai ghế, độ tin cậy thấp, box nhỏ (có thể là trẻ), không phát hiện người, người quay lưng.

**Không làm** (người gán phải tự thêm hoặc sửa): `child_seat`, `item`, `age=child`, `belt`, `can_review`, `occluded`. Mặc định mọi box là `adult`, `belt=unknown`, `can_review=false`.

**Cài (một lần, venv riêng):**

```text
python -m venv .venv-prelabel
.\.venv-prelabel\Scripts\Activate.ps1
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r src/requirements-prelabel.txt
```

**Chạy** (ví dụ phần OMS của C):

```text
python src/prelabel_yolo.py --images d22_wb06 d22_wb07 d22_wb08 d22_wb09 d22_wb10 --out-dir work/prelabel_C
```

Sau đó nạp `work/prelabel_C/oms.xml` vào task của mình (**Actions → Upload annotations → CVAT 1.1**), mở `review.csv` để biết chỗ cần kiểm, rồi sửa trên ảnh. Nếu có `pose.xml` thì nạp vào task Pose.

**Lưu ý với lượt gán độc lập:** người gán lần hai (`w08`, `w11`, `w13`, `w15`, `w17` cho OMS và `w08`, `w13`, `w20` cho pose) gán từ ảnh trống, **không** dùng pre-label này. Nếu cả hai lượt cùng xuất phát từ một pre-label thì độ đồng thuận bị thổi phồng. Báo cáo nhóm cần ghi ảnh nào dùng pre-label YOLO.

**Test:** `python -m pytest -q tests/test_prelabel_yolo.py` (chạy được trong `.venv` của lab, không cần torch).
