# Kế hoạch cập nhật wiki Hư Không Dị Giới theo qineko.wiki/terraria

Ngày lập: 2026-12-04

## 0. Hiện trạng (đã khảo sát)

| | Wiki hiện tại (`voidrealm-wiki`) | Nguồn mới `qineko.wiki/terraria` |
|---|---|---|
| Nguồn cũ | `wiki.alan.plus/?type=tr`, mod 2.2.4, đồng bộ 2026-08-26 | Khớp mod **2.4.2** (bản đã Việt hóa) |
| Số mục | 376 mục + 13 mục cơ chế | **567 mục** |
| Phân loại | 1 `category` / mục (17 loại: 武器篇, 饰品篇…) | **Nhiều tag** / mục (20 tag: 武器, 饰品, 机制, BOSS…) |
| Nội dung | `html` đã dịch, `keywords` liên quan | Markdown: tiêu đề `##`, bảng (274), công thức KaTeX (424), ảnh inline (~2040, `qast:base/...`), link chéo `#entryId`, khối `:::sub-card` / item-grid |
| Dữ liệu thô | `app/wiki-data.json` (635 KB) | `index.html` 1 trang (3,6 MB) + `/search/wiki-55.json` (2,6 MB, có markdown gốc) |
| Script dịch | `package.json` gọi `scripts/localize-wiki-vi.mjs` nhưng **file không còn** | — |

Khối lượng dịch: ~240.000 chữ Hán trong phần nội dung. Riêng mục **海克斯** có bảng 411 Hextech (108 cơ bản + 303 mở rộng) — **khớp đủ 411 id** trong `VoidRealm_VietHoa/scripts/vrvh/data/effects.lua`.

Đối chiếu tên: 460/567 mục tìm được tên qua `STRINGS.NAMES` gán tĩnh (`vrvh/data/strings.lua`); 107 mục còn lại (đạn `tr_ammo_*`, `vr_temple_*`, `tr_queen_slime*`, túi kho báu…) có trong mod gốc 2.4.2 nhưng tên nằm ở bảng `names`/`{zh=..}` → lấy qua từ điển `tmp/voidrealm_scan/src_all.tsv` + `tr/NN.tsv`. Đã thấy 21 mục **tên tiếng Trung trên wiki khác tên trong mod** (vd. 草剑 ≠ 草薙剑, 火山 ≠ 炽焰巨剑, 血棘 ≠ 血脊, 丛林晶塔 ≠ 丛林晶塔基座; 猩红头盔 trong mod gốc bị lỗi mã hóa `鐚╃孩澶寸洈`).

## 1. Nguyên tắc

1. **Giữ bố cục**: giữ nguyên giao diện Notion-style (`page.tsx`, `mechanics.tsx`, `globals.css`): tab *Danh sách* / *Cơ chế*, lưới thẻ, bảng chi tiết (peek), ô tìm kiếm + Ctrl K, bộ lọc, "Vật phẩm liên quan". Chỉ sửa code ở mức cần để đọc dữ liệu mới (tag nhiều giá trị, nội dung có bảng/công thức).
2. **Nội dung dịch lại toàn bộ** từ qineko (bỏ hết `html` cũ của wiki.alan.plus).
3. **Tên vật phẩm / sinh vật / công trình** = tên trong mod dịch `VietHoa/VoidRealm_VietHoa` (tra theo prefab trước, theo chữ Hán sau). Không tự đặt tên mới nếu mod đã có.
4. **Hextech**: tên + loại + mô tả lấy thẳng từ `effects.lua` (theo id).
5. **Mô tả** (Hextech, và các câu mô tả trong game mà wiki trích: `RECIPE_DESC`, `DESCRIBE`, mô tả buff/skin…) dùng bản dịch của mod. Khi nội dung wiki **khác** mod → vẫn dùng bản mod, ghi lại vào file xung đột (mục 6).
6. Thuật ngữ theo glossary đã dùng: Hextech, Hành Lang Hư Không, Sứ Giả Yog-Sothoth, Tinh Diễn, Huyết Hồng, thỏi vàng, "Bậc" (Bậc Bạc / Bậc Vàng / Bậc Lăng Sắc / Bậc Hư Không)…

## 2. Pha 1 — Lấy dữ liệu nguồn (snapshot)

