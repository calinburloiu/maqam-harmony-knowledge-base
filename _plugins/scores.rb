# Turns scores in markdown into players, built by lilypond/play.py. See lilypond/README.md.
#
#   ![Alt text](folder/NAME.svg)   when NAME.ly is next to NAME.svg
#   ```lilypond score              a block of music; a plain "```lilypond" stays code

require "cgi"
require "digest"
require "fileutils"

module Scores
  FOLDER = "_scores"
  IMAGE = /!\[[^\]]*\]\(([^)\s]+)\.svg\)/
  PREAMBLE = %(\\version "2.26.0"\n\\include "example.ily"\n)

  def self.markdown?(page)
    page.respond_to?(:name) && page.name.to_s.end_with?(".md")
  end

  # The path of NAME.ly in the repository, for a link to NAME.svg on a page. Nil if there is no such score.
  # jekyll-relative-links makes the links absolute, with the baseurl, before the page is written.
  def self.source(site, page, link)
    link = CGI.unescape(link)
    folder = link.start_with?("/") ? site.source : File.join(site.source, File.dirname(page.path))
    path = File.expand_path("#{link.delete_prefix(site.baseurl.to_s).delete_prefix("/")}.ly", folder)
    path.delete_prefix("#{site.source}/") if path.start_with?("#{site.source}/") && File.file?(path)
  end

  # Yields the text of every ```lilypond score block, and puts the result in its place.
  def self.replace_blocks(markdown)
    fence, block = nil, nil
    markdown.lines.flat_map do |line|
      if fence
        if line =~ /\A {0,3}(`{3,}|~{3,})\s*\z/ && $1.start_with?(fence)
          fence = nil
          done, block = block, nil
          next [done ? yield(done.join) : line]
        end
        block ? (block << line; []) : [line]
      elsif line =~ /\A {0,3}(`{3,}|~{3,})\s*([^`]*)\z/
        fence = $1
        $2.split == %w[lilypond score] ? (block = []; []) : [line]
      else
        [line]
      end
    end.join
  end

  class Generator < Jekyll::Generator
    priority :lowest # after the plugins that make pages out of plain markdown files

    def generate(site)
      @site = site
      pages = site.pages.select { |page| Scores.markdown?(page) }
      pages.each { |page| page.data["render_with_liquid"] = false } # LilyPond also writes {% and {{
      scores = pages.flat_map { |page| linked(page) + inline(page) }.uniq
      return if scores.empty?

      play = File.join(site.source, "lilypond/play.py")
      system(play, "build", *scores, chdir: site.source) or raise Jekyll::Errors::FatalException, "A score failed, see above."
      scores.each { |score| publish(score.delete_suffix(".ly").delete_prefix("#{FOLDER}/") + ".play") }
    end

    def linked(page)
      page.content.to_s.scan(IMAGE).filter_map { |(link)| Scores.source(@site, page, link) }
    end

    def inline(page)
      scores = []
      page.content = Scores.replace_blocks(page.content.to_s) do |music|
        text = music.include?("\\version") ? music : PREAMBLE + music
        name = Digest::SHA256.hexdigest(text)[0, 16]
        scores << file = "#{FOLDER}/inline/#{name}.ly"
        FileUtils.mkdir_p(File.join(@site.source, FOLDER, "inline"))
        File.write(File.join(@site.source, file), text) unless File.exist?(File.join(@site.source, file))
        # One line inside a <div>, because a blank line would end the HTML.
        code = CGI.escapeHTML(music).gsub("\n", "&#10;")
        %(\n<div><score-player src="#{@site.baseurl}/inline/#{name}.play/score.json" label="Musical example"><pre><code>#{code}</code></pre></score-player></div>\n\n)
      end
      scores
    end

    def publish(folder)
      base = File.join(@site.source, FOLDER)
      Dir.children(File.join(base, folder)).reject { |name| name.start_with?(".") }.each do |name|
        @site.static_files << Jekyll::StaticFile.new(@site, base, folder, name)
      end
    end
  end

  Jekyll::Hooks.register :pages, :post_render do |page|
    next unless markdown?(page) && page.output

    page.output = page.output.gsub(/<img src="([^"]+)\.svg"[^>]*>/) do |image|
      source(page.site, page, $1) ? %(<score-player src="#{$1}.play/score.json">#{image}</score-player>) : image
    end
  end
end
