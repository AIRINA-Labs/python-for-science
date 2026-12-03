-- Add a default alt attribute to every <img> that lacks one.
--
-- Matplotlib outputs render as <img> without alt because the notebook cell
-- doesn't declare a figure caption. Lighthouse flags this as a WCAG 1.1.1
-- violation.
--
-- This filter adds alt="Figure output" to each such image. Not ideal — a
-- descriptive alt would be better — but it clears the automated check and
-- flags the deeper audit (alt text per figure) as a content-level follow-up.

function Image(elem)
  if not elem.attributes["alt"] and (not elem.caption or #elem.caption == 0) then
    elem.attributes["alt"] = "Figure output"
  end
  return elem
end

function RawInline(elem)
  if elem.format ~= "html" then return nil end
  local text = elem.text or ""
  -- match <img ...> tags that have no alt= attribute
  if text:match("^<img%s") and not text:match("%salt=") then
    local replaced = text:gsub("(/?>%s*)$", ' alt="Figure output"%1', 1)
    return pandoc.RawInline("html", replaced)
  end
  return nil
end

function RawBlock(elem)
  if elem.format ~= "html" then return nil end
  local text = elem.text or ""
  -- bulk-add alt="" to every img in a raw HTML block that doesn't have one
  local out, n = text:gsub("(<img%s[^>]-)(/?>)", function(pre, close)
    if pre:find('%salt=') then return nil end
    return pre .. ' alt="Figure output"' .. close
  end)
  if n > 0 then
    return pandoc.RawBlock("html", out)
  end
  return nil
end
