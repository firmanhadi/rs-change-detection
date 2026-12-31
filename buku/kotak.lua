-- kotak.lua — Filter Lua Quarto untuk sistem kotak pedagogis, judul langkah,
-- tab sistem operasi di PDF, dan bingkai tangkapan layar (.layar).
--
-- Lima kelas div polos yang didukung (tanpa heading di dalamnya):
--   .tujuan     -> "Tujuan bab"
--   .periksa    -> "Periksa hasil Anda"
--   .macet      -> "Kalau tidak muncul"
--   .coba       -> "Coba Sendiri"
--   .ringkasan  -> "Ringkasan"
-- Atribut opsional: judul="Judul kustom"

local KOTAK = {
  tujuan = {
    judul = "Tujuan bab",
    label = "TUJUAN",
    svg = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/></svg>',
  },
  periksa = {
    judul = "Periksa hasil Anda",
    label = "PERIKSA",
    svg = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8.5 12.5l2.5 2.5 4.8-5.2"/></svg>',
  },
  macet = {
    judul = "Kalau tidak muncul",
    label = "SOLUSI",
    svg = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a4 4 0 0 0-5.4 5.4l-5.6 5.6a1.5 1.5 0 0 0 2.1 2.1l5.6-5.6a4 4 0 0 0 5.4-5.4l-2.3 2.3-2.1-2.1 2.3-2.3z"/></svg>',
  },
  coba = {
    judul = "Coba Sendiri",
    label = "LATIHAN",
    svg = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M2 20h20"/><path d="M8 9l2.5 2L8 13"/><path d="M12.5 13h3.5"/></svg>',
  },
  ringkasan = {
    judul = "Ringkasan",
    label = "RINGKASAN",
    svg = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 4h12a1 1 0 0 1 1 1v16l-7-4-7 4V5a1 1 0 0 1 1-1z"/></svg>',
  },
}

local URUTAN_KELAS = { "tujuan", "periksa", "macet", "coba", "ringkasan" }

local function escape_html(s)
  return (s:gsub("&", "&amp;")
           :gsub("<", "&lt;")
           :gsub(">", "&gt;")
           :gsub('"', "&quot;"))
end

local function escape_latex(s)
  local map = {
    ["\\"] = "\\textbackslash{}",
    ["{"]  = "\\{",
    ["}"]  = "\\}",
    ["#"]  = "\\#",
    ["$"]  = "\\$",
    ["%"]  = "\\%",
    ["&"]  = "\\&",
    ["_"]  = "\\_",
    ["^"]  = "\\textasciicircum{}",
    ["~"]  = "\\textasciitilde{}",
  }
  return (s:gsub("[\\{}#$%%&_%^~]", map))
end

-- Mendukung backtick inline code sederhana di atribut judul="..."
local function format_judul_html(s)
  local out = {}
  local pos = 1
  while true do
    local a, b, code = s:find("`([^`]+)`", pos)
    if not a then
      table.insert(out, escape_html(s:sub(pos)))
      break
    end
    table.insert(out, escape_html(s:sub(pos, a - 1)))
    table.insert(out, "<code>" .. escape_html(code) .. "</code>")
    pos = b + 1
  end
  return table.concat(out)
end

local function format_judul_latex(s)
  local out = {}
  local pos = 1
  while true do
    local a, b, code = s:find("`([^`]+)`", pos)
    if not a then
      table.insert(out, escape_latex(s:sub(pos)))
      break
    end
    table.insert(out, escape_latex(s:sub(pos, a - 1)))
    table.insert(out, "\\texttt{" .. escape_latex(code) .. "}")
    pos = b + 1
  end
  return table.concat(out)
end

local function cari_jenis_kotak(classes)
  for _, k in ipairs(URUTAN_KELAS) do
    if classes:includes(k) then
      return k
    end
  end
  return nil
end

