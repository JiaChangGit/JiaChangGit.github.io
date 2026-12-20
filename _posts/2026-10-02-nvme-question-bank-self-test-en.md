---
layout: post
title: "NVMe Self-Study Bank · Self-test: letting the device check itself"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/self-test/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/self-test.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/self-test/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">Device Self-test lets the controller examine itself and its media in the background. The command only starts the test, and the result is read from a log. Each question here covers one thing.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-149"><span class="qv-number">Q149</span>What does a self-test cover?</a></li>
<li><a href="#q-150"><span class="qv-number">Q150</span>A short test or an extended one?</a></li>
<li><a href="#q-151"><span class="qv-number">Q151</span>What happens if another self-test is sent while one is running?</a></li>
<li><a href="#q-152"><span class="qv-number">Q152</span>How do you see how far the test has come?</a></li>
<li><a href="#q-153"><span class="qv-number">Q153</span>A test has ended. How do you tell passed, failed and aborted apart?</a></li>
<li><a href="#q-155"><span class="qv-number">Q155</span>The test failed. How do you find where?</a></li>
<li><a href="#q-156"><span class="qv-number">Q156</span>The test is over, but its result is not in the list. Why?</a></li>
<li><a href="#q-356"><span class="qv-number">Q356</span>Is a Host-Initiated Refresh a test, and when is it useful?</a></li>
</ol></nav>
<article class="qv-question" id="q-149" data-question="149" data-merged=""><h2><span class="qv-number">Q149</span>What does a self-test cover?</h2>
<h3>Answer</h3><p>NSID decides. With 0 only the controller is tested, a given namespace adds that one, and the broadcast value covers every namespace this controller can reach.</p>
<h3>Why</h3><p>The vendor designs what is tested. The specification sets only the choices of scope.</p>
<h3>Easily confused</h3><p>Check the DSTS bit in Identify first, which tells whether the command is supported.</p>
<p class="qv-source">Read from: Base 2.4 Figure 176 (p. 199–200), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 353), §8.1.8 (p. 614)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-149">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-150" data-question="150" data-merged=""><h2><span class="qv-number">Q150</span>A short test or an extended one?</h2>
<h3>Answer</h3><p>For a quick look at obvious faults choose the short test, which should finish within two minutes. For a closer look choose the extended one, whose time is in EDSTT.</p>
<h3>Why</h3><p>The most practical difference is a reset. A short test is aborted by it, while an extended test carries on.</p>
<h3>Easily confused</h3><p>Both times are recommendations. The test runs in the background and steps aside for commands that need it suspended.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.8 (p. 615–616), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 358), Figure 700 (p. 615)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-150">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-151" data-question="151" data-merged=""><h2><span class="qv-number">Q151</span>What happens if another self-test is sent while one is running?</h2>
<h3>Answer</h3><p>A request for a new test is refused with Device Self-test in Progress, and the running test goes on.</p>
<h3>Why</h3><p>Only one test may run at a time. To switch to another kind, stop the current one with the abort option and start again.</p>
<h3>Easily confused</h3><p>&quot;At a time&quot; is not always counted per controller. When SDSO is 1, the whole subsystem may run only one.</p>
<p class="qv-source">Read from: Base 2.4 Figure 179 (p. 200–201), Figure 179 (p. 200–201), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 359)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-151">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-152" data-question="152" data-merged=""><h2><span class="qv-number">Q152</span>How do you see how far the test has come?</h2>
<h3>Answer</h3><p>Read the start of the Device Self-test log. DSTOS tells which test is running and DSTCS how many percent are done.</p>
<h3>Why</h3><p>Look at DSTOS first. At 0 no test is running, and the percentage then means nothing.</p>
<h3>Easily confused</h3><p>The CQE of the command comes back early. It says only that the test has started.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/maintenance/en/#figure-b218">Figure 218</a> (p. 230), Figure 179 (p. 200–201)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-152">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-153" data-question="153" data-merged=""><h2><span class="qv-number">Q153</span>A test has ended. How do you tell passed, failed and aborted apart?</h2>
<h3>Answer</h3><p>Look at DSTR in the first entry of the result list. 0 means that it finished without error. 6 and 7 mean that it finished with a failed segment. Most others mean that it was aborted.</p>
<h3>Why</h3><p>Aborted is not failed. A reset, a Format, a sanitize, a removed namespace or a request may all abort a test, and each has its own code.</p>
<h3>Easily confused</h3><p>Take note of 5, which means that a serious error during the test kept it from finishing.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/maintenance/en/#figure-b219">Figure 219</a> (p. 231), §5.2.13.1.7 (p. 229)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-153">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-155" data-question="155" data-merged=""><h2><span class="qv-number">Q155</span>The test failed. How do you find where?</h2>
<h3>Answer</h3><p>Start with VDINFO. Its four bits tell which diagnostic fields can be trusted, among them the namespace, the failing LBA and the status code.</p>
<h3>Why</h3><p>The controller cannot always find the place, so each field is marked as found or not found.</p>
<h3>Easily confused</h3><p>SEGN names the first failed segment, but it has a meaning only when DSTR is 7.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/maintenance/en/#figure-b219">Figure 219</a> (p. 231), <a href="/nvme/figure-reference/maintenance/en/#figure-b219">Figure 219</a> (p. 232), Figure 700 (p. 615)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-155">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-156" data-question="156" data-merged="307"><h2><span class="qv-number">Q156 · Q307</span>The test is over, but its result is not in the list. Why?</h2>
<h3>Answer</h3><p>First make sure that it really began. The controller must write the result before it sets DSTOS back to 0, so a test that ran always has an entry, and it is the first one.</p>
<h3>Why</h3><p>The list keeps the last 20. New results go to the front and push the old ones back until they drop out.</p>
<h3>Easily confused</h3><p>A common mistake is to take the first entry for the present test when it belongs to the previous one, because this one never started.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/maintenance/en/#figure-b218">Figure 218</a> (p. 230), §5.2.13.1.7 (p. 229), <a href="/nvme/figure-reference/maintenance/en/#figure-b219">Figure 219</a> (p. 232)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-156">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-356" data-question="356" data-merged=""><h2><span class="qv-number">Q356</span>Is a Host-Initiated Refresh a test, and when is it useful?</h2>
<h3>Answer</h3><p>It uses the self-test command, but its purpose is maintenance. The controller checks the media and rewrites data that has become error-prone, without changing what the user stored.</p>
<h3>Why</h3><p>It suits a device that has been without power for a long time or has been through extreme temperatures.</p>
<h3>Easily confused</h3><p>It always covers all media in the subsystem, whatever NSID is given. A reset aborts it, and it has to be started again.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.13 (p. 652), §8.1.13 (p. 652–653), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 359)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-356">Detailed explanation with figures (Chinese)</a></p>
</article>
<section class="qv-moved"><h2>Questions merged into other volumes</h2><ul><li id="q-154">Q154 → <a href="/nvme/question-bank/asynchronous-events/en/#q-089">Q89</a></li></ul></section>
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
