---
layout: post
title: "NVMe 自問自答題庫 · 多個 controller 與虛擬化"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/virtualization/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/virtualization.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/virtualization.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/virtualization/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">一個 NVM subsystem 裡可以有好幾個 controller，用途有兩種：給 Host 多條路徑，或是分給多台虛擬機各自使用。這一冊先說明 primary 和 secondary controller 的關係、資源怎麼分、secondary 什麼時候能用、重設之後資源還在不在。後半談多條路徑：一個 controller 重設時，其他路徑會不會受影響，以及有好幾條路徑時，怎麼用 ANA 判斷該走哪一條。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-246"><span class="qv-number">Q246</span>Primary 和 secondary controller 是什麼關係？</a></li>
<li><a href="#q-254"><span class="qv-number">Q254</span>要把 queue 和中斷分給 secondary controller，資源怎麼分？</a></li>
<li><a href="#q-253"><span class="qv-number">Q253</span>Secondary controller 什麼時候能用？Online 和 Offline 差在哪？</a></li>
<li><a href="#q-255"><span class="qv-number">Q255</span>重設或斷電之後，分配好的資源還在嗎？</a></li>
<li><a href="#q-249"><span class="qv-number">Q249</span>一個 controller 重設了，其他路徑還能存取同一個 namespace 嗎？</a></li>
<li><a href="#q-252"><span class="qv-number">Q252</span>有好幾條路徑時，怎麼知道該走哪一條？</a></li>
</ol></nav>
<article class="qv-question" id="q-246" data-question="246" data-merged=""><h2><span class="qv-number">Q246</span>Primary 和 secondary controller 是什麼關係？</h2>
<h3>答案</h3><p>Primary controller 是支援 Virtualization Management 命令的 controller，一個 subsystem 可以有好幾個。Secondary controller 要靠 primary 分配資源。Host 對 primary 讀 Secondary Controller List，就看得到它底下有哪些 secondary。</p>
<h3>原因</h3><p>每個 secondary 必須和它的 primary 在同一個 domain。有 SR-IOV 時，PF 都是 primary，VF 都是 secondary。</p>
<h3>容易搞混</h3><p>規格建議只有 primary 支援特權動作，這是建議，不是必須。</p>
<p class="qv-source">答案來自：Base 2.4 §1.5.85（13 頁）、§1.5.95（13 頁）、§8.2.7（754 頁）、§8.2.7（755 頁）、Figure 361–362（403–404 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（352 頁）、§8.2.7（756 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/virtualization.html#q-246">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-254" data-question="254" data-merged=""><h2><span class="qv-number">Q254</span>要把 queue 和中斷分給 secondary controller，資源怎麼分？</h2>
<h3>答案</h3><p>資源分兩種類型：VQ 是一組 SQ 和 CQ，VI 是一個中斷 vector。可以分的叫 Flexible，由 primary 用 Virtualization Management 分給 secondary。固定屬於某個 controller 的叫 Private，不能調。</p>
<h3>原因</h3><p>分的時候 secondary 必須是 Offline。可分的總數和每個 secondary 的上限，看 Primary Controller Capabilities。</p>
<h3>容易搞混</h3><p>如果支援這兩種資源，要上線至少要有兩個 VQ，和 vector 0 的 VI。</p>
<p class="qv-source">答案來自：Base 2.4 §8.2.7（754–755 頁）、§8.2.7（755 頁）、§8.2.7（756–757 頁）、Figure 360（402–403 頁）、Figure 587–588（533–534 頁）、Figure 589（535 頁）、Figure 590（535 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/virtualization.html#q-254">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-253" data-question="253" data-merged=""><h2><span class="qv-number">Q253</span>Secondary controller 什麼時候能用？Online 和 Offline 差在哪？</h2>
<h3>答案</h3><p>Online 時，Host 可以使用 secondary，也可以啟用它。Offline 時不能使用，CSTS.CFS 必須是 1，除了 CSTS 之外，其他 controller 屬性都沒有定義。用 Virtualization Management 切換。</p>
<h3>原因</h3><p>資源只能在 Offline 時分配，所以流程是 Offline、分配、重設、Online。</p>
<h3>容易搞混</h3><p>Primary 被停用、重設或關機時，secondary 會自動變成 Offline。</p>
<p class="qv-source">答案來自：Base 2.4 §8.2.7（757 頁）、§8.2.7（757 頁）、§8.2.7（758 頁）、Figure 587（534 頁）、Figure 362（404 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/virtualization.html#q-253">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-255" data-question="255" data-merged=""><h2><span class="qv-number">Q255</span>重設或斷電之後，分配好的資源還在嗎？</h2>
<h3>答案</h3><p>Primary 自己的 Flexible 資源，規格寫明跨過斷電和重設都會保留。但新的分配要等下一次 Controller Level Reset 才生效，而且 Controller Reset（清除 CC.EN）不算。</p>
<h3>原因</h3><p>Secondary 要看狀態。照規格字面，Online 變成 Offline 時，Flexible 資源都會移除。</p>
<h3>容易搞混</h3><p>Secondary 的資源在斷電之後有沒有保留，規格這幾節沒有寫。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 587（534 頁）、§8.2.7（757 頁）、§8.2.7（757–758 頁）、Figure 360（402–403 頁）、§5.2.24（444 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/virtualization.html#q-255">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-249" data-question="249" data-merged=""><h2><span class="qv-number">Q249</span>一個 controller 重設了，其他路徑還能存取同一個 namespace 嗎？</h2>
<h3>答案</h3><p>要看是哪一種重設。規格的範例是兩個 controller 各有獨立的 PCIe port，一個 port 重設，只影響那個 controller，另一個 controller 和共享 namespace 都不受影響。</p>
<h3>原因</h3><p>NVM Subsystem Reset 不同，範圍內的所有 controller 都會做 Controller Level Reset。有多個 domain 時，範圍可能是一個 domain，也可能是全部。</p>
<h3>容易搞混</h3><p>走網路的 NVMe over Fabrics 還有 Cross-Controller Reset 命令，可以讓別的 controller 重設，所以不能一律說只影響自己。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 21（36 頁）、§3.7.1（120–121 頁）、§3.7.2（122 頁）、§5.4.1（535 頁）、§2.4.1（36 頁）、§8.2.7（757–758 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/virtualization.html#q-249">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-252" data-question="252" data-merged=""><h2><span class="qv-number">Q252</span>有好幾條路徑時，怎麼知道該走哪一條？</h2>
<h3>答案</h3><p>看 ANA。每個 controller 對每個 ANA Group 有一個狀態，Host 用 Asymmetric Namespace Access log 讀。Optimized 最好；Non-Optimized 可以用，可能比較慢；Inaccessible 和 Persistent Loss 不能存取資料。</p>
<h3>原因</h3><p>同一個 namespace 從不同 controller 看，條件可能不一樣，所以規格建議 Host 選路徑時要考慮。</p>
<h3>容易搞混</h3><p>Change 是轉換中。Persistent Loss 不會再轉到別的狀態。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.1（578 頁）、§8.1.1（581 頁）、§8.1.1（582 頁）、§8.1.1（582–583 頁）、Figure 230–231（242–244 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（363 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（341 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/virtualization.html#q-252">看詳細版的圖表和解說</a></p>
</article>
<section class="qv-moved"><h2>併到其他冊的題目</h2><ul><li id="q-247">Q247 → <a href="/nvme/question-bank/namespace-management/zh-tw/#q-170">Q170</a></li><li id="q-248">Q248 → <a href="/nvme/question-bank/namespace-management/zh-tw/#q-160">Q160</a></li><li id="q-250">Q250 → <a href="/nvme/question-bank/initialization/zh-tw/#q-008">Q8</a></li><li id="q-251">Q251 → <a href="/nvme/question-bank/namespace-management/zh-tw/#q-167">Q167</a></li></ul></section>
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
