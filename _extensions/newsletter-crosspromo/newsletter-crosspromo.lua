-- Adds a short "check out the other newsletter" box to every Kidney Watch and
-- AI in Medicine Watch issue, just above the "More issues" heading.
--
-- Enabled per folder in briefings/_metadata.yml and ai-watch/_metadata.yml,
-- which also set the `cross-promo` text, so issue files never need editing.
--
-- The box is raw HTML with inline styles on purpose: it also travels through
-- the full-content RSS feed into the Buttondown email (send_briefing.py keeps
-- everything above "More issues"), and Outlook ignores <style> blocks.
-- The link is root-relative; send_briefing.py makes it absolute for email.

local function esc(s)
  return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"):gsub('"', "&quot;"))
end

local function promo_block(cp)
  local name = esc(pandoc.utils.stringify(cp.name or ""))
  local url = esc(pandoc.utils.stringify(cp.url or ""))
  local blurb = esc(pandoc.utils.stringify(cp.blurb or ""))
  local cta = esc(pandoc.utils.stringify(cp.cta or "Read the latest issue and subscribe"))
  if name == "" or url == "" then
    return nil
  end
  local html = table.concat({
    '<div class="kw-crosspromo" style="border-left:3px solid #1a7a8a;background:#f2f8f9;',
    'border-radius:0 6px 6px 0;padding:0.9rem 1.1rem;margin:2rem 0 1.75rem;">',
    '<p style="margin:0 0 0.3rem;font-size:0.72rem;font-weight:700;letter-spacing:0.08em;',
    'text-transform:uppercase;color:#1a7a8a;">Also from lszabo.me</p>',
    '<p style="margin:0;line-height:1.55;color:#374151;">',
    '<strong style="color:#1a2332;">', name, '</strong>: ', blurb, ' ',
    '<a href="', url, '" style="color:#1a7a8a;font-weight:600;text-decoration:none;">',
    cta, ' &rarr;</a></p>',
    '</div>',
  })
  return pandoc.RawBlock("html", html)
end

function Pandoc(doc)
  if not quarto.doc.is_format("html") then
    return doc
  end
  local cp = doc.meta["cross-promo"]
  if not cp then
    return doc
  end
  local block = promo_block(cp)
  if not block then
    return doc
  end

  local blocks = doc.blocks
  local insert_at = #blocks + 1
  for i, b in ipairs(blocks) do
    if b.t == "Header" and (b.identifier == "more-issues"
        or pandoc.utils.stringify(b.content) == "More issues") then
      insert_at = i
      break
    end
  end
  blocks:insert(insert_at, block)
  return doc
end
