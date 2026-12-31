-- Edisi cetak: entri Daftar Gambar cukup kalimat pertama keterangan gambarnya.
-- Quarto menulis \caption{\label{fig-..}teks panjang}; di sini (at: post-render) ditambahkan
-- argumen pendeknya: \caption[kalimat pertama]{\label{fig-..}teks panjang}.
local function tex(s)
  local ganti = { ["\\"] = "\\textbackslash{}", ["{"] = "\\{", ["}"] = "\\}", ["%"] = "\\%",
                  ["&"] = "\\&", ["#"] = "\\#", ["_"] = "\\_", ["$"] = "\\$",
                  ["~"] = "\\textasciitilde{}", ["^"] = "\\textasciicircum{}",
                  ["["] = "{[}", ["]"] = "{]}" }
  return (s:gsub("[\\{}%%&#_$~%^%[%]]", ganti))
end

local function raw(el, teks)
  return el and el.t == "RawInline" and el.text == teks
end

-- Urutan yang ditulis Quarto: \caption  {  Span(\label{fig-..})  teks...  }
local function label_gambar(el)
  if not el or el.t ~= "Span" then return false end
  local ada = false
  el:walk({ RawInline = function(r) if r.text:match("^fig%-") then ada = true end end })
  return ada
end

function Inlines(inlines)
  local ubah = false
  for i, el in ipairs(inlines) do
    if raw(el, "\\caption") and raw(inlines[i + 1], "{") and label_gambar(inlines[i + 2]) then
      local isi = {}
      for j = i + 3, #inlines do
        if raw(inlines[j], "}") then break end
        table.insert(isi, inlines[j])
      end
      local s = pandoc.utils.stringify(pandoc.Inlines(isi))
      local a = s:find("%. ")
      if a then s = s:sub(1, a - 1) end
      s = s:gsub("%.$", "")
      if #s > 0 then
        el.text = "\\caption[" .. tex(s) .. "]"
        ubah = true
      end
    end
  end
  if ubah then return inlines end
end
