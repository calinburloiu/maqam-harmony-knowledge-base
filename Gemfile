source "https://rubygems.org"

gem "jekyll", "~> 4.4"
gem "just-the-docs", "~> 0.10"
gem "commonmarker", "~> 2.0" # markdown as GitHub reads it, see _plugins/github_markdown.rb

# Parts of Ruby that Jekyll uses, and that Ruby 4 no longer includes.
gem "bigdecimal"
gem "logger"
gem "ostruct"

# Let plain markdown files, as GitHub shows them, become pages: no front matter, links between .md files.
group :jekyll_plugins do
  gem "jekyll-optional-front-matter"
  gem "jekyll-readme-index"
  gem "jekyll-relative-links"
  gem "jekyll-titles-from-headings"
end
