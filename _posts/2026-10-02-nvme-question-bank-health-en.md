---
layout: post
title: "NVMe Self-Study Bank · Power states, temperature and SMART health"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/health/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/health.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/health/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">A device that slows down, heats up or nears the end of its life leaves clues in the controller. This volume starts from those situations, shows where the clues are, and points out the numbers that are easily misread.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-188"><span class="qv-number">Q188</span>How do you find out which power states a device offers?</a></li>
<li><a href="#q-190"><span class="qv-number">Q190</span>The first read after an idle period is slow. Is that normal?</a></li>
<li><a href="#q-191"><span class="qv-number">Q191</span>Autonomous transitions are on, so why does the device never enter a low-power state?</a></li>
<li><a href="#q-352"><span class="qv-number">Q352</span>How can a host limit the power a device may use?</a></li>
<li><a href="#q-353"><span class="qv-number">Q353</span>How can one see how much power the device really uses?</a></li>
<li><a href="#q-193"><span class="qv-number">Q193</span>Performance suddenly dropped. How do you tell whether it is cooling itself?</a></li>
<li><a href="#q-200"><span class="qv-number">Q200</span>The sensors and the SMART temperature disagree. Which one counts?</a></li>
<li><a href="#q-196"><span class="qv-number">Q196</span>SMART shows a Critical Warning. What has happened?</a></li>
<li><a href="#q-197"><span class="qv-number">Q197</span>How long will this drive last, and which number tells?</a></li>
<li><a href="#q-198"><span class="qv-number">Q198</span>Which SMART numbers show how busy a device is?</a></li>
</ol></nav>
<article class="qv-question" id="q-188" data-question="188" data-merged="189"><span class="qv-anchor" id="q-189"></span><h2><span class="qv-number">Q188 · Q189</span>How do you find out which power states a device offers?</h2>
<h3>Answer</h3><p>Look at Identify Controller. NPSS gives the number of power states, and each state has a descriptor with its maximum power, transition times and relative performance.</p>
<h3>Why</h3><p>NOPS splits the states into two kinds. At 0 the controller still processes I/O; at 1 it does not, which makes it a true idle state.</p>
<h3>Easily confused</h3><p>A higher number never has a higher maximum power, but nothing says that it is always slower. Four separate relative values describe speed.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 356), <a href="/nvme/figure-reference/features/en/#figure-b340">Figure 340</a> (p. 384–386), §8.1.19 (p. 666), Figure 739 (p. 667), §8.1.19.1 (p. 668)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-188">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-190" data-question="190" data-merged="192 317"><span class="qv-anchor" id="q-192"></span><h2><span class="qv-number">Q190 · Q192 · Q317</span>The first read after an idle period is slow. Is that normal?</h2>
<h3>Answer</h3><p>Most likely. A controller in a state that processes no I/O first returns to a working state and only then handles the command, so the first one waits longer.</p>
<h3>Why</h3><p>Leaving the old state takes up to EXLAT and entering the new one up to ENLAT. The two are added together.</p>
<h3>Easily confused</h3><p>A measured time longer than EXLAT does not prove a violation, because it also contains entering the new state and processing the command.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/features/en/#figure-b340">Figure 340</a> (p. 386), §8.1.19 (p. 667), §8.1.19.1 (p. 668), §5.2.30.1.2 (p. 461–462)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-190">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-191" data-question="191" data-merged="195"><span class="qv-anchor" id="q-195"></span><h2><span class="qv-number">Q191 · Q195</span>Autonomous transitions are on, so why does the device never enter a low-power state?</h2>
<h3>Answer</h3><p>Check three things: whether APSTE is on, whether ITPT is 0 for the present state, since 0 means not configured, and whether I/O has really stopped for long enough.</p>
<h3>Why</h3><p>APST acts only after an idle time longer than ITPT. Idle means that no I/O SQ has an unfinished command.</p>
<h3>Easily confused</h3><p>Look again after a reset. If the setting was not saved, this Feature returns to its default, which is off.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/features/en/#figure-b475">Figure 475</a> (p. 468), <a href="/nvme/figure-reference/features/en/#figure-b477">Figure 477</a> (p. 468–469), §8.1.19.2 (p. 668–669), <a href="/nvme/figure-reference/features/en/#figure-b466">Figure 466</a> (p. 457–459)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-191">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-352" data-question="352" data-merged=""><h2><span class="qv-number">Q352</span>How can a host limit the power a device may use?</h2>
<h3>Answer</h3><p>Set a ceiling with Power Limit. Power states whose maximum power is above it are prohibited, and the controller uses only the rest.</p>
<h3>Why</h3><p>Choosing a power state also saves power, but something may later move the controller to a hungrier one. With a ceiling it cannot.</p>
<h3>Easily confused</h3><p>The remaining states are renumbered. Numbers noted earlier no longer apply, so read Identify Controller again.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.19.6 (p. 671–672), §5.2.30.1.26 (p. 495–496), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 344), <a href="/nvme/figure-reference/features/en/#figure-b340">Figure 340</a> (p. 384)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-352">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-353" data-question="353" data-merged=""><h2><span class="qv-number">Q353</span>How can one see how much power the device really uses?</h2>
<h3>Answer</h3><p>A device that supports it measures by itself. IPM in SMART is the average power over a recent second, and OLEC is the energy used since the device was new.</p>
<h3>Why</h3><p>For a longer period, start Power Measurement and read the average and the maximum from its log.</p>
<h3>Easily confused</h3><p>A power state&#x27;s description only says how much it may use at most. That is not the actual consumption.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.20 (p. 677–679), §8.1.20.1 (p. 679–680), <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 224–225), §5.2.30.1.27 (p. 496–497)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-353">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-193" data-question="193" data-merged="194"><span class="qv-anchor" id="q-194"></span><h2><span class="qv-number">Q193 · Q194</span>Performance suddenly dropped. How do you tell whether it is cooling itself?</h2>
<h3>Answer</h3><p>See whether TMT1TC and TMT2TC in SMART went up. They count how often HCTM made the controller start cooling, and two other fields tell for how many seconds.</p>
<h3>Why</h3><p>The host can set two temperature thresholds. Between TMT1 and TMT2 the controller cools while limiting the effect on performance. From TMT2 on it cools whatever the cost.</p>
<h3>Easily confused</h3><p>A count that stays the same does not rule out cooling. The controller may also protect itself outside HCTM.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 224), Figure 741 (p. 671), §8.1.19.5 (p. 670), <a href="/nvme/figure-reference/features/en/#figure-b482">Figure 482</a> (p. 472), §8.1.19 (p. 666)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-193">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-200" data-question="200" data-merged="201"><span class="qv-anchor" id="q-201"></span><h2><span class="qv-number">Q200 · Q201</span>The sensors and the SMART temperature disagree. Which one counts?</h2>
<h3>Answer</h3><p>Judge overheating by CTEMP, the Composite Temperature. The warning and critical thresholds, WCTEMP and CCTEMP, are compared with it.</p>
<h3>Why</h3><p>The controller computes it as a representative value. The vendor chooses the method, and it may match no physical point.</p>
<h3>Easily confused</h3><p>The separate sensors help to find the hot spot. Where they sit and how accurate they are is not specified, so different products cannot be compared directly.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 221), <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 223), Figure 214 (p. 225), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 357)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-200">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-196" data-question="196" data-merged="202"><span class="qv-anchor" id="q-202"></span><h2><span class="qv-number">Q196 · Q202</span>SMART shows a Critical Warning. What has happened?</h2>
<h3>Answer</h3><p>See which bit of CW is set. Low spare space, a temperature beyond its threshold, degraded reliability and read-only media are four different problems, and they can appear together.</p>
<h3>Why</h3><p>Each bit shows the state at the moment of reading, not history. When the temperature returns to normal, that bit disappears.</p>
<h3>Easily confused</h3><p>The bit for read-only media does not cover namespace write protection set by the host.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 221), Figure 154 (p. 185), Figure 243 (p. 255), <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 222)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-196">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-197" data-question="197" data-merged=""><h2><span class="qv-number">Q197</span>How long will this drive last, and which number tells?</h2>
<h3>Answer</h3><p>Two numbers. PUSED estimates how many percent of the life is used, and AVSP tells how much spare space is left, with a warning once it falls below AVSPT.</p>
<h3>Why</h3><p>They describe different things. One estimates normal wear, and the other reflects how many bad areas have been replaced, so they do not add up to 100.</p>
<h3>Easily confused</h3><p>PUSED at 100 is not a failure. It means that the endurance estimated by the vendor has been reached, and the value goes on rising.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 221), <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 221), Figure 700 (p. 615)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-197">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-198" data-question="198" data-merged="199"><span class="qv-anchor" id="q-199"></span><h2><span class="qv-number">Q198 · Q199</span>Which SMART numbers show how busy a device is?</h2>
<h3>Answer</h3><p>DUR and DUW for the amount of data, HRC and HWC for the number of commands, and CBT for the busy time. The difference between two readings gives the average performance in between.</p>
<h3>Why</h3><p>They add up over the life of the controller, so a single reading shows only a total, not what happened lately.</p>
<h3>Easily confused</h3><p>DUW is what the host wrote. It leaves out the extra writes the controller makes to organise data.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.13.1.3 (p. 220), <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 222–223), <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 223); NVM Command Set 1.3 §1.4.2.7 (p. 11)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-198">Detailed explanation with figures (Chinese)</a></p>
</article>
<section class="qv-moved"><h2>Questions merged into other volumes</h2><ul><li id="q-203">Q203 → <a href="/nvme/question-bank/logs/en/#q-070">Q70</a></li><li id="q-204">Q204 → <a href="/nvme/question-bank/errors/en/#q-106">Q106</a></li></ul></section>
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
