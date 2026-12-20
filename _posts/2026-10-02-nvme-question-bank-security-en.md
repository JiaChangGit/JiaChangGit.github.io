---
layout: post
title: "NVMe Self-Study Bank · Security: locking, unlocking and prohibiting commands"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/security/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/security.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/security/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">NVMe has two separate kinds of restriction. One protects data and belongs to a security protocol such as TCG, which NVMe only carries. The other prohibits certain commands, is called Lockdown, and is defined by NVMe itself. Knowing which one applies tells you where to lift it.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-237"><span class="qv-number">Q237</span>To lock a drive with TCG, which part do NVMe commands play?</a></li>
<li><a href="#q-238"><span class="qv-number">Q238</span>The command succeeded, so why is the drive still locked?</a></li>
<li><a href="#q-240"><span class="qv-number">Q240</span>What errors appear on a locked device, and does a restart unlock it?</a></li>
<li><a href="#q-357"><span class="qv-number">Q357</span>What is the RPMB, and why can its contents not be changed unnoticed?</a></li>
<li><a href="#q-358"><span class="qv-number">Q358</span>How can every I/O use a different encryption key?</a></li>
<li><a href="#q-242"><span class="qv-number">Q242</span>What can Lockdown prohibit, and what can it not?</a></li>
<li><a href="#q-243"><span class="qv-number">Q243</span>It was locked down, so why does the command still run?</a></li>
<li><a href="#q-244"><span class="qv-number">Q244</span>How do you see which commands are prohibited now?</a></li>
<li><a href="#q-245"><span class="qv-number">Q245</span>Does Lockdown survive a power cycle?</a></li>
</ol></nav>
<article class="qv-question" id="q-237" data-question="237" data-merged=""><h2><span class="qv-number">Q237</span>To lock a drive with TCG, which part do NVMe commands play?</h2>
<h3>Answer</h3><p>Only delivery. Security Send carries the content of a security protocol to the controller, and Security Receive brings the result back. What the content means is set by that protocol.</p>
<h3>Why</h3><p>NVMe does not need to understand passwords or locking ranges. With another protocol the commands stay the same.</p>
<h3>Easily confused</h3><p>Which protocols are supported is also asked through Security Receive. Support for the commands alone does not tell.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.29 (p. 455), §5.2.28 (p. 454), §5.2.28.2 (p. 455), Figure 459 (p. 455)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-237">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-238" data-question="238" data-merged="239"><span class="qv-anchor" id="q-239"></span><h2><span class="qv-number">Q238 · Q239</span>The command succeeded, so why is the drive still locked?</h2>
<h3>Answer</h3><p>Because there are two layers of result. The status in the CQE says whether the NVMe command itself succeeded. Whether the unlock worked is in the content returned by Security Receive.</p>
<h3>Why</h3><p>A wrong password is a failure inside the protocol, and the command itself may still complete successfully.</p>
<h3>Easily confused</h3><p>On the other hand, Invalid Field in Command points to a field of the command, such as an unsupported protocol number, and the protocol never started.</p>
<p class="qv-source">Read from: Base 2.4 Figure 457 (p. 454), Figure 461 (p. 456), §5.2.29 (p. 455)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-238">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-240" data-question="240" data-merged="241"><span class="qv-anchor" id="q-241"></span><h2><span class="qv-number">Q240 · Q241</span>What errors appear on a locked device, and does a restart unlock it?</h2>
<h3>Answer</h3><p>When access rights are missing, reads and writes normally get Access Denied and other commands get Operation Denied. Either one points to the security settings.</p>
<h3>Why</h3><p>Which ranges are locked and which commands are affected is decided by the security protocol. NVMe only says which status to report.</p>
<h3>Easily confused</h3><p>Whether a reset or power loss locks the device again is also a rule of the protocol. With TCG a common setting is to lock on power loss, so a restart may add a lock.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b107">Figure 107</a> (p. 154), <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 148), §5.2.28 (p. 454)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-240">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-357" data-question="357" data-merged=""><h2><span class="qv-number">Q357</span>What is the RPMB, and why can its contents not be changed unnoticed?</h2>
<h3>Answer</h3><p>The RPMB is a small special storage area. Every write carries an authentication code calculated with a key. Someone without the key cannot calculate it, and the controller refuses.</p>
<h3>Why</h3><p>It also prevents replay. A counter goes up with every write and is part of the code, so sending a recorded valid request again fails because the counter no longer matches.</p>
<h3>Easily confused</h3><p>It suits things that must not be rolled back, such as security settings.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.24 (p. 690), §8.1.24.2.3 (p. 696–697), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 358)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-357">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-358" data-question="358" data-merged=""><h2><span class="qv-number">Q358</span>How can every I/O use a different encryption key?</h2>
<h3>Answer</h3><p>With Key Per I/O. The host first uses a security protocol to place many keys in the SSD, each with a number. A read or write can then carry a number, and the controller encrypts or decrypts with that key.</p>
<h3>Why</h3><p>Data of different customers in one namespace can have different keys, and removing one key erases that customer&#x27;s data.</p>
<h3>Easily confused</h3><p>A read has to name the same key as the write, or the data cannot be decoded.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.15 (p. 658), Figure 734 (p. 658–659), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 364)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-358">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-242" data-question="242" data-merged=""><h2><span class="qv-number">Q242</span>What can Lockdown prohibit, and what can it not?</h2>
<h3>Answer</h3><p>It prohibits management actions: a given Admin command, a change to a given Feature, or a command of the management interface. I/O commands such as reads and writes are outside its range.</p>
<h3>Why</h3><p>The vendor decides which ones can be prohibited, and the Lockdown log tells.</p>
<h3>Easily confused</h3><p>It is not a lock for data. To keep data from being read use a security protocol, and to keep it from being changed use namespace write protection.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.5 (p. 597), Figure 365 (p. 406), §5.2.13.1.20 (p. 279)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-242">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-243" data-question="243" data-merged="316"><h2><span class="qv-number">Q243 · Q316</span>It was locked down, so why does the command still run?</h2>
<h3>Answer</h3><p>See first which entry and which controller the prohibition covers. If only the Admin Queue was chosen, the management interface still works. If only one controller was chosen, the others are unaffected.</p>
<h3>Why</h3><p>A command that is really prohibited gets Command Prohibited by Command and Feature Lockdown. Without that status, the prohibition most likely does not cover it.</p>
<h3>Easily confused</h3><p>It may also never have been set. Some commands cannot be prohibited, and the Lockdown command itself would have failed.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.5 (p. 598), §8.1.5 (p. 598), Figure 367 (p. 408)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-243">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-244" data-question="244" data-merged=""><h2><span class="qv-number">Q244</span>How do you see which commands are prohibited now?</h2>
<h3>Answer</h3><p>Read the Command and Feature Lockdown log and say in the command what you are asking. The same log answers three questions: what can be prohibited, what is prohibited now on the Admin Queue, and what is prohibited now on the management interface.</p>
<h3>Why</h3><p>The answer is a list of numbers, and SS tells whether they are commands or Features.</p>
<h3>Easily confused</h3><p>The ordinary format covers only what applies to all controllers. A prohibition on a single one shows only in the enhanced format.</p>
<p class="qv-source">Read from: Base 2.4 Figure 274 (p. 280), Figure 276 (p. 281), Figure 278 (p. 283)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-244">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-245" data-question="245" data-merged=""><h2><span class="qv-number">Q245</span>Does Lockdown survive a power cycle?</h2>
<h3>Answer</h3><p>By default it does not. A prohibition lasts until the subsystem is power cycled or another Lockdown command lifts it. A mere Controller Reset is not among the conditions that lift it.</p>
<h3>Why</h3><p>To keep it across a power cycle, the device must support Lockdown Persistence and have it enabled, and this applies only to prohibitions on the whole subsystem.</p>
<h3>Easily confused</h3><p>Setting it once on the production line may therefore leave nothing by the time the drive reaches the customer.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.5 (p. 597–598), Figure 518 (p. 493)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-245">Detailed explanation with figures (Chinese)</a></p>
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
