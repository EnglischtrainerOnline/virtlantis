# Virtlantis website

**Status: under construction.**

The website of Virtlantis, a free virtual learning community in Second Life and Kitely since 2006.

## Change the site

1. Edit a page in `content/`. Each page is one text file.
2. Rebuild the HTML:

   ```
   pip install markdown
   python3 build.py
   ```

3. Commit and push. GitHub Pages serves the HTML files in this folder.

Do not edit the `.html` files directly. The next build overwrites them.

## Launch

Set `UNDER_CONSTRUCTION = False` in `build.py` and rebuild. This removes the banner and allows search engines to index the site.

## Credits

Fonts: Alegreya and Alegreya Sans, SIL Open Font License (see `assets/fonts/`).
