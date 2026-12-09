# American Hearts & Home

Static website for American Hearts & Home LLC (A Heart SH). It replaces the WordPress site with plain HTML, CSS, and a small script. There is no database and no plugin that can take the site down.

## Preview

From this folder:

```bash
python3 build_site.py
python3 -m http.server 8765
```

Open http://127.0.0.1:8765/

`build_site.py` rewrites the HTML pages from the copy in that file. Edit the generator, then run it again. Do not edit the generated HTML by hand if you plan to regenerate.

## Forms

Contact and job messages open the visitor’s email app addressed to office@aheartsh.com. This site does not store or forward submissions. Job applications can also go to the agency’s existing CareSmartz360 form. Medicaid applications use the existing page on hq.aheartsandhome.com.

## Publishing later

This copy is not connected to aheartsandhome.com. When the agency wants it public, upload the generated files to a static host and, separately, point DNS at that host. Options include Cloudflare Pages, Netlify, GitHub Pages, Vercel, or Amazon S3 with CloudFront. Any host that serves files will work.
