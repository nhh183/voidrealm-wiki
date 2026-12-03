## 6. Ghi chú tay khi dịch (đợt 1 và 2)

| Mục | Wiki nói | Đối chiếu mod | Đang làm |
|---|---|---|---|
| Tinh Diễn và các vũ khí phái sinh | Có thiết lập máy chủ “仅兼容的武器重铸” / “让所有武器可重铸” | Không thấy hai lựa chọn này trong `modinfo.lua` 2.4.2 (nhóm 重铸系统 chỉ có giới hạn số dòng) | Giữ theo wiki, dịch “chỉ rèn đúc vũ khí tương thích” / “cho phép rèn đúc mọi vũ khí” |
| Rèn lại / rèn đúc | 重铸 | `configs.lua` dùng “rèn đúc”; phần tiếng Việt cũ trong mod gốc dùng “rèn lại” | Dùng “rèn đúc” theo mod dịch |

Vật phẩm DST gốc lấy tên từ mod “DST Tiếng Việt” (workshop 1505604916), kể cả những tên trước đó lấy từ mod Void Realm
(Máy giả kim, Tay Máy Bóng Tối…). Ngoại lệ: 长矛 giữ “Trường Thương” và 激光眼/魔焰眼 giữ “Mắt Laser”/“Mắt Ma Diễm” theo mod Void Realm
(mod DST Tiếng Việt gọi là Giáo, Retinazor, Spazmatism).

Tên skin đặt tay, cả hai mod không có, cần duyệt: Thương Đình Chi Ác (苍霆之握), Chú Minh Tinh Nhận (注铭晶刃), “mèo dài nấm” (蘑菇长猫).

## 7. Chỗ wiki tự mâu thuẫn hoặc đáng kiểm lại (ghi nhận khi dịch, CHƯA đối chiếu với code mod)

Tất cả được dịch đúng như wiki viết.

| Mục | Vấn đề |
|---|---|
| Trượng Nước Biển | Đầu bài ghi đã gỡ ở 2.4.2, cuối bài vẫn ghi dùng để chế Huyễn Hải Nguyệt Hoa (cũng đã gỡ) |
| Hoa Sương Mù Tử Vong | Trong game vẫn hiện tên 阿比盖尔之花 (Hoa Abigail), khác tên trên wiki |
| Trượng Sao Băng / Bụi Tiên | Một chỗ ghi cần 陨铁矿×40, chỗ khác ghi 40 陨石锭 |
| Măng đá bị nhiễm | Nói “ba loại” sinh vật bóng tối nhưng liệt kê 4 tên |
| 暴怒药水 / 怒气药水 | Cùng nguyên liệu, hiệu ứng khác nhau |
| 魔力晶石 (công dụng) | Ghi 神圣胸甲, trong khi trang bị tên là 神圣板甲 |
| Cá Koi Hắc Đàn / Cá Hắc Diệu Thạch | Thối thành Tro chứ không phải đồ thối |
| Linh Hồn Song Sinh | Nói tăng “45%” nhưng hệ số cộng ghi 0,75 |
| Bia Khắc - Linh Hồn Song Sinh | Mô tả chế tạo ghi 60%, thực tế 150%; “六边形效果” có vẻ là Hextech |
| Tinh Thần Chi Sát | Ngưỡng bật nảy cho 99/101 lần trúng thay vì 6/8; lưỡi hái ảo ảnh trong mô tả không tồn tại |
| Sứ Giả Yog-Sothoth (khiên linh hồn) | Đoạn nguồn lặp ý |
| Ma Tôn Sao Biển | Tài liệu cũ ghi Quặng Huyết Hồng×10, cầu mắt×1; bản cài đặt là ×5 và ×2 |
| Mắt Laser / Mắt Ma Diễm | Máu nâng lên 175000 nhưng ngưỡng chuyển giai đoạn vẫn tính theo 10000+10000 |
| Trượng Ma Nhãn | “Khoảng cách giữ mục tiêu 30” trùng phạm vi tìm kiếm, có vẻ sai |
| Phản Hồn Điệp | Câu mở đầu nhắc khả năng hồi sinh nhưng phần sau không mô tả |

Wiki cũng tự ghi nhiều chỗ mô tả trong game lệch với hành vi thực của mod (Tuyết Lở, Gió Thiên Đường, Kiếm Thiên Đỉnh,
Bùa Hộ Mệnh Ánh Trăng, Vỏ Sò Mặt Trăng, Lăng Kính Terra, Kiếm Cây Thông Noel, 魔力花, 魔瘴瓶, 寂寥之核, 皇家凝胶, 甲壳炸弹, 剧毒烧瓶…).

## 8. Tên chưa thống nhất giữa các nguồn tên

| Tiếng Trung | Vấn đề |
|---|---|
| 血脊 / 血棘 | Mod dịch gọi cả hai là “Huyết Tích” |
| 血腥屠戮者 / 血腥屠刀 | Cùng là “Đồ Tể Khát Máu” (bản dịch thêm “tên cũ / tên mới”) |
| 空浇水壶 / 浇水壶 | Cùng là “Bình Tưới Nước đã cạn” |
| 龙蝇 | “Chuồn Chuồn” (DST Tiếng Việt) và “Ruồi Rồng” (mod Void Realm); đang dùng “Chuồn Chuồn” |
| 天体英雄 | “Chiến Binh Thiên Hà” (đang dùng) và “Anh Hùng Thiên Thể” |
| 仿-丛林晶塔 / 仿-海洋晶塔 | Một tên không có chữ “Giả”, một tên có |
| 神庙 | Mod dịch tên là “Cổng Đền Thờ”, đọc gượng ở câu “bên trong Cổng Đền Thờ” |

Ngoài mục 5, subagent còn tự đặt tên cho một số sinh vật, vật phẩm và khái niệm không có trong hai mod dịch;
các tên này nằm trực tiếp trong `scripts/qineko/tr/g*.tsv`.
| 金锭 / 金块 | Hai vật phẩm khác nhau nhưng tên gần giống: “Thỏi Vàng” (mod Void Realm) và “Vàng Thỏi” (DST Tiếng Việt) |

Bảng tên đặt tay để sửa một lần: `docs/ten-tu-dat.tsv` (điền cột “tên mới”, rồi chạy
`python scripts/qineko/names_list.py apply` và `python scripts/qineko/build.py`).
