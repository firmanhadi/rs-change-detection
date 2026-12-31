-- Edisi cetak 15,5 cm: tabel tanpa lebar kolom memakai lebar alaminya dan bisa meluap ke
-- margin. Bila isinya terlalu panjang untuk satu baris, kolomnya diberi lebar sebanding
-- dengan isi terpanjangnya, sehingga teksnya melipat di dalam kolom.
-- Dijalankan paling awal (at: pre-ast), saat tabel masih berupa Table pandoc biasa.
local BATAS = 56      -- kira-kira jumlah huruf yang muat selebar halaman (huruf tabel kecil)
local MAKS = 44       -- satu sel tidak dihitung lebih panjang dari ini

local function panjang(cell)
  local n = 0
  for kata in pandoc.utils.stringify(cell.contents):gmatch("[^\n]+") do
    n = math.max(n, #kata)
  end
  return math.min(n, MAKS)
end

function Table(tbl)
  for _, cs in ipairs(tbl.colspecs) do
    if cs[2] then return nil end          -- penulis sudah menentukan lebar: biarkan
  end
  local lebar = {}
  local function baris(rows)
    for _, row in ipairs(rows) do
      for i, cell in ipairs(row.cells) do
        lebar[i] = math.max(lebar[i] or 3, panjang(cell))
      end
    end
  end
  baris(tbl.head.rows)
  for _, body in ipairs(tbl.bodies) do baris(body.head); baris(body.body) end
  local total = 0
  for i = 1, #tbl.colspecs do lebar[i] = lebar[i] or 3; total = total + lebar[i] + 2 end
  if total <= BATAS then return nil end   -- muat apa adanya
  local sisa, n = 1.0, #tbl.colspecs
  for i = 1, n do
    local w = math.max((lebar[i] + 2) / total, 0.10)
    tbl.colspecs[i][2] = w
    sisa = sisa - w
  end
  if sisa < 0 then                        -- kolom minimum membuat jumlahnya lebih dari 1
    local jumlah = 1.0 - sisa
    for i = 1, n do tbl.colspecs[i][2] = tbl.colspecs[i][2] / jumlah end
  end
  return tbl
end
