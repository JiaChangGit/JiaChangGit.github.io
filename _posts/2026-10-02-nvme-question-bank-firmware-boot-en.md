---
layout: post
title: "NVMe Self-Study Bank · Firmware update and Boot Partitions"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/firmware-boot/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/firmware-boot.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/firmware-boot/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">A firmware update has three steps, download, commit and activation, and each can go wrong in the field. This volume starts from what gets reported: which slot information to read, the rules for downloaded pieces, how to choose a Commit Action, and what the device does after a power loss or a failed load. The last two questions cover Boot Partitions, which are updated with the same commands as controller firmware but serve another purpose.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-136"><span class="qv-number">Q136</span>Before updating, how do you learn the slot count, which slot is writable and which is running?</a></li>
<li><a href="#q-137"><span class="qv-number">Q137</span>If a download comes in several pieces, what happens when one is missing or two overlap?</a></li>
<li><a href="#q-139"><span class="qv-number">Q139</span>How is the Firmware Commit action chosen, and how does immediate activation differ from waiting for a reset?</a></li>
<li><a href="#q-144"><span class="qv-number">Q144</span>Firmware Commit reported success, so why is the version still the old one?</a></li>
<li><a href="#q-142"><span class="qv-number">Q142</span>What does the device do if power fails mid-update, or the new firmware fails to load?</a></li>
<li><a href="#q-141"><span class="qv-number">Q141</span>When firmware activates without a reset, what does the host see and what must it check afterwards?</a></li>
<li><a href="#q-146"><span class="qv-number">Q146</span>What is a Boot Partition, and how does it differ from a firmware update?</a></li>
<li><a href="#q-147"><span class="qv-number">Q147</span>How do you avoid ending up unable to boot when updating a Boot Partition?</a></li>
</ol></nav>
<article class="qv-question" id="q-136" data-question="136" data-merged=""><h2><span class="qv-number">Q136</span>Before updating, how do you learn the slot count, which slot is writable and which is running?</h2>
<h3>Answer</h3><p>The slot count and whether slot 1 is writable come from FRMW in Identify Controller. Which slot is running and which one the next reset will use come from CAFS and NAFS in the Firmware Slot Information log.</p>
<h3>Why</h3><p>One way to see it: capabilities are fixed facts about the controller, so they sit in Identify, while the position of an update changes and sits in a log.</p>
<h3>Easily confused</h3><p>FR names only the running version, not what each slot holds.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 354), <a href="/nvme/figure-reference/maintenance/en/#figure-b215">Figure 215</a> (p. 226), <a href="/nvme/figure-reference/maintenance/en/#figure-b215">Figure 215</a> (p. 226), <a href="/nvme/figure-reference/maintenance/en/#figure-b187">Figure 187</a> (p. 203), Figure 189 (p. 204)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-136">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-137" data-question="137" data-merged="138"><span class="qv-anchor" id="q-138"></span><h2><span class="qv-number">Q137 · Q138</span>If a download comes in several pieces, what happens when one is missing or two overlap?</h2>
<h3>Answer</h3><p>Each piece states its range of the image with OFST and NUMD. Pieces may arrive out of order, but the piece at the start must have offset 0. The host should keep ranges from overlapping and should follow FWUG.</p>
<h3>Why</h3><p>One way to see it: Download only places the pieces, and whether the whole image is sound is judged at Commit. A gap, an overlap, or a start other than 0 makes the image invalid.</p>
<h3>Easily confused</h3><p>Aborting a download is something the controller may do, not always: it may return Overlapping Range for an overlap, and Invalid Field in Command when FWUG is not followed.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/maintenance/en/#figure-b191">Figure 191</a> (p. 205–206), Figure 193 (p. 205–206), §3.11 (p. 135), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 359), Figure 189 (p. 204)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-137">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-139" data-question="139" data-merged="140"><span class="qv-anchor" id="q-140"></span><h2><span class="qv-number">Q139 · Q140</span>How is the Firmware Commit action chosen, and how does immediate activation differ from waiting for a reset?</h2>
<h3>Answer</h3><p>Four actions apply to firmware: store in a slot only; store and activate at the next reset; activate the image already in a slot, again at the next reset; store and activate at once.</p>
<h3>Why</h3><p>With immediate activation the Commit completes only after activation ends. With the reset route, after a successful Commit any Controller Level Reset activates the image, unless the Status asks for another kind.</p>
<h3>Easily confused</h3><p>Immediate activation may not succeed. A controller with FAWR cleared needs a reset to change firmware, so a successful Commit may mean only that the image is stored.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/maintenance/en/#figure-b187">Figure 187</a> (p. 203), Figure 189 (p. 204–205), §3.11 (p. 136–137), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 354), §5.2.9 (p. 204)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-139">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-144" data-question="144" data-merged="305"><h2><span class="qv-number">Q144 · Q305</span>Firmware Commit reported success, so why is the version still the old one?</h2>
<h3>Answer</h3><p>First check the action the Commit used: an action that only stores never changes the version. Then read NAFS in the Firmware Slot Information log. A non-zero value means a slot is waiting for the next reset.</p>
<h3>Why</h3><p>Next read the Status of that Commit. When it asks for a Conventional Reset or an NVM Subsystem Reset, a lighter reset does not activate the image; when it asks for a Controller Level Reset, the next Controller Level Reset does.</p>
<h3>Easily confused</h3><p>Only then consider a failed load. If the new image cannot be loaded, the controller falls back to the old one and reports a Firmware Image Load Error.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/maintenance/en/#figure-b187">Figure 187</a> (p. 203), <a href="/nvme/figure-reference/maintenance/en/#figure-b215">Figure 215</a> (p. 226), Figure 189 (p. 204), §3.11 (p. 137), Figure 153 (p. 185), §3.11 (p. 137)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-144">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-142" data-question="142" data-merged="143"><span class="qv-anchor" id="q-143"></span><h2><span class="qv-number">Q142 · Q143</span>What does the device do if power fails mid-update, or the new firmware fails to load?</h2>
<h3>Answer</h3><p>If a reset comes after a download and before the Commit completes, all downloaded pieces are discarded and the download starts over. When a load fails, the controller shall revert to the most recently activated slot, or to the read-only baseline image if there is one, and report a Firmware Image Load Error.</p>
<h3>Why</h3><p>If the controller enters D3cold after a Commit is submitted and before it completes, it may resume with either the old image or the newly activated one.</p>
<h3>Easily confused</h3><p>The text speaks of a reset. It does not say whether a power loss leaves pieces behind.</p>
<p class="qv-source">Read from: Base 2.4 §3.11 (p. 137), §3.11 (p. 137), §3.11 (p. 137), Figure 153 (p. 185), §5.2.10 (p. 205–206)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-142">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-141" data-question="141" data-merged="145"><span class="qv-anchor" id="q-145"></span><h2><span class="qv-number">Q141 · Q145</span>When firmware activates without a reset, what does the host see and what must it check afterwards?</h2>
<h3>Answer</h3><p>The Commit stays in progress until activation ends. When the controller starts to activate, and if Firmware Activation Notices is enabled, each affected controller sends Firmware Activation Starting. During this time the controller pauses commands and CSTS.PP is 1.</p>
<h3>Why</h3><p>One way to see it: the pause has a limit, and MTFA states it. An activation that would take longer is not carried out.</p>
<h3>Easily confused</h3><p>The event says that activation is starting, not that it succeeded.</p>
<p class="qv-source">Read from: Base 2.4 §3.11 (p. 136), Figure 155 (p. 186), <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 64), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 357), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 364), Figure 474 (p. 468)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-141">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-146" data-question="146" data-merged="148"><span class="qv-anchor" id="q-148"></span><h2><span class="qv-number">Q146 · Q148</span>What is a Boot Partition, and how does it differ from a firmware update?</h2>
<h3>Answer</h3><p>A Boot Partition is an optional storage area that the host can read without creating queues or enabling the controller. It holds the earliest code needed to boot. A controller that supports it has two Boot Partitions of equal size.</p>
<h3>Why</h3><p>They share the same commands as a firmware update, but the contents differ: the controller runs its own firmware, while a Boot Partition holds data for the host to read.</p>
<h3>Easily confused</h3><p>A firmware update does not modify a Boot Partition.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.3 (p. 586), §8.1.3 (p. 587), <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 56), Figure 49 (p. 69), §5.2.10 (p. 205), <a href="/nvme/figure-reference/maintenance/en/#figure-b187">Figure 187</a> (p. 203)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-146">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-147" data-question="147" data-merged=""><h2><span class="qv-number">Q147</span>How do you avoid ending up unable to boot when updating a Boot Partition?</h2>
<h3>Answer</h3><p>Use the two Boot Partitions in turn: write one, read it back to verify, and only then mark it active with a Commit. Verifying before marking is a recommendation.</p>
<h3>Why</h3><p>The reason is that an error in the middle can leave the old contents, the new contents, or a mixture. One way to see it: while the active one stays untouched, boot still has a usable copy.</p>
<h3>Easily confused</h3><p>Writes are protected: unlock before writing and lock again afterwards.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.3 (p. 587–588), §8.1.3 (p. 588), <a href="/nvme/figure-reference/maintenance/en/#figure-b187">Figure 187</a> (p. 203), Figure 681 (p. 590), Figure 189 (p. 205), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 348)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-147">Detailed explanation with figures (Chinese)</a></p>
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
