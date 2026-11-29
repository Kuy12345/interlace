"""Build data/sample.json: a real OpenAlex snapshot used when the live API is unreachable
(e.g. inside a sandboxed preview). Usage: python3 scripts/build_sample.py"""
import json, itertools, urllib.request, urllib.parse, time, pathlib

API = "https://api.openalex.org"
UNIS = {
    "I40120149": "University of Oxford",
    "I241749": "University of Cambridge",
    "I47508984": "Imperial College London",
    "I63966007": "Massachusetts Institute of Technology",
    "I97018004": "Stanford University",
    "I35440088": "ETH Zurich",
    "I185261750": "University of Toronto",
    "I165779595": "University of Melbourne",
}
PER_PAIR = 90
SEL = "id,doi,title,publication_year,cited_by_count,primary_location,primary_topic,authorships"

def get(path, **params):
    url = API + path + "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.load(r)
        except Exception as e:
            time.sleep(1.5 * (attempt + 1)); err = e
    raise err

short = lambda u: u.rsplit("/", 1)[-1] if u else None
uni_ids = list(UNIS)
insts, inst_ix = [], {}
def inst(i):
    k = short(i["id"])
    if k not in inst_ix:
        inst_ix[k] = len(insts); insts.append([k, i.get("display_name") or "", i.get("country_code") or ""])
    return inst_ix[k]
for u in uni_ids: inst({"id": u, "display_name": UNIS[u]})

fields, works, work_ix, pairs = {}, [], {}, {}
for a, b in itertools.combinations(uni_ids, 2):
    flt = f"authorships.institutions.lineage:{a},authorships.institutions.lineage:{b},authors_count:<51,type:article|review|preprint"
    res = get("/works", filter=flt, per_page=PER_PAIR, sort="cited_by_count:desc", select=SEL)
    fg = get("/works", filter=flt, group_by="primary_topic.field.id")["group_by"]
    yg = get("/works", filter=flt, group_by="publication_year")["group_by"]
    for g in fg:
        if g["key"] != "unknown": fields[short(g["key"])] = g["key_display_name"]
    ids = []
    for w in res["results"]:
        k = short(w["id"])
        if k not in work_ix:
            pt = w.get("primary_topic") or {}
            if pt.get("field"): fields[short(pt["field"]["id"])] = pt["field"]["display_name"]
            src = ((w.get("primary_location") or {}).get("source") or {})
            au = []
            for x in w["authorships"][:50]:
                direct = [inst(i) for i in x["institutions"]]
                lin = set()
                for i in x["institutions"]:
                    for l in i.get("lineage") or []:
                        if short(l) in UNIS: lin.add(uni_ids.index(short(l)))
                au.append([x["author"]["display_name"], short(x["author"]["id"]), direct, sorted(lin)])
            work_ix[k] = len(works)
            works.append({"id": k, "t": w["title"], "y": w["publication_year"], "c": w["cited_by_count"],
                          "v": src.get("display_name"), "doi": w.get("doi"),
                          "f": short(pt["field"]["id"]) if pt.get("field") else None,
                          "tp": pt.get("display_name"), "a": au})
        ids.append(work_ix[k])
    pairs[f"{a}|{b}"] = {"total": res["meta"]["count"],
                         "fields": [[short(g["key"]), g["count"]] for g in fg if g["key"] != "unknown"],
                         "years": [[int(g["key"]), g["count"]] for g in yg if g["key"].isdigit()],
                         "works": ids}
    print(a, b, res["meta"]["count"], len(ids))

out = {"built": time.strftime("%Y-%m-%d"), "unis": uni_ids, "insts": insts, "fields": fields, "pairs": pairs, "works": works}
p = pathlib.Path(__file__).resolve().parent.parent / "data" / "sample.json"
p.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False).replace("\ufffd", ""))
print("works", len(works), "bytes", p.stat().st_size)
