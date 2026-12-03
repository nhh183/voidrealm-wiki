-- lua5.1 dump_hex.lua <VietHoa> <out.tsv>
-- Xuất id, phẩm, tên/loại/mô tả (Trung và Việt) của mọi Hextech.
local vh, out = arg[1], arg[2]
package.path = vh .. "/VoidRealm/scripts/?.lua;" .. package.path
local defs = require("tr_hex_defs")
local vi = dofile(vh .. "/VoidRealm_VietHoa/scripts/vrvh/data/effects.lua").by_id

local function clean(s) return (tostring(s or ""):gsub("[\t\r\n]", " ")) end
local f = assert(io.open(out, "w"))
for _, e in ipairs(defs.EFFECTS) do
    local v = vi[e.id] or {}
    f:write(table.concat({ e.id, clean(e.rarity), clean(e.name), clean(e.kind), clean(e.desc),
        clean(v.name), clean(v.kind), clean(v.desc) }, "\t"), "\n")
end
f:close()
