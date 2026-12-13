# Run through build.py (exec), like build_en.py: uses head(), foot(), write(), esc(), BASE.
# The feedback page every Dunong site links to (the "May mali o suggestion?" line in the Dunong strip).
#   FEEDBACK_FORM: the Google Form's link. Leave empty to hide the form button.
FEEDBACK_FB = "https://www.facebook.com/profile.php?id=61597358663423"
FEEDBACK_EMAIL = "dunong.org@gmail.com"
FEEDBACK_FORM = ""

FB_CSS = """<style>
.fbk{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));margin:18px 0 26px}
.fbk a{display:block;background:var(--card);border:1px solid var(--line);border-left:5px solid var(--c);border-radius:14px;padding:16px 18px;text-decoration:none;color:inherit}
.fbk a:hover{background:var(--tint)}.fbk b{display:block;font-size:19px;margin-bottom:4px}.fbk span{color:var(--soft);font-size:15px}
.fpage{display:none;background:var(--tint);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:16px 0;font-size:15px;word-break:break-all}
.fpage.on{display:block}.fpage button{margin-left:8px;font:inherit;font-size:14px;padding:3px 10px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:inherit;cursor:pointer}
</style>"""

# Reads ?page=… (sent by the link on every Dunong page), shows it, and puts it in the email.
FB_JS = """<script>(function(){var q=new URLSearchParams(location.search),p=q.get('page')||'';
if(p&&!/^https:\\/\\/([a-z]+\\.)?dunong\\.org\\//.test(p))p='';
var box=document.getElementById('fpage');if(p&&box){box.classList.add('on');document.getElementById('fpage-u').textContent=p;
document.getElementById('fpage-c').onclick=function(){try{navigator.clipboard.writeText(p);this.textContent=this.dataset.ok}catch(e){}}}
var m=document.getElementById('fmail');if(m){var s=m.dataset.subj,b=m.dataset.body.replace('{page}',p||'');
m.href='mailto:%s?subject='+encodeURIComponent(s)+'&body='+encodeURIComponent(b)}
var f=document.getElementById('fform');if(f&&p&&f.dataset.prefill){f.href=f.dataset.prefill.replace('{page}',encodeURIComponent(p))}
})()</script>""".replace('%s', FEEDBACK_EMAIL)

