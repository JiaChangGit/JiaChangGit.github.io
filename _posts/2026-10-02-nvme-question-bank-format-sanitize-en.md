---
layout: post
title: "NVMe Self-Study Bank · Format and Sanitize: changing the format and erasing data"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/format-sanitize/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/format-sanitize.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/format-sanitize/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">Both commands make the existing data disappear, but for different reasons. Format changes how data is laid out, and Sanitize removes data thoroughly. This volume compares the two, then explains what each can do, what blocks it, what is not allowed while it runs, and how to confirm the result. The last questions deal with failure, resets, and erasing a single namespace.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-119"><span class="qv-number">Q119</span>How do Format, Secure Erase and Sanitize differ?</a></li>
<li><a href="#q-118"><span class="qv-number">Q118</span>How do you find out which erase methods a device supports?</a></li>
<li><a href="#q-348"><span class="qv-number">Q348</span>Which sanitize method should be used, and what does each suit?</a></li>
<li><a href="#q-120"><span class="qv-number">Q120</span>What does Format change, and what must be read again afterwards?</a></li>
<li><a href="#q-121"><span class="qv-number">Q121</span>Why is a Format command usually rejected?</a></li>
<li><a href="#q-122"><span class="qv-number">Q122</span>Which commands may be sent while a Format or sanitize is running?</a></li>
<li><a href="#q-123"><span class="qv-number">Q123</span>Power was lost or a reset came during Format. How do you tell whether it finished?</a></li>
<li><a href="#q-128"><span class="qv-number">Q128</span>The Sanitize command succeeded, so why is it still in progress, and how is progress read?</a></li>
<li><a href="#q-127"><span class="qv-number">Q127</span>What is read after a sanitize, and what is NDAS for?</a></li>
<li><a href="#q-130"><span class="qv-number">Q130</span>Does a sanitize stop when a reset or power loss comes halfway?</a></li>
<li><a href="#q-131"><span class="qv-number">Q131</span>How do you recover from a failed sanitize?</a></li>
<li><a href="#q-133"><span class="qv-number">Q133</span>How does the host learn that a sanitize has ended?</a></li>
<li><a href="#q-134"><span class="qv-number">Q134</span>How is a single namespace sanitized, and does it affect the others?</a></li>
</ol></nav>
<article class="qv-question" id="q-119" data-question="119" data-merged=""><h2><span class="qv-number">Q119</span>How do Format, Secure Erase and Sanitize differ?</h2>
<h3>Answer</h3><p>Format changes the data format of a namespace, such as the LBA size. Secure Erase is an option of Format that also erases the data. Sanitize is a separate command made for erasing.</p>
<h3>Why</h3><p>Sanitize reaches further, including caches and space already deallocated. Once started it cannot be cancelled, and it continues through a reset.</p>
<h3>Easily confused</h3><p>They also finish differently. The CQE of Format means the work is done, while the CQE of Sanitize means only that it has started.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.11 (p. 206), <a href="/nvme/figure-reference/maintenance/en/#figure-b195">Figure 195</a> (p. 208), Figure 770 (p. 711–712), §8.1.27 (p. 712)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-119">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-118" data-question="118" data-merged="126"><span class="qv-anchor" id="q-126"></span><h2><span class="qv-number">Q118 · Q126</span>How do you find out which erase methods a device supports?</h2>
<h3>Answer</h3><p>Each of the three commands has its own place. For Format, OACS tells whether it is supported and FNA gives the details. For Sanitize, a SANICAP other than 0 means support, and CES, BES and OWS inside it name the methods. For Sanitize Namespace, look in the Commands Supported and Effects log.</p>
<h3>Why</h3><p>Supporting a command, supporting a method, and being able to run it now are three separate things.</p>
<h3>Easily confused</h3><p>Support for Overwrite does not mean that one namespace can be erased with it.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 352–353), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 373), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 361–362), <a href="/nvme/figure-reference/logs/en/#figure-b217">Figure 217</a> (p. 228–229), §5.2.27 (p. 452)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-118">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-348" data-question="348" data-merged=""><h2><span class="qv-number">Q348</span>Which sanitize method should be used, and what does each suit?</h2>
<h3>Answer</h3><p>First see which ones the device supports, then whether a rule names one. Crypto Erase replaces the key, so the old data can no longer be decoded. Block Erase uses the media&#x27;s own erase. Overwrite writes a given pattern over everything.</p>
<h3>Why</h3><p>All three must make the data unreadable. They differ in how, and so in time and wear.</p>
<h3>Easily confused</h3><p>For a single namespace there is no choice: only Crypto Erase is available.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.27.2 (p. 713–715), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 361–362), <a href="/nvme/figure-reference/maintenance/en/#figure-b312">Figure 312</a> (p. 317)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-348">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-120" data-question="120" data-merged="124"><span class="qv-anchor" id="q-124"></span><h2><span class="qv-number">Q120 · Q124</span>What does Format change, and what must be read again afterwards?</h2>
<h3>Answer</h3><p>It changes the LBA data size, the size and transfer method of metadata, and whether protection information is used. The existing data is also gone.</p>
<h3>Why</h3><p>Afterwards, read Identify Namespace again. FLBAS and DPS hold the new settings, and NSZE and NCAP may differ too because they count logical blocks.</p>
<h3>Easily confused</h3><p>If Format on this device affects every namespace, read all of them again, not just the one named in the command.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/maintenance/en/#figure-b195">Figure 195</a> (p. 208–209), §5.2.11 (p. 208); NVM Command Set 1.3 <a href="/nvme/figure-reference/maintenance/en/#figure-n91">Figure 91</a> (p. 63), §4.1.2 (p. 62), <a href="/nvme/figure-reference/identify/en/#figure-n123">Figure 123</a> (p. 85–87)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-120">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-121" data-question="121" data-merged=""><h2><span class="qv-number">Q121</span>Why is a Format command usually rejected?</h2>
<h3>Answer</h3><p>For three kinds of reason: the chosen format will not do, the namespace may not be changed now, or the timing is wrong. The status tells them apart.</p>
<h3>Why</h3><p>Invalid Format means the format is not supported. Namespace is Write Protected means a write protection is in force. Command Sequence Error means other commands are still using the namespace.</p>
<h3>Easily confused</h3><p>All of these are protections the specification allows. For the timing case, wait until the other commands finish and send it again without changing it.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.11 (p. 207–208), Figure 196 (p. 209), §5.1.1 (p. 178); NVM Command Set 1.3 §4.1.2 (p. 63)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-121">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-122" data-question="122" data-merged="129"><span class="qv-anchor" id="q-129"></span><h2><span class="qv-number">Q122 · Q129</span>Which commands may be sent while a Format or sanitize is running?</h2>
<h3>Answer</h3><p>Commands for queries, notices and queue management mostly may, such as Identify, Get Features, Abort, asynchronous events and certain logs. Commands that read or write user data may not.</p>
<h3>Why</h3><p>A sanitize of the whole subsystem is the strictest. It affects every controller, and reads and writes get Sanitize In Progress.</p>
<h3>Easily confused</h3><p>Check the details of what is allowed. Get Log Page may be used, for example, but not to read the Persistent Event Log during a sanitize.</p>
<p class="qv-source">Read from: Base 2.4 Figure 144 (p. 178–179), Figure 145 (p. 179–180), §8.1.27.5 (p. 730–732), §7.2 (p. 567)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-122">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-123" data-question="123" data-merged="125"><span class="qv-anchor" id="q-125"></span><h2><span class="qv-number">Q123 · Q125</span>Power was lost or a reset came during Format. How do you tell whether it finished?</h2>
<h3>Answer</h3><p>The CQE is no help, since it may never have arrived. Judge by the present state and the records: FPI shows how much remains, FLBAS which format is in use, and the completion event in the Persistent Event Log what the result was.</p>
<h3>Why</h3><p>The specification does not promise that Format continues after a reset. In this it differs from Sanitize.</p>
<h3>Easily confused</h3><p>If it did not finish, part of the data may already have changed. Do not treat it as if nothing happened; usually Format has to be run again.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.11 (p. 209), <a href="/nvme/figure-reference/identify/en/#figure-b346">Figure 346</a> (p. 393), Figure 248 (p. 260), Figure 249 (p. 260–261), §3.7.2 (p. 122)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-123">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-128" data-question="128" data-merged="306"><h2><span class="qv-number">Q128 · Q306</span>The Sanitize command succeeded, so why is it still in progress, and how is progress read?</h2>
<h3>Answer</h3><p>Success means only that the sanitize has started. The real work runs in the background. Look at the Sanitize Status log: SOS gives the result, SPROG the progress, and SANS the stage reached.</p>
<h3>Why</h3><p>A sanitize can take a long time, too long to keep one command waiting, so starting and checking are separate.</p>
<h3>Easily confused</h3><p>Do not rely on SPROG alone. It also reads full when nothing is running, which looks like done. Read SOS first.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.27.1 (p. 712), <a href="/nvme/figure-reference/maintenance/en/#figure-b312">Figure 312</a> (p. 314), <a href="/nvme/figure-reference/maintenance/en/#figure-b312">Figure 312</a> (p. 315–316), <a href="/nvme/figure-reference/maintenance/en/#figure-b312">Figure 312</a> (p. 319), Figure 772 (p. 720)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-128">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-127" data-question="127" data-merged=""><h2><span class="qv-number">Q127</span>What is read after a sanitize, and what is NDAS for?</h2>
<h3>Answer</h3><p>It depends on the method and on whether the space was deallocated. Normally it is, so reads return what an unwritten block returns and show nothing of the sanitize itself.</p>
<h3>Why</h3><p>NDAS asks the controller not to deallocate, so that the host can read and check what was really left on the media.</p>
<h3>Easily confused</h3><p>The request may not be honoured. A device with NDI of 1 does not support it. It either rejects the command or sanitizes and deallocates anyway, and says so in the result.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/maintenance/en/#figure-b451">Figure 451</a> (p. 450–451), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 361–362), §8.1.27.3 (p. 719); NVM Command Set 1.3 Figure 201 (p. 174), §3.3.3.2.1 (p. 48)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-127">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-130" data-question="130" data-merged=""><h2><span class="qv-number">Q130</span>Does a sanitize stop when a reset or power loss comes halfway?</h2>
<h3>Answer</h3><p>It is not cancelled. The specification requires a sanitize to continue after resets and power cycles, and the Sanitize Status log shows the progress afterwards.</p>
<h3>Why</h3><p>One way to see why: if a reset could stop it, pulling the power would be enough to keep the data.</p>
<h3>Easily confused</h3><p>What a reset may cancel is the verification stage, not the erasing. MVCNCLD of 1 means only that the host lost its chance to inspect. The sanitize itself still has to finish.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.27 (p. 712), <a href="/nvme/figure-reference/maintenance/en/#figure-b312">Figure 312</a> (p. 314–315), §5.2.13.1.38 (p. 313), Figure 778 (p. 728)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-130">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-131" data-question="131" data-merged="132"><span class="qv-anchor" id="q-132"></span><h2><span class="qv-number">Q131 · Q132</span>How do you recover from a failed sanitize?</h2>
<h3>Answer</h3><p>Sanitize again; success restores normal use. The other way is Exit Failure Mode. It only lifts the restrictions, erases nothing, and works only if it was allowed at the start.</p>
<h3>Why</h3><p>That is decided by AUSE when the sanitize was started. With 1, the host may simply leave after a failure. With 0, only a successful sanitize will do.</p>
<h3>Easily confused</h3><p>After leaving, SANS returns to Idle while SOS still shows a failure. Idle does not mean that the data was erased.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/maintenance/en/#figure-b451">Figure 451</a> (p. 451), §8.1.27.4.3 (p. 723–724), Figure 777 (p. 727), <a href="/nvme/figure-reference/maintenance/en/#figure-b312">Figure 312</a> (p. 316)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-131">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-133" data-question="133" data-merged=""><h2><span class="qv-number">Q133</span>How does the host learn that a sanitize has ended?</h2>
<h3>Answer</h3><p>The controller sends an asynchronous event and the host then reads the Sanitize Status log. There are three events: the sanitize ended, it ended with an unexpected deallocation, and it entered the verification stage.</p>
<h3>Why</h3><p>Completed in the name only means ended. A failure uses the same event, so the result must be read from SOS.</p>
<h3>Easily confused</h3><p>Only the controller that received the command sends the notice. Hosts on other controllers get nothing and must read the log themselves.</p>
<p class="qv-source">Read from: Base 2.4 Figure 156 (p. 189–190), §8.1.27.1 (p. 712–713), §8.1.27.4.2 (p. 723), Figure 250 (p. 261), Figure 251 (p. 261–262)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-133">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-134" data-question="134" data-merged="135"><span class="qv-anchor" id="q-135"></span><h2><span class="qv-number">Q134 · Q135</span>How is a single namespace sanitized, and does it affect the others?</h2>
<h3>Answer</h3><p>With the Sanitize Namespace command and one active NSID. Crypto Erase is its only method, and the other namespaces can still be read and written.</p>
<h3>Why</h3><p>Because the scope is small, several may run at once up to the limit in MNSOIP. A request beyond it is rejected.</p>
<h3>Easily confused</h3><p>Sanitizing every namespace in turn is not the same as sanitizing the whole subsystem. Places such as the CMB and the PMR are outside its scope, and GDE does not become 1.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.27 (p. 452–453), <a href="/nvme/figure-reference/maintenance/en/#figure-b454">Figure 454</a> (p. 453), Figure 770 (p. 711–712), §8.1.27 (p. 711), <a href="/nvme/figure-reference/maintenance/en/#figure-b312">Figure 312</a> (p. 319)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-134">Detailed explanation with figures (Chinese)</a></p>
</article>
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
