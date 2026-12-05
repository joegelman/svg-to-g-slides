"""Blog post: Apps Script for GTM, part 1. Deck embed, share and copy links, cheat sheet download.

Content comes from tools/gtm_appscript.py (also used by gtm_deck.py and gtm_cheatsheet.py).
"""
import gtm_appscript as G
from blog_workspace import post, POSTS, TM, S_PROOF, S_LOC, S_AUDIT, S_STUDIO, P1, S_GTM2

DECK_ID = "1MW2JGarOCNQnrnOQB96S4jwry3sLnud6JhM42LrvjK0"
DECK = f"https://docs.google.com/presentation/d/{DECK_ID}"
EMBED = f"{DECK}/embed?start=false&loop=false&delayms=5000"
CHEAT = "/static/blog/files/apps-script-for-gtm-part-1-cheat-sheet.pdf"

SHARE_JS = """<script>
(function(){var b=document.getElementById('sharedeck');if(!b)return;
b.addEventListener('click',function(){var u=b.getAttribute('data-url'),t=b.getAttribute('data-title');
if(navigator.share){navigator.share({title:t,url:u}).catch(function(){});return;}
var done=function(){var o=b.textContent;b.textContent='Link copied';setTimeout(function(){b.textContent=o},1800)};
if(navigator.clipboard){navigator.clipboard.writeText(u).then(done)}else{prompt('Copy this link',u)}});})();
</script>"""

ICON_SHARE = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg>'
ICON_DL = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 3v12M7 10l5 5 5-5M5 21h14"/></svg>'

c = G.code_html

