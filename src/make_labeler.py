"""Build eval/label_reviews.html, a page for labelling the held-out sample by hand."""
import json

from config import EVAL, TAXONOMY
from sample import draw

PAGE = """<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Label reviews</title><style>
body{font:16px/1.5 system-ui,sans-serif;max-width:720px;margin:2rem auto;padding:0 1rem;color:#191919;background:#fff}
.review{border:1px solid #ccc;border-radius:8px;padding:1rem;min-height:9rem}h2{margin:0 0 .5rem;font-size:1.1rem}
label{display:block;padding:.4rem .5rem;border-radius:6px;cursor:pointer}label:hover{background:#f1f1f1}
small{color:#595959}button{font:inherit;padding:.5rem 1rem;margin:1rem .5rem 0 0;cursor:pointer}
</style><h1>Label reviews</h1>
<p>Tick every complaint about this product. Leave all boxes empty if there is none, then press Next.
Label from the text alone, before you look at any tagger's answers. Press 1 to 9 to tick and Enter for Next.</p>
<p id="progress" aria-live="polite"></p><div class="review"><h2 id="head"></h2><div id="body"></div></div>
<div id="tags"></div><button id="prev">Back</button><button id="next">Next</button><button id="save">Download human_labels.csv</button>
<script>
const reviews=__REVIEWS__,taxonomy=__TAXONOMY__,KEY="review-labels-heldout-v1";
let labels={},at=0;try{labels=JSON.parse(localStorage.getItem(KEY))||{}}catch(e){}
at=reviews.findIndex(r=>!(r.id in labels));if(at<0)at=0;
const $=id=>document.getElementById(id),names=Object.keys(taxonomy);
names.forEach((t,i)=>{const l=document.createElement("label"),c=document.createElement("input"),s=document.createElement("small");
c.type="checkbox";c.id="t_"+t;s.textContent=" "+taxonomy[t];l.append(c," "+(i+1)+". "+t,s);$("tags").append(l)});
function show(){const r=reviews[at];$("head").textContent=r.stars+" of 5 stars. "+r.head;$("body").textContent=r.body;
names.forEach(t=>$("t_"+t).checked=(labels[r.id]||[]).includes(t));
$("progress").textContent="Review "+(at+1)+" of "+reviews.length+", "+Object.keys(labels).length+" labelled"}
function keep(){labels[reviews[at].id]=names.filter(t=>$("t_"+t).checked);try{localStorage.setItem(KEY,JSON.stringify(labels))}catch(e){}}
function next(){keep();if(at<reviews.length-1)at++;show()}
$("next").onclick=next;$("prev").onclick=()=>{if(at)at--;show()};
document.onkeydown=e=>{if(e.key>="1"&&e.key<="9"){const c=$("t_"+names[e.key-1]);c.checked=!c.checked}
else if(e.key==="Enter"&&e.target.tagName!=="BUTTON")next()};
$("save").onclick=()=>{const csv="review_id,tags\\n"+reviews.filter(r=>r.id in labels).map(r=>r.id+","+labels[r.id].join(";")).join("\\n")+"\\n";
const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([csv],{type:"text/csv"}));a.download="human_labels.csv";a.click()};
show();
</script></html>"""


def main():
    reviews = [{"id": r.review_id, "stars": int(r.star_rating), "head": r.headline, "body": r.body}
               for r in draw().itertuples()]
    safe = json.dumps(reviews).replace("<", "\\u003c")
    page = PAGE.replace("__REVIEWS__", safe).replace("__TAXONOMY__", json.dumps(TAXONOMY))
    (EVAL / "label_reviews.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
