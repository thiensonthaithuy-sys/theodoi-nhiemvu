# Hướng dẫn tự động cập nhật trang xã Tân Mỹ

Trang: https://thiensonthaithuy-sys.github.io/theodoi-nhiemvu/ (tệp `index.html`, dữ liệu ở thẻ `<script id="du-lieu">`).
Nguồn: trang tỉnh (kho `dohungdtd-lgtm/qti-theodoi-nhiemvu`, chỉ đọc) và thư mục Drive "Tân Mỹ"
(https://drive.google.com/drive/folders/1VyfRRasBmFIx-aT_uYNcy3G2vV2irIo-, chỉ đọc). Không ghi gì lên trang tỉnh hay Drive.

1. `git clone -q --filter=blob:none https://github.com/dohungdtd-lgtm/qti-theodoi-nhiemvu.git /tmp/qti`
2. Drive: tìm tệp/thư mục MỚI trong thư mục "Tân Mỹ" kể từ `capNhat` trong dữ liệu trang
   (query: `'1VyfRRasBmFIx-aT_uYNcy3G2vV2irIo-' in ancestors and createdTime > 'YYYY-MM-DDTHH:MM:00+07:00'`, đi hết các trang kết quả).
   Lưu danh sách [{id,title,mimeType,parentId}] vào /tmp/drive_moi.json (rỗng thì ghi `[]`).
3. Nhiệm vụ mới tỉnh giao mà xã Tân Mỹ phải thực hiện/phối hợp (chưa có trên trang xã): ghi /tmp/them.json theo cấu trúc phần tử `tasks`
   (ma, vb, nguon, lv, nd, dvt, viec, md "Trực tiếp"/"Phối hợp", ld, cq, ng, cv, ph, han, hanText, hanXa) – phân công theo `roster` dưới đây; không chắc ghi "cần xác minh".
   Không có thì dùng `-`.
4. `python3 tools/capnhat.py /tmp/qti/index.html /tmp/drive_moi.json /tmp/them.json YYYY-MM-DDTHH:MM` (giờ Việt Nam).
5. Nếu `thay_doi` = true: commit "Tự động cập nhật DD/MM/YYYY HH:MM" và push lên nhánh main.

Bộ máy xã: Văn phòng Đảng ủy – Nguyễn Công Viên (Chánh VP); Ban Xây dựng Đảng – Lê Thị Trà Giang (Trưởng ban); UBKT Đảng ủy – Dương Công Nhân (Chủ nhiệm);
VP HĐND-UBND – Lê Thuận Quynh (Chánh VP); Phòng Kinh tế – Trần Duy Hưng (Trưởng phòng); Phòng Văn hóa - Xã hội – Trương Thị Diệu Thúy (Trưởng phòng);
TT Phục vụ hành chính công – Võ Thị Cẩm Lệ; Công an xã – Nguyễn Văn Tiến (Trưởng Công an xã); BCH Quân sự xã – Hà Minh Giang (Phó CHT);
Trạm Y tế – Võ Ngọc Nam (Giám đốc); UBMTTQ xã – Trần Văn Sáng (Chủ tịch). Lãnh đạo: Võ Thị Thanh Thủy (Bí thư), Nguyễn Văn Vững (PBT TT), Nguyễn Văn Vương (PBT, CT UBND).
