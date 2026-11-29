# Interlace

Find the papers that two or more universities wrote together, and the researchers who connect them.

- **Search** any 2–5 universities (autocomplete over every institution in OpenAlex).
- **Filter** by subject field, year range, keyword; sort by most cited or newest; include or exclude 50+ author consortium papers.
- **Papers**: every joint paper, authors coloured by university. Click one for full author list and affiliations.
- **Researchers**: who at each university co-authors most across the divide. "also X" marks people holding both affiliations.
- **Network**: a force graph of the co-authorship links, clustered by university. Click a person to see their joint papers and their co-authors at the other universities.
- **Find a supervisor**: pick a university and a topic. Researchers publishing on it there are ranked by how much and how recently they publish, with extra weight for papers they led (last or corresponding author). Each shows their group and department, industry ties (company co-authors and company funders), whether they are still at that university, and any listed email.
- **Researcher profile**: group, department, industry ties, funders, h-index, latest papers, contact links and a draft introduction email. Save people to a shortlist and copy it into a spreadsheet.

Data comes live from [OpenAlex](https://openalex.org) (free, CC0, no key). If the API can't be reached, the app falls back to `data/sample.json`, a saved snapshot of the most-cited joint papers among 8 universities.

## Run it

It's a static site with no build tooling needed to run it. Serve the folder (opening `index.html` as a file blocks the sample fallback):

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000. To publish, drop the folder on GitHub Pages, Netlify or Vercel.

## Edit it

- `src/app.html` is the source. Run `python3 scripts/build.py` to produce `index.html` (standalone) and `dist/app.html` (hosted preview fragment).
- `python3 scripts/build_sample.py` refreshes the offline sample from the live API.
