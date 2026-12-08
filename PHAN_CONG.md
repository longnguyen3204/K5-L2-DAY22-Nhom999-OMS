# Phân công nhóm 3 người · Day 22 OMS

Đề gợi ý chia việc cho 5 người (A–E) trong [STUDENT_LAB.md](STUDENT_LAB.md#gợi-ý-chia-việc-nhóm-5). Bảng này gom lại cho 3 người:

- **A, B**: gán nhãn, đồng thời làm lượt gán độc lập lần hai cho ảnh của nhau.
- **C**: nhóm trưởng kiêm reviewer. C gán một ít OMS, phần còn lại là seat map, QC, checker, báo cáo và nộp bài.

Mốc thời gian theo [CHECKPOINTS.md](CHECKPOINTS.md). `wXX` là `d22_waXX.jpg` (ca sáng) hoặc `d22_wbXX.jpg` (ca chiều).

## Tổng quan

| | **A – Annotator 1** | **B – Annotator 2** | **C – Nhóm trưởng · Reviewer** |
|---|---|---|---|
| OMS lượt đầu | Ảnh trống `w01`–`w05` | Sửa prelabel `w11`–`w20` | Ảnh trống `w06`–`w10` |
| Pose lượt đầu | `w01`, `w03`, `w04`, `w05` | `w08`, `w09`, `w13`, `w20` | — |
| Gán độc lập lần hai (task riêng) | OMS `w11`, `w13`, `w15`, `w17` · Pose `w08`, `w13`, `w20` | OMS `w08` | — |
| Review | Phân xử OMS `w08`, vì C là một trong hai người gán ảnh này | — | Phân xử mọi ảnh gán hai lượt còn lại, chốt `exports/after/` |
| Hồ sơ | Báo cáo cá nhân | Báo cáo cá nhân | Seat map, `qc_form.csv`, `review_log.csv`, checker, `group_report.md`, `TEAM.md`, tag, báo cáo cá nhân |
| Tiêu chí rubric chính | C2, C3 | C2, C3 | C1, C4, C5 |

Tổng việc gán: A có 9 ảnh OMS và 7 lượt pose. B có 11 ảnh OMS và 4 lượt pose, trong đó 10 ảnh đã có prelabel nên nhanh hơn. C có 5 ảnh OMS và toàn bộ phần review.

## Việc từng người theo checkpoint

### Trước buổi / CP1 · Setup và calibration (0–45′)
- [ ] **C**: fork repo đề, đặt chế độ Public, tên `K5-<Level>-DAY22-<TenNhom>-OMS`, thêm A và B vào Collaborators.
- [ ] **Cả 3**: clone repo, tạo `.venv`, chạy `pip install -r requirements.txt`, `pytest -q` và `python -m oms_lab preflight --config config/lab.yaml`.
- [ ] **Cả 3**: giải nén gói đúng ca **ra ngoài fork**, chạy `python -m oms_lab install-pack --pack "../class-x-student"`.
- [ ] **Cả 3**: xem 4 ảnh calibration `d22_c01`–`c04`, đối chiếu [docs/GUIDELINE.md](docs/GUIDELINE.md). **C** ghi chú chung về seat map (`config/seat_maps/zoe_rear.json`), cách gán belt, `child_seat` trống và ca cần `can_review`.
- [ ] **Cả 3**: mỗi người chạy CVAT trên máy mình và tạo task cho phần ảnh của mình bằng `python scripts/tao_task_cvat.py --nguoi A|B|C`. C chạy thêm `--nguoi full` để có task đầy đủ dùng cho review. Chi tiết ở [HUONG_DAN_CVAT.md](HUONG_DAN_CVAT.md).
- [ ] **B**: mở task OMS-B, xem `wb11` để kiểm prelabel đã hiện đúng.

### CP2 · Gán lần đầu (45–150′)
- [ ] **A**: OMS job 1 (`w01`–`w05`), rồi pose job 1 (`w01`, `w03`, `w04`, `w05`). Thuộc tính `seat` của skeleton phải trùng box `person`.
- [ ] **B**: OMS job 3, 4, sửa box và thuộc tính prelabel theo ảnh (prelabel cố ý có lỗi). Sau đó làm pose job 2 (`w08`, `w09`, `w13`, `w20`).
- [ ] **C**: OMS job 2 (`w06`–`w10`).
- [ ] **A, B**: làm lượt gán lần hai trong task riêng, **gán lại từ ảnh, không mở bản của người kia cho tới khi cả hai đã export**.
  - A: OMS `w11`, `w13`, `w15`, `w17` và pose `w08`, `w13`, `w20`.
  - B: OMS `w08`.
- [ ] **A, B, C**: mỗi người export task của mình, đổi tên file (`oms_A.xml`, `pose_B.xml`…) và gửi cho C. Xem [mục 4 của HUONG_DAN_CVAT.md](HUONG_DAN_CVAT.md#4-xuất-xml-và-gửi-cho-c).
- [ ] **C**: gộp bằng `scripts/gop_xml.py`, nạp vào task đầy đủ, rồi export thành `exports/before/oms.xml` và `exports/before/pose.xml`. File lượt hai giữ trong `work/nhan/`, không nộp.
- [ ] **C** tự kiểm: OMS có đủ 20 ảnh, Pose có 8 ảnh đúng danh sách, mỗi skeleton có đủ 17 ID.

### CP3 · Review và bản cuối (150–210′)
- [ ] **C**: chạy `normalize` và `check` cho `exports/before`. Đối chiếu hai lượt gán trên `w11`, `w13`, `w15`, `w17` (OMS) và `w08`, `w13`, `w20` (pose), sửa thẳng trong task chính.
- [ ] **A**: phân xử OMS `w08` (bản của C so với bản của B), báo kết luận cho C.
- [ ] **C**: ghi từng bất đồng và lỗi checker vào `qc/review_log.csv` (cột `image`, `issue`, `status`, `reason`, `reviewer`). Xử lý mọi `R_CHILD_REVIEW_FLAG`.
- [ ] **A, B**: sửa trong job của mình theo review log, đổi `status` thành `fixed`.
- [ ] **C**: export bản sau sửa thành `exports/after/oms.xml` và `exports/after/pose.xml`, chạy `check` cho after và `compare` before với after.
- [ ] **Cả 3** điền `qc/qc_form.csv` (8 câu, mỗi câu `yes`/`no`/`N/A` kèm bằng chứng và người kiểm):
  - A kiểm câu 1, 2, 7.
  - B kiểm câu 3, 4, 6.
  - C kiểm câu 5, 8 và duyệt cả phiếu.

### CP4 · Bàn giao (210–240′)
- [ ] **C**: viết `report/team/group_report.md` gồm bốn mục:
  - **Seat map và bộ dữ liệu**: C viết.
  - **Before/after và ca khó**: A viết phần pose chưa đủ scope, B viết phần bất đồng OMS, C ghép lại.
  - **QC và quyết định**: C viết, ghi Release / Hold / Rework kèm căn cứ.
  - **Phân công và lệnh chạy lại**: C viết.
- [ ] **Mỗi người**: sao chép [report/team/MSSV_HoTen.md](report/team/MSSV_HoTen.md) thành `<MSSV>_<HoTen>.md` và tự viết báo cáo cá nhân.
- [ ] **C**: điền [TEAM.md](TEAM.md) (để trống hàng 4 và 5). MSSV ở đây phải trùng với tên tệp báo cáo cá nhân.
- [ ] **C**: chạy `python -m oms_lab strip-metadata`, rồi `python -m oms_lab verify-submission`, sửa đến khi qua.
- [ ] **C**: commit, push, rồi `git tag day22-submission` và `git push origin refs/tags/day22-submission`. Mở fork trong cửa sổ ẩn danh để kiểm tag và đủ tệp.
- [ ] **Mỗi người**: tự nộp cùng URL fork trên LMS bằng tài khoản của mình.

## Quy tắc chung
- **Không commit** ảnh của lớp, gói ZIP, `work_noisy.xml`, gold hay thông tin đăng nhập. Chỉ commit tệp có trong [cây bài nộp](SUBMISSION.md#tệp-cần-có-trong-fork).
- Mỗi người chỉ `git add` tệp mình phụ trách (báo cáo cá nhân của mình). Chạy `git pull --rebase` trước khi push, và kiểm `git diff --cached --name-only` trước khi commit.
- XML trong `exports/` **chỉ C export và commit**, để tránh hai người ghi đè nhau.
- Không suy ghế từ vị trí x nếu seat map không cho. Không suy ra trẻ bị bỏ quên từ một ảnh.
- Bonus (`src/`, tối đa +10): người nào xong sớm thì nhận. Phần này cần có lệnh chạy lại và test.
