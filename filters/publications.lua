--[[
Builds the publication list from a BibTeX file, newest first.

Use in a .qmd:

  ---
  publications-bib: publications.bib      # path relative to the .qmd
  publications-highlight: Echevarria      # family name shown in bold
  filters:
    - filters/publications.lua
  ---

  ::: {#publications}
  :::

The empty div is replaced with one section per entry type:
  @article          -> Journal articles
  @incollection,
  @inproceedings    -> Book chapters and conference papers
  @techreport       -> Reports
  @unpublished      -> Under review and in preparation (uses the `note` field)
  anything else     -> Other

Authors written as `others` in the .bib show as "…" in the middle of the
list and "et al." at the end. Entries with a `doi` get a DOI link; entries
with only a `url` get a Link. A placeholder notice lists how many published
entries still have neither.
--]]

local stringify = pandoc.utils.stringify

local GROUPS = {
  { title = 'Journal articles', types = { ['article-journal'] = true, article = true } },
  { title = 'Book chapters and conference papers', types = { chapter = true, ['paper-conference'] = true } },
  { title = 'Reports', types = { report = true } },
  { title = 'Under review and in preparation', types = { manuscript = true } },
}

local function group_of(ref)
  for i, g in ipairs(GROUPS) do
    if g.types[ref.type] then return i end
  end
  return #GROUPS + 1   -- "Other"
end

local function year_of(ref)
  if not ref.issued then return nil end
  return tonumber(stringify(ref.issued):match('%d%d%d%d'))
end

local function is_ellipsis(author)
  if not author.literal then return false end
  local s = stringify(author.literal)
  return s == 'others' or s == '...' or s == '…'
end

local function str(s) return pandoc.Inlines(s) end

local function authors(ref, highlight)
  local items = {}
  for _, a in ipairs(ref.author or {}) do
    if is_ellipsis(a) then
      items[#items + 1] = 'ELLIPSIS'
    elseif a.literal then
      items[#items + 1] = str(stringify(a.literal))
    else
      local family = stringify(a.family or '')
      local name = family .. (a.given and (', ' .. stringify(a.given)) or '')
      local inl = str(name)
      if highlight and family == highlight then inl = pandoc.Inlines { pandoc.Strong(inl) } end
      items[#items + 1] = inl
    end
  end
  local etal = items[#items] == 'ELLIPSIS'
  if etal then table.remove(items) end

  local out = pandoc.Inlines {}
  for i, it in ipairs(items) do
    if i > 1 then
      if i == #items and not etal and it ~= 'ELLIPSIS' then out:extend(str(', & '))
      else out:extend(str(', ')) end
    end
    if it == 'ELLIPSIS' then out:insert(pandoc.Str('…')) else out:extend(it) end
  end
  if etal then out:extend(str(', et al.')) end
  return out
end

-- "Title" + "." unless it already ends in punctuation
local function with_period(inlines)
  local s = stringify(inlines)
  local out = pandoc.Inlines(inlines)
  if not s:match('[%.%?!]$') then out:insert(pandoc.Str('.')) end
  return out
end

local function entry(ref, highlight)
  local out = authors(ref, highlight)
  local year = year_of(ref)
  if year then out:extend(str(' (' .. year .. ').'))
  elseif not stringify(out):match('%.$') then out:insert(pandoc.Str('.')) end   -- avoid "et al.."
  if ref.title then
    out:insert(pandoc.Space())
    out:extend(with_period(ref.title))
  end

  -- where it appeared
  local venue = pandoc.Inlines {}
  if ref['container-title'] then
    venue:insert(pandoc.Emph(pandoc.Inlines(ref['container-title'])))
    if ref.volume then
      venue:extend(str(', ' .. stringify(ref.volume)))
      if ref.issue then venue:extend(str('(' .. stringify(ref.issue) .. ')')) end
    end
    if ref.page then venue:extend(str(', ' .. stringify(ref.page))) end
  elseif ref.type == 'report' then
    if ref.publisher then venue:extend(pandoc.Inlines(ref.publisher)) end
    if ref.number then
      if #venue > 0 then venue:extend(str(', ')) end
      venue:extend(pandoc.Inlines(ref.number))
    end
  elseif ref.publisher then
    venue:extend(pandoc.Inlines(ref.publisher))
  end
  if ref.note then
    if #venue > 0 then venue:extend(str('. ')) end
    venue:extend(pandoc.Inlines(ref.note))
  end
  if #venue > 0 then
    out:insert(pandoc.Space())
    out:extend(with_period(venue))
  end

  -- links
  if ref.DOI then
    local doi = stringify(ref.DOI):gsub('^https?://doi%.org/', '')
    out:insert(pandoc.Space())
    out:insert(pandoc.Link(str('DOI'), 'https://doi.org/' .. doi, 'doi:' .. doi, pandoc.Attr('', { 'pub-link' })))
  elseif ref.URL then
    out:insert(pandoc.Space())
    out:insert(pandoc.Link(str('Link'), stringify(ref.URL), '', pandoc.Attr('', { 'pub-link' })))
  end
  return out
end

-- Pandoc converts English titles to sentence case ("A monte carlo emulator").
-- Wrapping each title in one more pair of braces (BibTeX's "keep case" marker)
-- shows titles exactly as written in the .bib file.
local PROTECT = { title = true, booktitle = true }

local function protect_titles(txt)
  local out, pos = {}, 1
  while true do
    local s, e, name = txt:find('(%a+)%s*=%s*', pos)
    if not s then break end
    local prev = s > 1 and txt:sub(s - 1, s - 1) or ' '
    local open = txt:sub(e + 1, e + 1)
    if not PROTECT[name:lower()] or prev:match('[%w_]') or (open ~= '{' and open ~= '"') then
      out[#out + 1] = txt:sub(pos, e); pos = e + 1
    else
      local i, depth = e + 1, 0
      if open == '{' then
        repeat
          local c = txt:sub(i, i)
          if c == '{' then depth = depth + 1 elseif c == '}' then depth = depth - 1 end
          i = i + 1
        until depth == 0 or i > #txt
        out[#out + 1] = txt:sub(pos, e) .. '{{' .. txt:sub(e + 2, i - 2) .. '}}'
        pos = i
      else
        i = e + 2
        while i <= #txt do
          local c = txt:sub(i, i)
          if c == '{' then depth = depth + 1 elseif c == '}' then depth = depth - 1
          elseif c == '"' and depth == 0 then break end
          i = i + 1
        end
        out[#out + 1] = txt:sub(pos, e) .. '"{' .. txt:sub(e + 2, i - 1) .. '}"'
        pos = i + 1
      end
    end
  end
  out[#out + 1] = txt:sub(pos)
  return table.concat(out)
end

local function read_file(path)
  local f = io.open(path, 'r')
  if not f then return nil end
  local txt = f:read('a'); f:close()
  return txt
end

local function build(meta)
  local bibpath = meta['publications-bib'] and stringify(meta['publications-bib']) or 'publications.bib'
  local highlight = meta['publications-highlight'] and stringify(meta['publications-highlight']) or nil
  local base = (quarto and quarto.doc and quarto.doc.input_file) and pandoc.path.directory(quarto.doc.input_file) or '.'
  local txt = read_file(pandoc.path.join({ base, bibpath }))
  if not txt then
    io.stderr:write('[publications.lua] cannot read ' .. bibpath .. '\n')
    return { pandoc.Para(str('[Publication list unavailable: ' .. bibpath .. ' not found]')) }
  end

  local refs = pandoc.utils.references(pandoc.read(protect_titles(txt), 'bibtex'))
  local groups, missing = {}, 0
  for i, ref in ipairs(refs) do
    local g = group_of(ref)
    groups[g] = groups[g] or {}
    table.insert(groups[g], { ref = ref, year = year_of(ref), idx = i })
    if ref.type ~= 'manuscript' and not ref.DOI and not ref.URL then missing = missing + 1 end
  end

  local blocks = {}
  if missing > 0 then
    blocks[#blocks + 1] = pandoc.Div(
      { pandoc.Para({ pandoc.Strong(str('[PLACEHOLDER]')), pandoc.Space(),
        pandoc.Str(tostring(missing)), pandoc.Space(),
        table.unpack(str('published entries in ' .. bibpath .. ' have no DOI yet.')) }) },
      pandoc.Attr('', { 'pub-notice' }))
  end

  for gi = 1, #GROUPS + 1 do
    local list = groups[gi]
    if list then
      -- newest first; entries without a year (e.g. in preparation) on top; ties keep file order
      table.sort(list, function(a, b)
        local ya, yb = a.year or 9999, b.year or 9999
        if ya ~= yb then return ya > yb end
        return a.idx < b.idx
      end)
      local title = GROUPS[gi] and GROUPS[gi].title or 'Other'
      blocks[#blocks + 1] = pandoc.Header(2, str(title))
      local items = {}
      for _, e in ipairs(list) do items[#items + 1] = { pandoc.Plain(entry(e.ref, highlight)) } end
      blocks[#blocks + 1] = pandoc.Div({ pandoc.BulletList(items) }, pandoc.Attr('', { 'pub-list' }))
    end
  end
  return blocks
end

function Pandoc(doc)
  local built = nil
  doc.blocks = doc.blocks:walk({
    Div = function(div)
      if div.identifier == 'publications' then
        built = built or build(doc.meta)
        return built
      end
    end
  })
  return doc
end
