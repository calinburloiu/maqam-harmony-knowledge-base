# Makes a menu section, with a page that lists its notes, from each folder in `sections` of _config.yml.
class Sections < Jekyll::Generator
  def generate(site)
    (site.config["sections"] || {}).each_with_index do |(folder, title), index|
      site.pages.each { |page| page.data["parent"] = title if page.dir == "/#{folder}/" }
      section = Jekyll::PageWithoutAFile.new(site, site.source, folder, "index.md")
      section.content = "# #{title}\n"
      section.data.merge!("layout" => "default", "title" => title, "nav_order" => index + 2, "has_children" => true)
      site.pages << section
    end
  end
end
