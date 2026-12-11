"""Static, bilingual directory generated solely from the validated locality pack."""
from pathlib import Path
from ast import literal_eval
import re
from html import escape
from xml.etree.ElementTree import Element, SubElement, tostring
from locality_pack import load_pack

ROOT=Path(__file__).resolve().parent
ORIGIN="https://janata.urjaos.com"
GROUPS=("family","identity","property","health","business","education","environment","support")
CSS="""*{box-sizing:border-box}body{margin:0;background:#faf8f3;color:#172b3a;font:1rem/1.7 Inter,'Noto Sans Devanagari',system-ui,sans-serif}header,main,footer{max-width:1080px;margin:auto;padding:1.25rem}header{border-bottom:1px solid #cbd5d4}a{color:#006b60;overflow-wrap:anywhere}a:focus-visible{outline:3px solid #975400;outline-offset:4px}h1{font-size:clamp(1.65rem,4vw,2.5rem);line-height:1.3}h2{font-size:1.3rem}h3{margin:.5rem 0}p{margin:.5rem 0}.brand{font-weight:750;font-size:1.3rem;color:#172b3a;text-decoration:none}.sub{color:#52636b}.notice{border-left:4px solid #975400;background:#fff3dc;padding:1rem;margin:1.25rem 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,18rem),1fr));gap:1rem}.card{background:white;border:1px solid #cbd5d4;border-radius:12px;padding:1rem;min-width:0}.button{display:inline-block;background:#006b60;color:white;padding:.6rem .9rem;border-radius:8px;margin:.4rem .4rem .4rem 0;text-decoration:none;font-weight:600}.links{display:flex;flex-wrap:wrap;gap:1rem}footer{border-top:1px solid #cbd5d4}.tag{font-size:.85rem;color:#52636b}.skip{position:absolute;left:-10000px}.skip:focus{left:1rem;top:1rem;background:white;padding:.5rem}ul{padding-inline-start:1.4rem}"""
WARN='<aside class="notice"><strong>स्वतन्त्र सार्वजनिक परीक्षण · आधिकारिक सरकारी वेबसाइट होइन</strong><p>सेवाको हालको उपलब्धता, कागजात, शुल्क र प्रक्रिया सम्बन्धित कार्यालयबाट पुष्टि गर्नुहोस्। यो पूर्ण नागरिक बडापत्र होइन।</p><p lang="en">Independent public preview, not a government website. Confirm current availability, requirements, charges and procedures with the authority. This is not a complete citizen charter.</p></aside>'
def e(x):return escape(str(x),quote=True)
def link(url,label):return '<a href="'+e(url)+'">'+e(label)+'</a>'
def app(route,label):return '<a class="button" href="/#'+e(route)+'">'+e(label)+'</a>'
def bilingual(ne,en):return e(ne)+' <span lang="en">'+e(en)+'</span>'
def page(title,description,path,body,noindex=False):
    robots='<meta name="robots" content="noindex">' if noindex else '<link rel="canonical" href="'+e(ORIGIN+path)+'">'
    return '<!doctype html><html lang="ne"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'self\'; base-uri \'none\'; form-action \'none\'"><title>'+e(title)+'</title><meta name="description" content="'+e(description)+'">'+robots+'<link rel="stylesheet" href="/directory.css"></head><body><a class="skip" href="#main">मुख्य सामग्री / Skip to content</a><header><a class="brand" href="/">JanataOS · जनताको डिजिटल साथी</a><nav class="links" aria-label="मुख्य नेभिगेसन">'+link("/kirtipur/","कीर्तिपुर / Kirtipur")+link("/kirtipur/wards/","वडा सम्पर्क / Wards")+link("/#kirtipur","सेवा एप / Service app")+'</nav></header><main id="main">'+body+'</main><footer>नागरिकका लागि निःशुल्क · Free for citizens<br>Independent initiative · Founder: Sangam Baral</footer></body></html>'
def existing_place_data():
    """Read only literal arrays from the canonical app source; never execute JS."""
    source=(ROOT/"index.html").read_text(encoding="utf-8")
    def array(name,count):
        match=re.findall(r"^const "+re.escape(name)+r"=(\[[\s\S]*?^\]);",source,re.M)
        assert len(match)==1,name
        rows=literal_eval(match[0])
        assert isinstance(rows,list) and len(rows)==count and all(isinstance(r,list) and len(r)>=3 and all(isinstance(x,(str,int)) for x in r) for r in rows),name
        return rows
    def url(name):
        match=re.findall(r"^const "+re.escape(name)+r"='(https://[^']+)';",source,re.M)
        assert len(match)==1,name
        return match[0]
    return array("ktSchools",12),array("ktHealthFacilities",12),array("ktHeritage",6),url("ktSchoolsSource"),url("ktHealthSource")