function Div(el)
  local jenis = cari_jenis_kotak(el.classes)
  if not jenis then
    return nil
  end

  local cfg = KOTAK[jenis]
  local kustom = el.attributes["judul"]
  local judul = (kustom and kustom ~= "") and kustom or cfg.judul
  local pakai_kustom = (kustom and kustom ~= "" and kustom ~= cfg.judul)

  if FORMAT:match("html") then
    local lencana = ""
    if pakai_kustom then
      lencana = '<span class="ec-kotak-lencana">' .. cfg.label .. '</span>'
    else
      lencana = '<span class="ec-kotak-lencana ec-kotak-lencana-halus">' .. cfg.label .. '</span>'
    end
    local kepala = string.format(
      '<div class="ec-kotak-kepala">'
        .. '<span class="ec-kotak-ikon">%s</span>'
        .. '<span class="ec-kotak-judul">%s</span>'
        .. '%s'
        .. '</div>',
      cfg.svg,
      format_judul_html(judul),
      lencana
    )
    local isi = pandoc.Div(el.content, pandoc.Attr("", { "ec-kotak-isi" }))
    local classes = { "ec-kotak", "ec-kotak-" .. jenis }
    local attrs = {
      ["role"] = "region",
      ["aria-label"] = cfg.label .. ": " .. judul,
    }
    return pandoc.Div(
      { pandoc.RawBlock("html", kepala), isi },
      pandoc.Attr(el.identifier, classes, attrs)
    )
  elseif FORMAT:match("latex") then
    local judul_tex = format_judul_latex(judul)
    local label_tex = ""
    if pakai_kustom then
      label_tex = "\\textbf{\\scriptsize\\MakeUppercase{" .. cfg.label .. "}}\\enspace\\textperiodcentered\\enspace "
    end
    local blocks = {}
    table.insert(blocks, pandoc.RawBlock(
      "latex",
      "\\begin{eckotak" .. jenis .. "}{" .. label_tex .. judul_tex .. "}"
    ))
    for _, blk in ipairs(el.content) do
      table.insert(blocks, blk)
    end
    table.insert(blocks, pandoc.RawBlock("latex", "\\end{eckotak" .. jenis .. "}"))
    return blocks
  end
  return nil
end

-- Tandai heading "## Langkah N — ..." agar bisa diberi aksen visual
function Header(el)
  if el.level == 2 then
    local teks = pandoc.utils.stringify(el.content)
    if teks:match("^Langkah%s+%d+") then
      if not el.classes:includes("ec-langkah") then
        el.classes:insert("ec-langkah")
      end
      return el
    end
  end
  return nil
end

-- Di PDF, sisipkan titik potong alami (\allowbreak) pada kode inline panjang
-- agar tidak keluar ke margin kanan (mis. json.load(f)["features"][0]["geometry"]).
function Code(el)
  if FORMAT:match("latex") and #el.text >= 20 then
    local escaped = escape_latex(el.text)
    -- Tambah \allowbreak setelah pemisah alami tanpa memotong tengah kata
    escaped = escaped
      :gsub("/", "/\\allowbreak{}")
      :gsub("%.", ".\\allowbreak{}")
      :gsub("%]", "]\\allowbreak{}")
      :gsub(":", ":\\allowbreak{}")
      :gsub(",", ",\\allowbreak{}")
      :gsub("\\_", "\\_\\allowbreak{}")
    return pandoc.RawInline("latex", "\\texttt{" .. escaped .. "}")
  end
  return nil
end

-- Di PDF:
-- (1) Diagram konsep di gambar/diagram/*.png otomatis memakai versi vektor .pdf
--     yang jauh lebih tajam dan lebih ringan.
-- (2) Tangkapan layar (.layar) dibungkus bingkai tipis dengan batas lebar/tinggi
--     aman tanpa memperbesar potongan kecil secara berlebihan.
function Image(el)
  if not FORMAT:match("latex") then
    return nil
  end

  -- Swap diagram PNG -> PDF vektor bila berkasnya berada di gambar/diagram/
  if el.src:match("gambar/diagram/0[1-4]%-[%w%-]+%.png$") then
    el.src = el.src:gsub("%.png$", ".pdf")
    return el
  end

  if el.classes:includes("layar") then
    local src = el.src
    local width = el.attributes["width"]
    local opt = "max width=0.92\\linewidth,max height=0.52\\textheight,keepaspectratio"
    if width and width ~= "" then
      -- "55%" bukan panjang LaTeX: ubah menjadi pecahan \linewidth
      local persen = width:match("^([%d%.]+)%%$")
      if persen then
        width = string.format("%.3f\\linewidth", tonumber(persen) / 100)
      end
      opt = "width=" .. width .. ",max height=0.52\\textheight,keepaspectratio"
    end
    return pandoc.RawInline(
      "latex",
      "\\eclayarimg{" .. opt .. "}{" .. src .. "}"
    )
  end
  return nil
end