def feedback_page(lang):
    en = lang == "en"
    path, alt = ("/en/feedback/", "/feedback/") if en else ("/feedback/", "/en/feedback/")
    T = (lambda e, t: e) if en else (lambda e, t: t)
    form = ""
    if FEEDBACK_FORM:
        form = (f'<a id="fform" href="{esc(FEEDBACK_FORM)}" target="_blank" rel="noopener" style="--c:#40e0d0">'
                f'<b>📝 {T("Fill in the short form", "Sagutan ang maikling form")}</b>'
                f'<span>{T("About a minute. Best for reporting a mistake.", "Mga isang minuto lang. Pinakamainam sa pag-report ng mali.")}</span></a>')
    subj = T("Dunong feedback", "Dunong feedback")
    body = T("Page: {page}\n\nWhat is wrong, or my suggestion:\n\nThe correct information and its source (if any):\n\nName and church/school (optional):\n",
             "Page: {page}\n\nAno ang mali, o ang suggestion ko:\n\nAng tamang impormasyon at source nito (kung mayroon):\n\nPangalan at church/school (optional):\n")
    title = T("Report a Mistake or Send a Suggestion | Dunong", "Mag-report ng Mali o Magbigay ng Suggestion | Dunong")
    desc = T("Found a mistake on a Dunong site, or have an idea? Tell us by form, email or Facebook. We read every message and fix mistakes quickly.",
             "May nakitang mali sa isang Dunong site, o may suggestion? Sabihin sa amin sa form, email o Facebook. Binabasa namin lahat at inaayos agad ang mali.")
    ld = {"@context": "https://schema.org", "@type": "ContactPage", "name": title, "url": BASE + path,
          "mainEntity": {"@type": "Organization", "name": "Dunong", "url": BASE + "/", "email": FEEDBACK_EMAIL,
                         "sameAs": [FEEDBACK_FB]}}
    return head(title, desc, path, [ld], lang=lang, alt=alt) + FB_CSS + f'''<section class="pghero"><div class="in"><p class="crumb"><a href="{T("/en/", "/")}">Dunong</a> › {T("Feedback", "Feedback")}</p>
<h1>{T("Found a mistake or have a suggestion? Tell us", "May mali o suggestion? Sabihin sa amin")}</h1><p>{T("Your message helps us keep every Dunong site correct and useful for every Filipino.", "Malaking tulong ang mensahe mo para manatiling tama at kapaki-pakinabang ang bawat Dunong site para sa bawat Pilipino.")}</p></div></section>
<main><div class="wrap"><article>
<div class="fpage" id="fpage">{T("The page you came from", "Ang page na pinanggalingan mo")}: <span id="fpage-u"></span><button type="button" id="fpage-c" data-ok="{T("Copied", "Na-copy na")}">{T("Copy", "Kopyahin")}</button></div>
<h2>{T("Choose how to send it", "Pumili kung paano ipapadala")}</h2>
<div class="fbk">{form}
<a id="fmail" href="mailto:{FEEDBACK_EMAIL}" data-subj="{esc(subj)}" data-body="{esc(body)}" style="--c:#ffb733"><b>✉️ Email</b><span>{FEEDBACK_EMAIL}<br>{T("The page you came from is already filled in.", "Nakalagay na ang page na pinanggalingan mo.")}</span></a>
<a href="{FEEDBACK_FB}" target="_blank" rel="noopener" style="--c:#4267b2"><b>💬 Facebook</b><span>{T("Message the Dunong Facebook page. Paste the page link in your message.", "Mag-message sa Dunong Facebook page. I-paste ang link ng page sa mensahe mo.")}</span></a>
</div>
<h2>{T("What to include", "Ano ang isasama")}</h2>
<ul>
<li><b>{T("The page link", "Ang link ng page")}</b> {T("(or the name of the guide, game or tool).", "(o ang pangalan ng gabay, laro o tool).")}</li>
<li><b>{T("What is wrong", "Ano ang mali")}</b>{T(", or what you would like us to add or change.", ", o ano ang gusto mong idagdag o baguhin.")}</li>
<li><b>{T("The correct information and its source", "Ang tamang impormasyon at ang source nito")}</b>{T(", if you have one, such as an official website or announcement.", ", kung mayroon, gaya ng official website o announcement.")}</li>
<li>{T("Your name and church or school, if you want a reply. This is optional.", "Pangalan at church o school mo, kung gusto mong sagutin ka namin. Optional ito.")}</li>
</ul>
<h2>{T("What happens next", "Ano ang mangyayari")}</h2>
<ul>
<li>{T("We read every message.", "Binabasa namin ang bawat mensahe.")}</li>
<li>{T("We check mistakes against official sources and fix them as soon as we can.", "Sinusuri namin ang mali sa official sources at inaayos agad hangga't kaya.")}</li>
<li>{T("We never share your email or name.", "Hindi namin ibinabahagi ang email o pangalan mo.")}</li>
</ul>
<h2>{T("Before you send", "Bago ka magpadala")}</h2>
<ul>
<li>{T('Saw a new scam going around? Tell us too, so Dunong Bantay can warn others. If you were scammed, report it first to the authorities: see <a href="https://bantay.dunong.org/en/report">where to report a scam</a>.', 'May bagong scam na kumakalat? Sabihin din sa amin para mabalaan ng Dunong Bantay ang iba. Kung na-scam ka, i-report muna sa awtoridad: tingnan ang <a href="https://bantay.dunong.org/saan-magreport">saan magre-report ng scam</a>.')}</li>
<li>{T('For a mistake in a Balitang Panalo story, you can also use the "May mali?" link at the bottom of that story.', 'Para sa mali sa isang kuwento ng Balitang Panalo, puwede ring gamitin ang "May mali?" link sa ibaba ng kuwentong iyon.')}</li>
</ul>
</article></div></main>
''' + FB_JS + foot(lang)

write("/feedback/", feedback_page("fil"))
write("/en/feedback/", feedback_page("en"))
FEEDBACK_PATHS = ["/feedback/", "/en/feedback/"]
