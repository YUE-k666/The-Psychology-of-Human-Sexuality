local function is(fmt) return FORMAT:match(fmt) ~= nil end
function Div(el)
  for _, name in ipairs({'box', 'refs'}) do
    if el.classes:includes(name) then
      if is('latex') then
        if name == 'box' then
          -- 专栏框内不能放浮动体，插图改为原地排版
          el = el:walk({ Figure = function(f)
            local img
            f:walk({ Image = function(i) img = i end })
            local blocks = { pandoc.RawBlock('latex', '\\begin{center}'), pandoc.Plain({ img }),
                             pandoc.RawBlock('latex', '\\end{center}') }
            if #img.caption > 0 then table.insert(blocks, pandoc.Para(img.caption)) end
            return blocks
          end })
        end
        local env = name == 'box' and 'bookbox' or 'bookrefs'
        table.insert(el.content, 1, pandoc.RawBlock('latex', '\\begin{'..env..'}'))
        table.insert(el.content, pandoc.RawBlock('latex', '\\end{'..env..'}'))
        return el
      elseif is('docx') then
        el.attributes['custom-style'] = name == 'box' and 'Box' or 'Refs'
        return el
      end
    end
  end
end
function Str(el)
  local pre, url = el.text:match('^(.-)(https?://.+)$')
  if url then
    local tail = url:match('[%.,;%)）。，；]+$') or ''
    url = url:sub(1, #url - #tail)
    return { pandoc.Str(pre), pandoc.Link(url, url), pandoc.Str(tail) }
  end
end