def build_directory(dest):
    pack=load_pack(ROOT/"localities"/"np-kirtipur.json")
    groups=pack["groups"]; assert tuple(g[0] for g in groups)==GROUPS
    records=pack["guides"]+pack["pending"]
    schools,health,heritage,school_source,health_source=existing_place_data()
    urls=["/"]; files=set()
    def put(name,content):
        path=dest/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content,encoding="utf-8");files.add(name)
    def emit(path,title,desc,body):
        urls.append(path);put(path.lstrip("/")+"index.html",page(title,desc,path,body))
    put("directory.css",CSS)
    overview='<h1>कीर्तिपुर नागरिक सेवा <span lang="en">Kirtipur citizen services</span></h1><p>वडा कार्यालय जानुअघि आफ्नो काम, सम्बन्धित स्रोत र तयारी सूची खोज्नुहोस्।</p><p lang="en">Find the relevant service, official source and preparation checklist before visiting a Kirtipur office.</p>'+WARN+app("kirtipur","सेवा खोज्नुहोस् / Search services")+app("kirtipur:visit","योजना बनाउनुहोस् / Plan a visit")+'<h2>सेवाका विषय / Service topics</h2><div class="grid">'
    for ident,ne,en in groups:
        count=sum(r["category"]==ident for r in records)
        overview+='<section class="card"><h3>'+link("/kirtipur/"+ident+"/",ne+" / "+en)+'</h3><p>'+str(count)+' सेवा विषय / service entries</p></section>'
    overview+='</div><h2>स्थान र दिशा / Places and directions</h2><div class="links">'+link("/kirtipur/map/","नक्सा / Citizen map")+link("/kirtipur/schools/","विद्यालय / Schools")+link("/kirtipur/health-directory/","स्वास्थ्य संस्था / Health facilities")+link("/kirtipur/heritage/","सम्पदा / Heritage")+"</div>"+'<h2>अन्य सहायता / More help</h2><div class="links">'+link("/kirtipur/wards/","वडा सम्पर्क / Ward directory")+link("/#kirtipur:forms","फाराम / Forms")+link("/#kirtipur:fee-help","शुल्क / Published fee reference")+link("/#kirtipur:evidence","स्रोत जाँच / Evidence register")+'</div><p>'+link("https://www.kirtipurmun.gov.np/services?lang=ne&type=citizen-charter","नगरपालिकाको आधिकारिक सेवा सूची / Official service directory")+'</p>'
    emit("/kirtipur/","कीर्तिपुर नागरिक सेवा | Kirtipur Municipality service guide — JanataOS","कीर्तिपुरका सेवा विषय, वडा सम्पर्क र आधिकारिक स्रोत। Independent Kirtipur service guide and preparation tools.",overview)
    for ident,ne,en in groups:
        body='<p>'+link("/kirtipur/","← सबै सेवा / All services")+'</p><h1>'+bilingual(ne,en)+'</h1><p>कीर्तिपुर सेवा निर्देशिका / Kirtipur service directory</p>'+WARN+'<div class="grid">'
        for r in records:
            if r["category"]!=ident:continue
            historical=r["evidence"] in ("historical_municipal","historical_listing")
            pending="office" not in r
            status="विवरण बाँकी / Details pending" if pending else ("पुरानो स्रोत / Historical source" if historical else "प्रारम्भिक मार्गदर्शन / Draft guide")
            body+='<article class="card" id="'+e(r["id"])+'"><h2>'+bilingual(r["ne"],r["en"])+'</h2><p class="tag">'+status+'</p>'
            if not pending:
                body+='<h3>कहाँ जाने? / Where to start?</h3><p>'+e(r["office"][0])+'</p><p lang="en">'+e(r["office"][1])+'</p>'
            else:body+='<p>'+e(r["descNe"])+'</p><p lang="en">'+e(r["descEn"])+'</p>'
            if not pending:body+='<p>'+link("/kirtipur/service/"+r["id"][3:]+"/","पूरा मार्गदर्शन / Full guide")+'</p>'
            body+=app(r["dest"],"तयारी र विवरण / Preparation and details")+'<p>'+link(r["url"],"मूल आधिकारिक स्रोत / Original official source")+'</p></article>'
        body+='</div>'
        emit("/kirtipur/"+ident+"/",ne+" | Kirtipur "+en+" — JanataOS","कीर्तिपुर: "+ne+". "+en+" in Kirtipur: draft guides and official source referrals.",body)
    for r in pack["guides"]:
        category=next(group for group in groups if group[0]==r["category"])
        path="/kirtipur/service/"+r["id"][3:]+"/"
        body='<p>'+link("/kirtipur/"+category[0]+"/","← "+category[1]+" / "+category[2])+'</p><h1>'+bilingual(r["ne"],r["en"])+'</h1><p>कीर्तिपुर सेवा मार्गदर्शन / Kirtipur service guide</p>'+WARN
        body+='<p class="tag">'+("पुरानो स्रोत / Historical source" if r["evidence"]=="historical_municipal" else "प्रारम्भिक मार्गदर्शन / Draft guide")+'</p>'
        def pair_block(ne,en,pair):
            return '<section class="card"><h2>'+bilingual(ne,en)+'</h2><p>'+e(pair[0])+'</p><p lang="en">'+e(pair[1])+'</p></section>'
        body+=app(r["dest"],"अन्तरक्रियात्मक तयारी सूची / Open interactive checklist")
        body+='<div class="grid">'+pair_block("कहाँ जाने?","Where to start?",r["office"])+pair_block("को जाने?","Who should go?",r["who"])+'</div>'
        body+='<section class="card"><h2>तयारीका कागजात / Preparation documents</h2><p>प्रकाशित मार्गदर्शनबाट; हालको सूची पुष्टि गर्नुहोस्। / From published guidance; confirm current requirements.</p><ul>'+''.join('<li>'+bilingual(*item)+'</li>' for item in r["docs"])+'</ul></section>'
        body+='<div class="grid">'+pair_block("प्रकाशित शुल्क जानकारी","Published fee guidance",r["fee"])+pair_block("प्रकाशित समय जानकारी","Published time guidance",r["time"])+'</div>'
        body+=pair_block("ध्यान दिनुहोस्","Important note",r["note"])
        body+='<section class="card"><h2>मूल स्रोत र पुष्टि / Source and confirmation</h2><p>'+link(r["url"],"आधिकारिक मूल स्रोत / Original official source")+'</p><p>'+link("/kirtipur/wards/","वडा सम्पर्क / Ward contacts")+'</p>'+app("kirtipur:fee-help","प्रकाशित दर र शुल्क पुष्टि / Fee confirmation")+app(r["dest"],"तयारी सूची / Checklist")+'</section>'
        emit(path,r["ne"]+" | "+r["en"]+" in Kirtipur — JanataOS",r["ne"]+" — कीर्तिपुरमा तयारी र मूल स्रोत। "+r["en"]+" in Kirtipur: draft preparation guide; confirm current requirements.",body)
    wards='<h1>कीर्तिपुर वडा कार्यालय सम्पर्क <span lang="en">Kirtipur ward office contacts</span></h1>'+WARN+'<p>प्रकाशित सम्पर्क मात्र। टोलको नाम वडा सीमा प्रमाण होइन। / Published contact details only. Place labels are not ward boundaries.</p><div class="grid">'
    for n,email,source,ne,en in pack["wards"]:
        wards+='<article class="card"><h2>वडा '+str(n)+' / Ward '+str(n)+'</h2><p>'+link("mailto:"+email,email)+'</p><p>'+ (bilingual(ne,en) if ne and en else "ठेगाना पुष्टि बाँकी / Address unconfirmed")+'</p>'+link(source,"आधिकारिक स्रोत / Official source")+'</article>'
    wards+='</div><h2>नगरपालिका / Municipality</h2><p>'+link("tel:+97714331110","01-4331110")+" · "+link("tel:+97714331381","01-4331381")+'</p><p>'+link("mailto:info@kirtipurmun.gov.np","info@kirtipurmun.gov.np")+'</p><p>'+link("https://www.kirtipurmun.gov.np/contact?lang=en","आधिकारिक सम्पर्क / Official contact")+'</p>'
    emit("/kirtipur/wards/","कीर्तिपुर वडा सम्पर्क | Kirtipur ward office contacts — JanataOS","कीर्तिपुरका १० वडाका प्रकाशित सम्पर्क र आधिकारिक स्रोत। Published contacts for ten wards.",wards)
    places='<h1>कीर्तिपुर नक्सा र दिशा <span lang="en">Kirtipur citizen map and directions</span></h1>'+WARN+'<p>सार्वजनिक स्रोतका स्थान बिन्दु मात्र; कार्यालयले पुष्टि गरेको प्रवेशद्वार होइन। स्थान नखुलेका संस्थाको नामबाट खोज्नुहोस्।</p><p lang="en">Public-source coordinate candidates, not surveyed entrances. Other locations are searchable by name. Confirm destinations before travelling. Not an emergency map.</p>'+app("kirtipur:map","अन्तरक्रियात्मक नक्सा / Open interactive map")+'<div class="grid">'
    for slug,ne,en,count in [("wards","नगरपालिका र वडा","Municipality and ward offices",11),("schools","सामुदायिक विद्यालय","Community schools",len(schools)),("health-directory","स्वास्थ्य संस्था","Health facilities",len(health)),("heritage","सम्पदा","Heritage",len(heritage))]:
        places+='<section class="card"><h2>'+link("/kirtipur/"+slug+"/",ne+" / "+en)+'</h2><p>'+str(count)+' स्थान / listed places</p></section>'
    places+='</div><p>सडक नक्सा इन्टरनेटमा मात्र। / Street tiles require internet and explicit activation.</p><p>'+link("https://www.openstreetmap.org/copyright","© OpenStreetMap contributors")+'</p>'
    emit("/kirtipur/map/","कीर्तिपुर नक्सा | Kirtipur citizen map and directions — JanataOS","Find Kirtipur public offices, schools, health facilities and heritage places; confirm locations before travel.",places)
    for slug,ne,en,rows,source,caution in [
        ("schools","सामुदायिक विद्यालय","Kirtipur community schools",schools,school_source,"पुरानो सूचीको पहिलो पृष्ठका १२ विद्यालय मात्र। / Twelve schools from the first page of the historical inventory only. Confirm current grades, wards and admissions."),
        ("health-directory","स्वास्थ्य संस्था","Kirtipur health facilities",health,health_source,"प्रकाशित संस्थाका नाम मात्र। / Published names only; not an emergency, nearest-facility or treatment availability directory. Seek immediate local emergency assistance in an emergency."),
        ("heritage","सम्पदा र संस्कृति","Kirtipur heritage and culture",heritage,"https://kirtipurmun.gov.np/about/heritage-sites?lang=en","खुल्ने समय, शुल्क र पहुँच पुष्टि बाँकी। / Opening hours, access and fees unconfirmed. Respect local traditions.")]:
        body='<h1>'+bilingual(ne,en)+'</h1>'+WARN+'<p>'+e(caution)+'</p><p>'+link(source,"मूल नगरपालिका स्रोत / Original municipal source")+'</p>'+app("kirtipur:"+slug,"खोज र विवरण / Open interactive directory")+app("kirtipur:map","नक्सा र दिशा / Map and directions")+'<div class="grid">'
        for row in rows:
            body+='<article class="card"><h2>'+bilingual(row[0],row[1])+'</h2>'
            if slug=="schools":body+='<p>प्रकाशित वडा / Listed ward: '+e(row[2])+' · प्रकाशित कक्षा / Listed grades: '+e(row[3])+'</p>'
            elif slug=="heritage":body+='<p>'+link("https://kirtipurmun.gov.np/heritage/"+row[2]+"/index.html","मूल विवरण / Official description")+'</p>'
            body+='<p class="tag">हाल पुष्टि बाँकी / Current status unconfirmed</p></article>'
        body+='</div>'
        emit("/kirtipur/"+slug+"/",ne+" | "+en+" — JanataOS",en+" from published municipal sources; current information requires confirmation.",body)
    root=Element("urlset",xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in urls:SubElement(SubElement(root,"url"),"loc").text=ORIGIN+path
    put("sitemap.xml",tostring(root,encoding="unicode"))
    put("robots.txt","User-agent: *\nAllow: /\nSitemap: "+ORIGIN+"/sitemap.xml\n")
    put("404.html",page("पृष्ठ भेटिएन | Page not found — JanataOS","Page not found.","/404.html","<h1>पृष्ठ भेटिएन / Page not found</h1><p>"+link("/kirtipur/","कीर्तिपुर सेवा / Kirtipur services")+"</p>",True))
    assert len(urls)==56 and len(records)==44
    print("PASS: 56 canonical URLs, including 41 substantive draft service pages, 44 service references; no generated current-rule claims")
    return files
