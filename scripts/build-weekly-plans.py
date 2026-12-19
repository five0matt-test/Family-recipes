"""Build the shopping plan picker from published meal-plan links; stdlib only."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parent.parent
recipes_by_href={r["href"]: r for r in json.loads((root/"assets/shopping-recipes.json").read_text())}
plans=[]
for date,body in re.findall(r'<article class="plan-card" data-start-date="([^"]+)">(.*?)</article>',(root/'plans/index.html').read_text(),re.S):
    title=re.sub('<[^>]+>','',re.search(r'<summary>(.*?)</summary>',body,re.S)[1])
    selected=[]
    for anchor in re.findall(r'<a\b[^>]*>',body):
        if re.search(r'\bdata-shopping-optional="true"',anchor):continue
        href_match=re.search(r'\bhref="([^"]+)"',anchor)
        if not href_match:continue
        href=href_match[1]
        amount_match=re.search(r'\bdata-shopping-amount="([1-9][0-9]*)"',anchor)
        amount=amount_match[1] if amount_match else None
        recipe=recipes_by_href.get(href)
        if recipe and not any(x['id']==recipe['id'] for x in selected):
            selected.append({'id':recipe['id'],'amount':int(amount) if amount else recipe['baseAmount']})
    plans.append({'id':date,'title':title,'selected':selected})
(root/'assets/weekly-plans.json').write_text(json.dumps(sorted(plans,key=lambda p:p['id'],reverse=True),ensure_ascii=False,indent=2)+'\n')
print(f'{len(plans)} weekly plans generated')
