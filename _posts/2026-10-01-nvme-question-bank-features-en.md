---
layout: post
title: "NVMe Self-Study Bank · Features: reading and changing controller settings"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/features/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/features.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/features/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">Features are the settings a controller lets the host adjust, read with Get Features and changed with Set Features. The first half covers rules shared by all features, which are the values each one has, whom it affects, when it cannot be changed and what a reset does to it. The second half compares features that are easily mixed up.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-054"><span class="qv-number">Q54</span>Why can one Feature return four different things?</a></li>
<li><a href="#q-057"><span class="qv-number">Q57</span>When does a Feature need an NSID?</a></li>
<li><a href="#q-056"><span class="qv-number">Q56</span>Why might Set Features be refused?</a></li>
<li><a href="#q-066"><span class="qv-number">Q66</span>Set Features succeeded, so why might the value read back differ?</a></li>
<li><a href="#q-055"><span class="qv-number">Q55</span>What value does a Feature have after a reset or power loss?</a></li>
<li><a href="#q-058"><span class="qv-number">Q58</span>Why should some Features be set during initialization?</a></li>
<li><a href="#q-059"><span class="qv-number">Q59</span>What is interrupt coalescing, and is the setting always followed?</a></li>
<li><a href="#q-060"><span class="qv-number">Q60</span>Is turning off the write cache related to write atomicity?</a></li>
<li><a href="#q-062"><span class="qv-number">Q62</span>How do the three power and thermal Features differ?</a></li>
<li><a href="#q-342"><span class="qv-number">Q342</span>How is a notice requested at a given temperature, and what is hysteresis for?</a></li>
<li><a href="#q-064"><span class="qv-number">Q64</span>Can the host tell the controller in advance how to handle errors?</a></li>
<li><a href="#q-341"><span class="qv-number">Q341</span>What is Host Behavior Support for, and what if it is never set?</a></li>
<li><a href="#q-065"><span class="qv-number">Q65</span>What kinds of namespace write protection exist, and do they survive a reset?</a></li>
</ol></nav>
<article class="qv-question" id="q-054" data-question="54" data-merged=""><h2><span class="qv-number">Q54</span>Why can one Feature return four different things?</h2>
<h3>Answer</h3><p>The SEL field of Get Features chooses. Current is the value in use, Default is the one set by the manufacturer, Saved is the stored one, and Supported Capabilities says whether the Feature can be changed and saved.</p>
<h3>Why</h3><p>Keeping them apart lets the host try a setting first and decide later whether it should survive a reset.</p>
<h3>Easily confused</h3><p>The first three are values. The fourth describes abilities, so comparing it with them means nothing.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/features/en/#figure-b198">Figure 198</a> (p. 209–210), <a href="/nvme/figure-reference/features/en/#figure-b201">Figure 201</a> (p. 212), §4.4 (p. 166–167), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 372–373), Figure 271 (p. 277–278)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-054">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-057" data-question="57" data-merged=""><h2><span class="qv-number">Q57</span>When does a Feature need an NSID?</h2>
<h3>Answer</h3><p>It depends on whom the Feature affects. One that belongs to a namespace needs the NSID to name it, and one that belongs to the controller uses an NSID of 0. One that belongs to an NVM Set or Endurance Group also uses 0 and names the target in a field of its own.</p>
<h3>Why</h3><p>A table in the specification lists the scope of each Feature, and the controller reports it in a log.</p>
<h3>Easily confused</h3><p>With a wrong NSID, Set and Get do not always react alike.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/features/en/#figure-b466">Figure 466</a> (p. 457–459), §4.4 (p. 168–169), Figure 271 (p. 277); NVM Command Set 1.3 Figure 92 (p. 64)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-057">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-056" data-question="56" data-merged=""><h2><span class="qv-number">Q56</span>Why might Set Features be refused?</h2>
<h3>Answer</h3><p>Five reasons are common. The Feature is not supported, the value is illegal, it cannot be saved, it cannot be changed at present, or the NSID is wrong. Some Features may also be set only at a certain time and fail when sent too late.</p>
<h3>Why</h3><p>The status usually tells them apart. An unsupported Feature and an illegal value both give Invalid Field in Command, and the others have their own names.</p>
<h3>Easily confused</h3><p>Not saveable is different from not changeable. Changing only the current value may still succeed.</p>
<p class="qv-source">Read from: Base 2.4 Figure 554 (p. 519), <a href="/nvme/figure-reference/features/en/#figure-b464">Figure 464</a> (p. 457), §5.2.30.1 (p. 460), §4.4 (p. 169), <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 147)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-056">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-066" data-question="66" data-merged="63 68 299"><span class="qv-anchor" id="q-063"></span><span class="qv-anchor" id="q-068"></span><h2><span class="qv-number">Q66 · Q63 · Q68 · Q299</span>Set Features succeeded, so why might the value read back differ?</h2>
<h3>Answer</h3><p>There are three normal reasons. The controller adjusts the value to one it can provide, as with the Keep Alive time, which is rounded up. The value moves by itself, as with Timestamp. Or the amount granted differs from the request, as with the number of queues.</p>
<h3>Why</h3><p>Success means that the setting was applied, not that it equals the requested number.</p>
<h3>Easily confused</h3><p>Before comparing, check that both commands used the same Feature and target, and that Current was read.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.30.4 (p. 519), §5.2.30.1 (p. 459), Figure 481 (p. 471), Figure 480 (p. 470–471), <a href="/nvme/figure-reference/features/en/#figure-b473">Figure 473</a> (p. 466)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-066">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-055" data-question="55" data-merged="67 303"><span class="qv-anchor" id="q-067"></span><h2><span class="qv-number">Q55 · Q67 · Q303</span>What value does a Feature have after a reset or power loss?</h2>
<h3>Answer</h3><p>A saveable Feature returns to Saved, or to Default if nothing was saved. For one that cannot be saved, a table in the specification decides. Those marked persistent keep their value and the others return to Default.</p>
<h3>Why</h3><p>A Set Features that did not ask for saving changed only Current, so its effect is gone after a reset.</p>
<h3>Easily confused</h3><p>A setting shared by several controllers does not change because one of them is reset. Some Features also have rules of their own, such as Host Memory Buffer.</p>
<p class="qv-source">Read from: Base 2.4 Figure 126 (p. 167), Figure 127 (p. 168), <a href="/nvme/figure-reference/features/en/#figure-b466">Figure 466</a> (p. 457–459), <a href="/nvme/figure-reference/features/en/#figure-b464">Figure 464</a> (p. 457), §4.4 (p. 167)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-055">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-058" data-question="58" data-merged=""><h2><span class="qv-number">Q58</span>Why should some Features be set during initialization?</h2>
<h3>Answer</h3><p>Later steps depend on them. Number of Queues decides how many queues can be created, and I/O Command Set Profile decides which command sets can be used.</p>
<h3>Why</h3><p>Number of Queues has a strict order. Setting it after any I/O queue exists gives Command Sequence Error.</p>
<h3>Easily confused</h3><p>Arbitration has no such restriction. Changing it while commands are running mixes the old and new settings, so it too is best set early.</p>
<p class="qv-source">Read from: Base 2.4 §3.5.1 (p. 106), §5.2.30.1.5 (p. 465), §5.2.30.1.18 (p. 478–479), <a href="/nvme/figure-reference/features/en/#figure-b467">Figure 467</a> (p. 460)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-058">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-059" data-question="59" data-merged="288 289"><h2><span class="qv-number">Q59 · Q288 · Q289</span>What is interrupt coalescing, and is the setting always followed?</h2>
<h3>Answer</h3><p>After several commands finish, the controller may gather them and send one interrupt, so the host is interrupted less often. The cost is that the host may learn of them a little later.</p>
<h3>Why</h3><p>Interrupt Coalescing sets how many to gather and how long to wait. Interrupt Vector Configuration decides whether one vector takes part.</p>
<h3>Easily confused</h3><p>Both numbers are recommendations, and the controller may ignore them. Only the interrupt is delayed. The CQE is written as usual.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/features/en/#figure-b543">Figure 543</a> (p. 514–515), Figure 544 (p. 515); PCIe Transport 1.4 §3.5 (p. 13–14)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-059">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-060" data-question="60" data-merged=""><h2><span class="qv-number">Q60</span>Is turning off the write cache related to write atomicity?</h2>
<h3>Answer</h3><p>No. They answer two different questions. Volatile Write Cache concerns whether data reported as complete survives a power loss. Write Atomicity Normal concerns whether two overlapping writes can end up mixed.</p>
<h3>Why</h3><p>With the cache off, a completed write is safe from power loss, but a large write may still interleave with another.</p>
<h3>Easily confused</h3><p>Having a cache is different from using it. The current WCE tells which.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/features/en/#figure-b471">Figure 471</a> (p. 464–465), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 374); NVM Command Set 1.3 Figure 98 (p. 66–67), Figure 5 (p. 17)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-060">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-062" data-question="62" data-merged=""><h2><span class="qv-number">Q62</span>How do the three power and thermal Features differ?</h2>
<h3>Answer</h3><p>They differ in who decides and on what basis. With Power Management the host names the power state. With Autonomous Power State Transition (APST) the controller moves to a lower one by itself after an idle time. Host Controlled Thermal Management (HCTM) slows the controller down according to temperature.</p>
<h3>Why</h3><p>All three can be active at once, so a change of state does not always come from a host command.</p>
<h3>Easily confused</h3><p>HCTM exists to lower the temperature, not to save power.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/features/en/#figure-b468">Figure 468</a> (p. 460–461), <a href="/nvme/figure-reference/features/en/#figure-b475">Figure 475–477</a> (p. 468–469), <a href="/nvme/figure-reference/features/en/#figure-b482">Figure 482</a> (p. 472), Figure 741 (p. 670–671)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-062">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-342" data-question="342" data-merged=""><h2><span class="qv-number">Q342</span>How is a notice requested at a given temperature, and what is hysteresis for?</h2>
<h3>Answer</h3><p>Set a limit with Temperature Threshold, for too hot or for too cold. When a temperature reaches it, the warning in SMART is set and an asynchronous event may follow.</p>
<h3>Why</h3><p>A temperature hovering around the limit would switch the warning on and off. Hysteresis requires a few more degrees of change before the event counts as over.</p>
<h3>Easily confused</h3><p>It only notifies and does not cool anything. HCTM is the feature that makes the controller act.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.30.1.3 (p. 462–463), Figure 470 (p. 463–464), <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 221)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-342">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-064" data-question="64" data-merged=""><h2><span class="qv-number">Q64</span>Can the host tell the controller in advance how to handle errors?</h2>
<h3>Answer</h3><p>Yes, with three Features. Error Recovery limits the time spent on retries. Read Recovery Level sets how hard to try to recover the data. Host Behavior Support tells the controller which newer responses the host understands.</p>
<h3>Why</h3><p>A system with another copy usually prefers an early failure so that it can read the copy. With only one copy, it wants every effort made.</p>
<h3>Easily confused</h3><p>The time limit starts when recovery begins, not when the command is submitted.</p>
<p class="qv-source">Read from: NVM Command Set 1.3 Figure 97 (p. 66); Base 2.4 Figure 755 (p. 689–690), Figure 484–485 (p. 473), Figure 491 (p. 475–476)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-064">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-341" data-question="341" data-merged=""><h2><span class="qv-number">Q341</span>What is Host Behavior Support for, and what if it is never set?</h2>
<h3>Answer</h3><p>With it the host says: these newer behaviours I understand. The controller may use them only after being told.</p>
<h3>Why</h3><p>Some newer functions need the host to play along. An older host would not understand the new responses and might treat them as ordinary errors, so everything is off by default.</p>
<h3>Easily confused</h3><p>Without it the device still works and simply leaves those functions unused. It cannot be saved, so the host sets it again after every reset.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.30.1.15 (p. 475), Figure 491 (p. 475–477); NVM Command Set 1.3 §4.1.3.7 (p. 68–69)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-341">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-065" data-question="65" data-merged="171 172 173"><h2><span class="qv-number">Q65 · Q171 · Q172 · Q173</span>What kinds of namespace write protection exist, and do they survive a reset?</h2>
<h3>Answer</h3><p>There are three kinds, one that can be lifted, one that lasts until a power cycle, and one that is permanent. A controller reset lifts none of them, and a power cycle lifts only the second.</p>
<h3>Why</h3><p>Protection belongs to the namespace. Every controller attached to it must enforce it, not only the one that set it.</p>
<h3>Easily confused</h3><p>Reading still works. Commands that would change the contents fail, even if they name another namespace but would also affect this one.</p>
<p class="qv-source">Read from: Base 2.4 Figure 735 (p. 664), Figure 736 (p. 664), Figure 737 (p. 665–666), <a href="/nvme/figure-reference/maintenance/en/#figure-b541">Figure 541</a> (p. 512–513), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 375)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-065">Detailed explanation with figures (Chinese)</a></p>
</article>
<section class="qv-moved"><h2>Questions merged into other volumes</h2><ul><li id="q-061">Q61 → <a href="/nvme/question-bank/asynchronous-events/en/#q-088">Q88</a></li></ul></section>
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
