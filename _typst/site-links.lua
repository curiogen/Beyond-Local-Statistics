-- PDF only: links between pages of the website (methods.qmd#sec-data, ...) become absolute links to the
-- published website, so they work in the PDF. The HTML keeps its relative links.
local site = "https://curiogen.github.io/Beyond-Local-Statistics/"

function Link(el)
  local page, rest = el.target:match("^([%w_-]+)%.qmd(.*)$")
  if page then
    el.target = site .. (page == "index" and "" or page .. ".html") .. rest
  end
  return el
end