Thư mục làm việc `work/qineko/` (đã nằm trong `.gitignore`).

- `scripts/qineko/fetch.mjs`: tải `https://qineko.wiki/terraria` + `/search/wiki-55.json`, lưu kèm ngày tải.
- `scripts/qineko/parse.mjs` → `work/qineko/entries.json`, mỗi mục:
  `entryId, anchor (prefab), aliases[], titleZh, tags[] (id, tên, màu), markdown, representativeImage, inlineAssets[]`.
  - Markdown lấy từ search JSON (phần trước dòng tag/pinyin); đối chiếu với HTML đã render để kiểm đủ 567 mục.
  - Bảng `entryId → anchor` để đổi link `#eXXXX` thành link nội bộ theo prefab.
- Ảnh: tải ảnh đại diện (`max-66`/lớn hơn) + ảnh inline (`qineko-asset:` / `qast:base/*`) về `public/items/` và `public/assets/`; mục nào đã có `public/items/<prefab>.png` cũ thì giữ ảnh cũ. Ghi nguồn qineko ở chân trang.

## 3. Pha 2 — Bảng tên & glossary (từ mod dịch)

`scripts/qineko/glossary.py` (Python, đọc thẳng dữ liệu mod) → `work/qineko/glossary.json`:

1. **prefab → tên Việt**: `vrvh/data/strings.lua` (NAMES) + bảng `names`/`{zh=…}` của mod gốc qua `tmp/voidrealm_scan/src_all.tsv` ⨝ `tr/*.tsv`.
2. **chữ Hán → tên Việt**: toàn bộ dict `src_all.tsv` ⨝ `tr/*.tsv` (cho link/ảnh inline chỉ có tên Hán).
3. **Vật phẩm DST gốc** (`base/researchlab` = 科学机器, 金块, 噩梦燃料… ~300 ref): ưu tiên tên trong dict mod; nếu mod không có thì dùng tên đã dùng trên wiki cũ (`wiki-data.json`), cuối cùng là bảng tay `vanilla_vi.tsv` — liệt kê để bạn duyệt.
4. **Hextech**: `effects.lua` `by_id` + map `tên Hán → id` từ `tr_hex_defs` (src_all.tsv dòng `id = … name = …`).
5. **Tag** (20 cái) → tên Việt, tái dùng tên category cũ: 武器 Vũ khí, 饰品 Phụ kiện, 材料 Nguyên liệu, 料理 Món ăn, 药水 Thuốc, BOSS Boss, 召唤物 Triệu hồi, 机制 Cơ chế, 穿戴 Trang bị, 食材 Thực phẩm, 容器 Vật chứa, 地形 Địa hình, 魔法 Phép thuật, 人物 Nhân vật…

Báo cáo: mục không tìm được tên trong mod → đưa vào file xung đột (mục "Thiếu tên trong mod"), tạm dịch tay.

## 4. Pha 3 — Dịch nội dung

- Đơn vị dịch: 1 file / mục `work/qineko/vi/<anchor>.md`, giữ nguyên cú pháp markdown, link, `qast:` ref, bảng, khối `:::`, công thức `$…$` (chỉ dịch chữ Hán bên trong `\text{}`).
- Trước khi dịch, script **thay sẵn** mọi tên riêng đã có trong glossary (link `[X](#id)`, alt ảnh, tên Hextech) để bản dịch bắt buộc dùng đúng tên mod.
- **Bảng Hextech** (mục 海克斯 — 411 dòng): sinh tự động từ `effects.lua`, không dịch tay. Văn bản giới thiệu phía trên bảng thì dịch.
- Thứ tự theo tag, mỗi đợt ~40–60 mục: Cơ chế/Hextech/Hành Lang Hư Không → Vũ khí → Phụ kiện → Trang bị → Boss/Sinh vật → Món ăn/Thuốc → còn lại.
  **Điểm duyệt**: sau đợt đầu (~20 mục Vũ khí + mục Hextech) dừng để bạn xem văn phong rồi mới chạy tiếp.
- Kiểm tra tự động mỗi file (`scripts/qineko/check.mjs`):
  - không còn chữ Hán (trừ `originalTitle`);
  - số liệu giữ nguyên (so tập con số giữa bản Hán và bản Việt);
  - số link / ảnh / hàng bảng / công thức bằng bản gốc;
  - tên riêng khớp glossary.

