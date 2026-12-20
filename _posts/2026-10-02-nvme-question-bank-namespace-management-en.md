---
layout: post
title: "NVMe Self-Study Bank · Namespaces: create, attach and delete"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/namespace-management/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/namespace-management.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/namespace-management/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">A namespace goes through creation, attachment to a controller, detachment and deletion. Different commands handle each step and the host sees different results, so the most common complaint is that something was done but cannot be seen. This volume starts from situations met at work: how to confirm support, how to fill in size when creating, how to read a failed Status, and what the host and other controllers see after attach, detach and delete. The last questions cover what survives a reset and how private and shared namespaces differ.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-157"><span class="qv-number">Q157</span>Before managing namespaces, how do you confirm support?</a></li>
<li><a href="#q-158"><span class="qv-number">Q158</span>When creating a namespace, why are size and capacity filled in separately?</a></li>
<li><a href="#q-159"><span class="qv-number">Q159</span>When creating fails, how does the Status show why?</a></li>
<li><a href="#q-160"><span class="qv-number">Q160</span>Creation succeeded, so why can the host not see the namespace?</a></li>
<li><a href="#q-161"><span class="qv-number">Q161</span>How are controllers chosen when attaching or detaching, and what if a namespace is attached twice?</a></li>
<li><a href="#q-164"><span class="qv-number">Q164</span>After a detach, why do some commands still succeed?</a></li>
<li><a href="#q-166"><span class="qv-number">Q166</span>Does a namespace have to be detached before it is deleted?</a></li>
<li><a href="#q-167"><span class="qv-number">Q167</span>A namespace changed. How do hosts on other controllers learn of it, and what if the list overflows?</a></li>
<li><a href="#q-169"><span class="qv-number">Q169</span>After a reset or power cycle, do namespaces and attachments remain?</a></li>
<li><a href="#q-170"><span class="qv-number">Q170</span>How do private and shared namespaces differ?</a></li>
</ol></nav>
<article class="qv-question" id="q-157" data-question="157" data-merged=""><h2><span class="qv-number">Q157</span>Before managing namespaces, how do you confirm support?</h2>
<h3>Answer</h3><p>Read OACS in Identify Controller. If NMS is 1, Namespace Management is supported, and such a controller must also support Namespace Attachment. Restoring the default configuration is optional and is shown by RDNCS.</p>
<h3>Why</h3><p>One way to see it: Management creates and deletes, Attachment connects and disconnects, and the two are complete only together.</p>
<h3>Easily confused</h3><p>An NMS of 0 does not rule out attach and detach. A controller with Attachment alone is allowed.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 353), §8.1.17 (p. 660), §8.1.17 (p. 660), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 365), §8.1.17 (p. 663)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-157">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-158" data-question="158" data-merged=""><h2><span class="qv-number">Q158</span>When creating a namespace, why are size and capacity filled in separately?</h2>
<h3>Answer</h3><p>NSZE is how many logical blocks the namespace has in total, and NCAP is the most that can be allocated at one time. NSZE is never below NCAP, and NCAP is never below NUSE.</p>
<h3>Why</h3><p>NCAP may be smaller than NSZE only when THINP in NSFEAT is 1, and the controller must then track NUSE. With THINP at 0, NCAP must equal NSZE.</p>
<h3>Easily confused</h3><p>Both fields count logical blocks, not bytes.</p>
<p class="qv-source">Read from: NVM Command Set 1.3 §2.1 (p. 13), <a href="/nvme/figure-reference/identify/en/#figure-n123">Figure 123</a> (p. 85), <a href="/nvme/figure-reference/maintenance/en/#figure-n134">Figure 134</a> (p. 112), §5.8 (p. 165); Base 2.4 Figure 449 (p. 448), §8.1.17 (p. 661)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-158">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-159" data-question="159" data-merged=""><h2><span class="qv-number">Q159</span>When creating fails, how does the Status show why?</h2>
<h3>Answer</h3><p>Read the Status first. Insufficient Capacity means too little space, Identifier Unavailable means the number of namespaces has hit its limit, Invalid Format means the chosen format cannot be used, and Thin Provisioning Not Supported means thin provisioning is not offered.</p>
<h3>Why</h3><p>For the capacity case, the specification adds that Command Specific Information in Error Information records how much unallocated capacity creation needs.</p>
<h3>Easily confused</h3><p>With ANA Group Identifier Invalid, retrying with 0 may succeed.</p>
<p class="qv-source">Read from: Base 2.4 Figure 449 (p. 448), Figure 449 (p. 448), §8.1.17 (p. 661), §5.2.25 (p. 446); NVM Command Set 1.3 §4.1.6.2 (p. 110)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-159">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-160" data-question="160" data-merged="162 248"><span class="qv-anchor" id="q-162"></span><h2><span class="qv-number">Q160 · Q162 · Q248</span>Creation succeeded, so why can the host not see the namespace?</h2>
<h3>Answer</h3><p>Because Create only creates the namespace and does not attach it to any controller. It then appears in the allocated list but in no controller&#x27;s active list.</p>
<h3>Why</h3><p>Send Controller Attach, read the active list again, and use the Namespace Attached Controller list to confirm which controllers have it.</p>
<h3>Easily confused</h3><p>Asking the ordinary Identify Namespace about an NSID that is not attached returns zeros, not an error.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.17 (p. 662), Figure 65–66 (p. 78–79), <a href="/nvme/figure-reference/identify/en/#figure-b336">Figure 336</a> (p. 338), §5.2.14.2.11 (p. 395); NVM Command Set 1.3 §4.1.5.1 (p. 84)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-160">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-161" data-question="161" data-merged="163"><span class="qv-anchor" id="q-163"></span><h2><span class="qv-number">Q161 · Q163</span>How are controllers chosen when attaching or detaching, and what if a namespace is attached twice?</h2>
<h3>Answer</h3><p>Name the controllers in a Controller List holding their identifiers, and let SEL choose Attach or Detach.</p>
<h3>Why</h3><p>Processing stops at the first entry that fails and the rest are not processed. Error Information records where the first failure was.</p>
<h3>Easily confused</h3><p>Attaching twice returns Namespace Already Attached, and detaching one that is not attached returns Namespace Not Attached.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.24 (p. 444), Figure 139 (p. 172), Figure 444 (p. 445), §5.2.24 (p. 445), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 378)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-161">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-164" data-question="164" data-merged="165 315"><span class="qv-anchor" id="q-165"></span><h2><span class="qv-number">Q164 · Q165 · Q315</span>After a detach, why do some commands still succeed?</h2>
<h3>Answer</h3><p>After a detach the NSID is inactive on that controller. Commands submitted earlier but not completed, and those submitted afterwards, are handled as if sent to an inactive NSID.</p>
<h3>Why</h3><p>The general rule is Invalid Field in Command, but the specification says unless otherwise specified. For example, Identify Namespace returns zeros for an inactive NSID.</p>
<h3>Easily confused</h3><p>A command that completed before the detach was, of course, successful.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.17 (p. 660), §3.2.1 (p. 78), §5.2.27 (p. 452); NVM Command Set 1.3 §4.1.5.1 (p. 84)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-164">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-166" data-question="166" data-merged=""><h2><span class="qv-number">Q166</span>Does a namespace have to be detached before it is deleted?</h2>
<h3>Answer</h3><p>The specification recommends detaching first but does not require it. Deletion removes the namespace from every controller, and it succeeds even if still attached, though the controllers holding it receive events.</p>
<h3>Why</h3><p>After deletion the NSID is unallocated in the whole NVM subsystem.</p>
<h3>Easily confused</h3><p>An NSID of the broadcast value deletes all namespaces.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.25 (p. 446), §8.1.17 (p. 662), §8.1.17 (p. 663), §8.1.17 (p. 660), §5.2.25 (p. 446)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-166">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-167" data-question="167" data-merged="168 251"><span class="qv-anchor" id="q-168"></span><h2><span class="qv-number">Q167 · Q168 · Q251</span>A namespace changed. How do hosts on other controllers learn of it, and what if the list overflows?</h2>
<h3>Answer</h3><p>The controller reports through asynchronous events. Attach, detach and attribute changes raise Attached Namespace Attribute Changed, and those plus creation and deletion raise Allocated Namespace Attribute Changed. An event says only that something changed, so read the matching log for which ones.</p>
<h3>Why</h3><p>The log lists at most 1,024 entries. Beyond that, the first entry is the broadcast value and the rest are zero.</p>
<h3>Easily confused</h3><p>The events are sent only after they are enabled.</p>
<p class="qv-source">Read from: Base 2.4 Figure 155 (p. 186), Figure 155 (p. 188), §5.2.13.1.5 (p. 226), §5.2.13.1.27 (p. 290–291), §8.1.17 (p. 663), Figure 474 (p. 467–468)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-167">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-169" data-question="169" data-merged=""><h2><span class="qv-number">Q169</span>After a reset or power cycle, do namespaces and attachments remain?</h2>
<h3>Answer</h3><p>The result of attach and detach is written to persist across all reset events, and also when Virtualization Management sets a secondary controller offline.</p>
<h3>Why</h3><p>What happens to the namespace itself after a power loss is not spelled out in these sections. What is written is that NSIDs may change across power off, though keeping them fixed is recommended.</p>
<h3>Easily confused</h3><p>Identity is shown by UUID, NGUID or EUI64.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.24 (p. 444), §3.2.1 (p. 80), §3.2.1 (p. 80), §5.2.14.2.3 (p. 387)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-169">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-170" data-question="170" data-merged="247"><h2><span class="qv-number">Q170 · Q247</span>How do private and shared namespaces differ?</h2>
<h3>Answer</h3><p>A private namespace attaches to only one controller at a time, and a shared one can attach to two or more at once. NMIC decides this at creation, and SHRNS of 1 means shared.</p>
<h3>Why</h3><p>A shared namespace must have the same NSID on every controller that holds it, and Identify returns the same content.</p>
<h3>Easily confused</h3><p>Attaching a private namespace to a second controller returns Namespace Is Private.</p>
<p class="qv-source">Read from: Base 2.4 §1.5.86 (p. 13), §1.5.96 (p. 14), <a href="/nvme/figure-reference/identify/en/#figure-b346">Figure 346</a> (p. 391), Figure 20 (p. 35), §2.4.1 (p. 35–36), Figure 444 (p. 445); NVM Command Set 1.3 <a href="/nvme/figure-reference/maintenance/en/#figure-n134">Figure 134</a> (p. 112)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-170">Detailed explanation with figures (Chinese)</a></p>
</article>
<section class="qv-moved"><h2>Questions merged into other volumes</h2><ul><li id="q-171">Q171 → <a href="/nvme/question-bank/features/en/#q-065">Q65</a></li><li id="q-172">Q172 → <a href="/nvme/question-bank/features/en/#q-065">Q65</a></li><li id="q-173">Q173 → <a href="/nvme/question-bank/features/en/#q-065">Q65</a></li></ul></section>
</main></div>
<script>
(function(){
 const id=location.hash.slice(1),old=/^(q-\d{3})-a-\d{2}$/.exec(id);
 if(old&&!document.getElementById(id))location.replace('#'+old[1]);
 const toggle=document.querySelector('[data-theme-toggle]'),root=document.documentElement;
 if(toggle)toggle.addEventListener('click',()=>{const dark=root.dataset.theme?root.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;root.dataset.theme=dark?'light':'dark';});
 const input=document.getElementById('qa-search');if(!input)return;
 const list=document.getElementById('qa-results'),browse=document.getElementById('qa-browse'),count=document.getElementById('qa-count');
 const items=[...list.children].map(el=>[el,el.textContent.toLowerCase()]);
 input.closest('.qa-controls').hidden=false;
 function search(){
  const words=input.value.trim().toLowerCase().split(/\s+/).filter(Boolean);let found=0;
  items.forEach(([el,text])=>{const hit=words.every(word=>text.includes(word));el.hidden=!hit;found+=hit;});
  list.hidden=!words.length;browse.hidden=!!words.length;count.textContent=words.length?found+' / '+items.length:'';
 }
 input.addEventListener('input',search);search();
})();
</script>