BODY = f"""
<p>From the outside, launch work looks like strategy. From the inside, a lot of it is the same few moves on repeat: copy a deck, change the company name, paste a line from a sheet, draft the same email twenty times. None of that needs a developer. It needs a few short scripts.</p>
<p><i>Apps Script</i> is JavaScript that runs inside Google Workspace. It&rsquo;s already in your account and needs no server. This first part covers five scripts a product marketer can run this week. The deck below walks through them, the post has the code to copy, and the cheat sheet fits all of it on two pages.</p>

<div class="deckembed"><div class="fr"><iframe src="{EMBED}" title="Apps Script for GTM, part 1: slides" allowfullscreen loading="lazy"></iframe></div></div>
<div class="deckacts">
<a class="pri" href="{CHEAT}" download>{ICON_DL}Download the cheat sheet (PDF)</a>
<button id="sharedeck" type="button" data-url="{DECK}/edit?usp=sharing" data-title="Apps Script for GTM, part 1">{ICON_SHARE}Share the deck</button>
<a href="{DECK}/copy">Make a copy</a>
<a href="{DECK}/present">Present full screen</a>
</div>

<h2 id="where">Where scripts live</h2>
<p>Open any Google Sheet and choose <b>Extensions &rsaquo; Apps Script</b>. That opens a script <i>bound</i> to the sheet, which means it can add menus to that sheet and react when someone edits it. Standalone scripts live at script.google.com instead, and they suit jobs that span many files. Everything in this post is bound to a sheet.</p>

<h2 id="risks">Three ways a script can hurt you</h2>
<p>A script does exactly what it says, as many times as there are rows. That&rsquo;s the whole point, and it&rsquo;s also the risk. In practice it goes wrong in three ways:</p>
<ul>
<li>It sends when you meant to draft, and twenty customers get an email with <code>{{{{Company}}}}</code> still in it.</li>
<li>It overwrites when you meant to copy, and the template now says &ldquo;Acme&rdquo; on every slide.</li>
<li>It runs with your access. Anything you can open, it can change, for anyone who runs it as you.</li>
</ul>
<p>Each script below is built to avoid one of these, and the <a href="#safety">last section</a> comes back to them.</p>

<h2 id="menu">A GTM menu first</h2>
<p>Start with a menu, so the other scripts have somewhere to live that isn&rsquo;t the editor:</p>
{c("menu")}
<ol class="steps">
<li>Paste the code and click <b>Save</b>.</li>
<li>Pick a function in the toolbar dropdown and click <b>Run</b>.</li>
<li>The first run asks for permission. Read what it asks for, then allow.</li>
<li>Reload the sheet. The <b>GTM</b> menu appears next to Help.</li>
</ol>

<h2 id="fits">1. A formula that checks copy length</h2>
<p>A function marked <code>@customfunction</code> works in a cell like any built-in formula. This one compares a line with its character budget, so an overflow shows up in the sheet before it ever reaches a slide. It&rsquo;s the check behind <a href="{S_LOC}">localizing a one-pager without breaking the layout</a>.</p>
{c("fits")}
<p>In a cell, that&rsquo;s <code>=FITS(D2, E2)</code>. Google&rsquo;s <a href="{G.CUSTOM_FN}">custom functions guide</a> covers what custom functions can and can&rsquo;t do.</p>

<h2 id="decks">2. One deck per account</h2>
<p>This is the script that saves the most hours. Put tokens like <code>{{{{Company}}}}</code>, <code>{{{{Pain}}}}</code> and <code>{{{{Champion}}}}</code> on your template slides, and give the Accounts tab column headers that match. One run then copies the template for every row and fills in the tokens.</p>
{c("decks")}
<p>Note that it copies first and edits the copy, which is the guard against the second risk. Logos and icons on the template should be vectors, so every copy stays sharp. Here&rsquo;s <a href="/guides/svg-logos-icons-google-slides">how to add a logo to Google Slides as an editable shape</a>.</p>

<h2 id="drafts">3. Follow-ups as drafts</h2>
<p>Rows marked Ready on a Follow-ups tab become Gmail drafts. Nothing is sent: a person reads every draft and clicks Send, which is the guard against the first risk.</p>
{c("drafts")}

<h2 id="weekly">4. A Monday digest</h2>
<p>A <i>time-driven trigger</i> runs a function on a schedule, even with the sheet closed. Run <code>installWeekly</code> once to set it up. From then on, the digest checks the Days left column of a <a href="{S_PROOF}">proof library</a> and emails you whatever expires within 30 days.</p>
{c("weekly")}
<p>Google&rsquo;s <a href="{G.TRIGGERS}">triggers guide</a> lists every kind of trigger.</p>

<h2 id="stamp">5. A stamp on every messaging change</h2>
<p><code>onEdit</code> is a <i>simple trigger</i>: name a function that, and it runs on every edit, with no setup. This one writes the time into column I whenever a row on the Messages tab changes.</p>
{c("stamp")}

<h2 id="debug">Test small</h2>
<p>Before any of these touch real files, run them against something small:</p>
{c("debug")}
<p>Run the test function from the editor. <code>console.log</code> output shows in the execution log, and <b>View &rsaquo; Executions</b> lists every run.</p>

<h2 id="safety">The three risks, handled</h2>
<p>Back to the three ways a script can hurt you. Sending instead of drafting can&rsquo;t happen with <code>draftFollowUps()</code>, because it only creates drafts, and a person reads each one and clicks Send. Overwriting instead of copying can&rsquo;t happen with <code>buildDecks()</code> either: it copies the template first and fills in the copy, so the template is never edited.</p>
<p>The third risk, running with your access, is the one code can&rsquo;t remove. A script runs as whoever runs it, so read the permission screen, which lists exactly what the script can touch.</p>
<p>Test on copies of real files. Quotas also apply: one run stops at 6 minutes, and email has daily limits. Google&rsquo;s <a href="{G.QUOTAS}">quotas page</a> has the numbers.</p>

<div class="cheat"><a href="{CHEAT}" download><img src="/static/blog/img/cheat-appscript-1.png" width="816" height="1056" alt="Page 1 of the Apps Script for GTM cheat sheet" loading="lazy"></a>
<div><p><b>The cheat sheet.</b> Two pages: where scripts live, how to run them, all five superpowers with code, and the safety checklist. Print it, or keep it next to the editor.</p>
<div class="deckacts" style="margin:0"><a class="pri" href="{CHEAT}" download>{ICON_DL}Download the PDF</a></div></div></div>

<div class="tease"><h2 id="part2">Part 2: talk to everything else</h2>
<p>Part 1 stays inside your Google account. Part 2 reaches out of it, in four directions:</p>
<ul>
<li><b>UrlFetchApp</b> to pull CRM and product data into Sheets.</li>
<li>Launch updates posted to a Google Chat space.</li>
<li>Gemini, called from a script, drafting copy to a character budget.</li>
<li>A tiny internal web app with <code>doGet()</code>.</li>
</ul>
<p><i>Update, Nov 2026:</i> <a href="{S_GTM2}">part 2 is out</a>, with all four.</p></div>

<h2 id="status">What we have tested</h2>
<p>We&rsquo;ve checked that <code>FITS()</code> returns OK and Over by 9 for the two test lines above, running it in JavaScript outside Apps Script, and that every snippet passes a JavaScript syntax check.</p>
<p>We haven&rsquo;t yet run the menu, deck, draft, trigger and onEdit scripts in Apps Script ourselves. They&rsquo;re written against Google&rsquo;s <a href="{G.REF}">Apps Script reference</a>, so run them on copies first.</p>
<p>More builds on the same sheet: <a href="{P1}">update collateral from one messaging sheet</a>, <a href="{S_STUDIO}">Workspace Studio flows on shared files</a>, and <a href="{S_AUDIT}">diffing Gemini&rsquo;s deck edits</a>.</p>

<h2 id="rules">Rules of thumb</h2>
<p>A script repeats whatever you tell it, so make the safe version the only version:</p>
<ul>
<li><b>Draft, never send.</b> A person clicks Send on anything that leaves the company.</li>
<li><b>Copy, never overwrite.</b> Templates and source files stay untouched.</li>
<li><b>Test on copies.</b> Real files get a script only after it has run cleanly on a copy.</li>
</ul>
{SHARE_JS}
""" + TM.replace("Google Workspace are", "Google Workspace and Apps Script are")

