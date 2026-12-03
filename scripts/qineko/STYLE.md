# Hướng dẫn dịch (qineko -> tiếng Việt)

Nguồn: tiếng Trung giản thể, wiki mod DST "Hư Không Dị Giới" (Void Realm). Văn phong: tài liệu game, rõ, gọn, đủ ý; KHÔNG tóm tắt, không bỏ câu.

## Định dạng file
- Vào: `work/qineko/batch/<gói>.tsv` dạng `số<TAB>đoạn`. Ra: `work/qineko/batch/<gói>.vi` dạng `số<TAB>bản dịch`, mỗi số đúng một dòng.
- Giữ nguyên mọi thẻ `<n>`, `</n>`, `<n/>` (được đổi thứ tự theo ngữ pháp Việt). Giữ `&lt; &gt; &amp;`.
- Không để sót chữ Hán. Giữ mọi con số. Số thập phân dùng dấu phẩy (4,6875) trong văn xuôi; trong công thức `floor(...)`/`max(...)` giữ dấu chấm.
- Nếu số trong chữ Hán viết kèm đơn vị, vẫn viết bằng chữ số.
- `work/qineko/batch/<gói>.terms`: tên bắt buộc dùng (`Hán=Việt`). Khi một tên trong đó chỉ là từ thường trong câu, dịch theo nghĩa.
- Vật phẩm không có trong terms: tra `work/qineko/vanilla.tsv` (DST gốc: zh, prefab, tên Việt) rồi `work/qineko/glossary.json` (khóa "names" và "strings"). Chỉ tự đặt tên khi không nơi nào có.

## Thuật ngữ
海克斯 Hextech | 虚空回廊 Hành Lang Hư Không | 犹格·索托斯之使 Sứ Giả Yog-Sothoth | 星衍 Tinh Diễn | 猩红 Huyết Hồng | 金块 Vàng Thỏi
重铸 rèn đúc | 重铸词条 dòng rèn đúc | 词条 dòng thuộc tính | 耐久 độ bền | 攻击距离 tầm đánh | 移速 tốc độ chạy | 伤害 sát thương
普通伤害 sát thương thường | 真实伤害 sát thương chuẩn | 位面伤害 sát thương vị diện | 减伤 giảm sát thương | 护甲 giáp | 冷却 hồi chiêu
魔力 ma lực | 理智 tinh thần | 饥饿 độ no | 生命 máu | 幸运值 may mắn | 掉落 rơi đồ | 召唤栏 ô triệu hồi | 召唤物 vật triệu hồi
技能强度 sức mạnh kỹ năng | 星衍护盾 Khiên Tinh Diễn | 知识点 điểm tri thức | 灌注 Rót Đầy | 皮肤/外观 skin / ngoại hình
饰品 phụ kiện | 饰品容器 hộp phụ kiện | 配方 công thức | 靠近X制作 "Đứng gần X, dùng ... để chế tạo" | 原版 game gốc | 宝藏袋 Túi Báu
获取 Cách nhận | 制作 Chế tạo | 用途 Công dụng | 效果 Hiệu ứng | 属性 Thuộc tính | 召唤 Triệu hồi | 掉落 Rơi đồ | 使用 Sử dụng | 拆除 Phá dỡ | 烹饪 Nấu ăn | 外观 Ngoại hình
