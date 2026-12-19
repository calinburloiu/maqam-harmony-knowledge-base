# Reads markdown as GitHub does, because the notes are written for both. Jekyll's own kramdown differs, for example in
# "\|" inside code in a table, and in code blocks with two words after the fence.
require "commonmarker"
require "rouge"

class Jekyll::Converters::Markdown::GitHub
  OPTIONS = {
    render: { unsafe: true, github_pre_lang: false, hardbreaks: false },
    extension: { table: true, strikethrough: true, autolink: true, tasklist: true, footnotes: true, header_ids: "" },
  }.freeze
  ANCHOR = %r{<a href="#[^"]*"[^>]* class="anchor"></a>(?=</h[1-6]>)}
  CODE = %r{<pre><code(?: class="language-([^"\s]+)[^"]*")?>(.*?)</code></pre>}m

  def initialize(_config); end

  def convert(content)
    html = Commonmarker.to_html(content.encode("UTF-8"), options: OPTIONS, plugins: { syntax_highlighter: nil })
    # The theme adds its own links to headings, and wants code in Rouge's markup.
    html.gsub(ANCHOR, "").gsub(CODE) { $&.include?("&#10;") ? $& : highlight($1, $2) }
  end

  def highlight(language, code)
    lexer = Rouge::Lexer.find(language) || Rouge::Lexers::PlainText
    code = Rouge::Formatters::HTML.new.format(lexer.new.lex(CGI.unescapeHTML(code)))
    %(<div class="language-#{language || "plaintext"} highlighter-rouge"><div class="highlight">) +
      %(<pre class="highlight"><code>#{code}</code></pre></div></div>)
  end
end