post(
    slug="apps-script-for-gtm-part-1",
    product="appsscript",
    date="2026-11-10", date_h="Nov 10, 2026", order=3,
    kicker="Apps Script for GTM, part 1",
    title="Google Apps Script for GTM: 5 Scripts Product Marketers Can Run This Week (Part 1)",
    h1="Launch work is the same five chores on repeat. Script them.",
    dek="Five short scripts turn a sheet into a launch control panel: a copy-length formula, one deck per account, follow-up drafts, a Monday digest and a change log. Slides, code and a cheat sheet included.",
    desc="A practical Google Apps Script guide for product marketing and GTM teams: custom menus, a copy-length formula, personalised decks from a template, Gmail drafts from a sheet, time triggers and onEdit. Embedded slides, copyable code and a two-page cheat sheet.",
    hero=("hero-appscript-1", "Apps Script code that builds one Google Slides deck per account from a template"),
    og="og-appscript-1.png",
    tldr=[
        "Most repeated launch chores need a short script, not a developer. Apps Script is JavaScript that already runs inside Workspace: open a sheet, then choose <b>Extensions &rsaquo; Apps Script</b>.",
        "The five scripts are <code>FITS()</code> for copy length, <code>buildDecks()</code>, <code>draftFollowUps()</code>, a Monday trigger and an <code>onEdit</code> change stamp.",
        "A script can hurt you in three ways: it sends, it overwrites, or it runs with your access. Each script here is built against one of them.",
        "The slides are embedded below, with a two-page cheat sheet. Part 2 connects scripts to outside APIs.",
    ],
    body=BODY,
    sources=[("Apps Script reference (Google for Developers)", G.REF),
             ("Custom functions in Google Sheets (Apps Script guide)", G.CUSTOM_FN),
             ("Triggers (Apps Script guide)", G.TRIGGERS),
             ("Quotas for Google services (Apps Script guide)", G.QUOTAS)],
    related=["customer-proof-points-expiry-google-sheets", "localize-one-pager-google-slides", "google-slides-collateral-messaging-sheet-gemini"],
)
