-- tabset-pdf.lua — Dijalankan pada fase pre-quarto agar ::: {.panel-tabset}
-- di PDF tercetak sebagai kotak berlabel rapi (bukan subbab bernomor yang
-- mengacaukan penomoran langkah dan Daftar Isi). Di HTML tidak mengubah apa pun.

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

local function ikon_tab(judul)
  local lower = judul:lower()
  if lower:match("win") then
    return "\\faWindows"
  elseif lower:match("mac") or lower:match("linux") or lower:match("unix") then
    return "\\faTerminal"
  else
    return "\\faLayerGroup"
  end
end

function Div(el)
  if not FORMAT:match("latex") then
    return nil
  end
  -- Tahan gambar langkah sebelumnya agar callout Quarto tidak mendahului gambarnya
  for _, cls in ipairs(el.classes) do
    if cls:match("^callout%-") then
      return { pandoc.RawBlock("latex", "\\FloatBarrier"), el }
    end
  end
  if not el.classes:includes("panel-tabset") then
    return nil
  end

  -- Cari level heading pertama sebagai pemisah tab
  local tab_level = nil
  for _, blk in ipairs(el.content) do
    if blk.t == "Header" then
      tab_level = blk.level
      break
    end
  end
  if not tab_level then
    return nil
  end

  local tabs = {}
  local current = nil
  local preamble = {}

  for _, blk in ipairs(el.content) do
    if blk.t == "Header" and blk.level == tab_level then
      current = {
        judul = pandoc.utils.stringify(blk.content),
        isi = {},
      }
      table.insert(tabs, current)
    elseif current then
      table.insert(current.isi, blk)
    else
      table.insert(preamble, blk)
    end
  end

  if #tabs == 0 then
    return nil
  end

  local out = {}
  -- Tahan gambar langkah (.layar) sebelumnya agar tidak membelah kotak tab OS
  table.insert(out, pandoc.RawBlock("latex", "\\FloatBarrier"))
  for _, blk in ipairs(preamble) do
    table.insert(out, blk)
  end

  for _, tab in ipairs(tabs) do
    local ikon = ikon_tab(tab.judul)
    local judul_tex = escape_latex(tab.judul)
    table.insert(
      out,
      pandoc.RawBlock(
        "latex",
        "\\begin{ectabos}{" .. ikon .. "\\hspace{0.55em}" .. judul_tex .. "}"
      )
    )
    for _, blk in ipairs(tab.isi) do
      table.insert(out, blk)
    end
    table.insert(out, pandoc.RawBlock("latex", "\\end{ectabos}"))
  end

  return out
end