## 5. Pha 4 — Dựng dữ liệu & sửa code tối thiểu

- `scripts/build-wiki.mjs` (thay cho `localize-wiki-vi.mjs` đã mất; cập nhật script `localize:wiki` trong `package.json`): markdown Việt → HTML (`marked` + `katex` render sẵn lúc build + xử lý `:::sub-card`/item-grid) → `app/wiki-data.json` theo schema cũ, thêm trường:
  - `tags: [{id,name,originalName,color}]` (giữ `category` = tag chính để thẻ hiện như cũ);
  - `keywords` = các mục được link trong nội dung (thay "Vật phẩm liên quan").
- `page.tsx`: bộ lọc `<select>` đổi sang lọc theo tag (mục có nhiều tag vẫn hiện), tìm kiếm thêm alias/prefab; tab **Cơ chế** = các mục tag 机制 + Hextech + Hành Lang Hư Không + Truy Nã Vua Lợn (thay nhóm "Thay đổi bản gốc" cũ).
- `globals.css`: chỉ thêm style cho bảng, KaTeX (import `katex.min.css`), ảnh inline 32px, sub-card. Không đổi bố cục.
- Cập nhật `syncedAt`, `source = https://qineko.wiki/terraria`, `version = 2.4.2`, intro mod.

## 6. File ghi xung đột (bàn giao cho bạn)

`docs/conflicts-qineko-vs-mod.md` — sinh bằng script + ghi tay khi dịch, chia mục:

1. **Hextech**: so mô tả **tiếng Trung** trên wiki với `desc` tiếng Trung trong mod gốc (`tr_hex_defs`). Khác số liệu / khác điều kiện → ghi `id | tên | wiki (Hán) | mod (Hán) | bản Việt đang dùng (mod)`.
2. **Tên khác nhau**: tên Hán trên wiki ≠ tên trong mod (21 mục đã thấy, vd. 草剑/草薙剑, 火山/炽焰巨剑, 血腥屠刀/血腥屠戮者, các 晶塔 ↔ 晶塔基座; 猩红头盔 bị lỗi mã hóa trong mod gốc).
3. **Mô tả trong game khác wiki**: câu wiki trích (`RECIPE_DESC`, `DESCRIBE`, mô tả skin/buff) khác chuỗi trong mod.
4. **Số liệu mâu thuẫn**: wiki ghi một số, chuỗi trong mod ghi số khác (sát thương, thời gian, % …).
5. **Thiếu trong mod dịch**: tên/mô tả wiki có mà `VoidRealm_VietHoa` chưa có bản dịch (tạm dịch tay — có thể bổ sung ngược vào `tr/*.tsv` nếu bạn muốn).

Mỗi dòng có link tới mục wiki tương ứng.

## 7. Pha 5 — Kiểm tra & bàn giao

- `npm run build`, `npm run lint`.
- Chạy `next dev`, xem trong trình duyệt: lưới thẻ, bộ lọc tag, Ctrl K, peek chi tiết, bảng Hextech 411 dòng, công thức, ảnh inline, link chéo, tab Cơ chế, giao diện điện thoại.
- Script quét toàn bộ `wiki-data.json`: không còn chữ Hán ngoài `originalTitle`; mọi link nội bộ trỏ tới mục tồn tại; mọi ảnh có file.
- Làm trên nhánh riêng (repo đang có thay đổi chưa commit ở `package.json`/`package-lock.json`, `vercel.json` chưa track) — commit/deploy khi bạn đồng ý.

## 8. Cập nhật sau này

Chạy lại `fetch` → `parse` → diff markdown theo `entryId` với snapshot cũ → chỉ dịch lại mục đổi → `build-wiki`. Khi mod dịch đổi tên/mô tả: chạy lại `glossary` + `build-wiki` (bảng Hextech tự cập nhật).

## Giả định cần bạn xác nhận

- "Phần mô tả dùng trong mod dịch" được hiểu là: mô tả Hextech + các câu mô tả trong game (recipe/describe/skin/buff) mà wiki trích. Phần văn giải thích cơ chế của wiki (dài, không có trong mod) thì dịch mới từ qineko.
