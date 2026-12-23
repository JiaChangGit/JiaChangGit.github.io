---
layout: post
title: "NVMe 自問自答題庫 · 命令、CQE 與執行順序"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/commands/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/commands.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/commands.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/commands/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">Admin 命令和 I/O 命令都用同一種格式送出，也用同一種格式回報。這一冊先看一筆命令和一筆 CQE 各寫了什麼，再看 Status 怎麼讀、欄位填錯時會怎樣。最後兩題談很多命令同時存在的情況：誰先開始、誰先完成。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-031"><span class="qv-number">Q31</span>一筆命令裡寫了哪些事？</a></li>
<li><a href="#q-034"><span class="qv-number">Q34</span>CQE 告訴 Host 哪些事？</a></li>
<li><a href="#q-035"><span class="qv-number">Q35</span>Status 怎麼讀？失敗後可以直接重送嗎？</a></li>
<li><a href="#q-032"><span class="qv-number">Q32</span>命令的內容填錯時，會得到什麼 Status？</a></li>
<li><a href="#q-338"><span class="qv-number">Q338</span>兩筆命令用了同一個 CID，會怎樣？</a></li>
<li><a href="#q-033"><span class="qv-number">Q33</span>NSID 填錯時，為什麼有兩種 Status？</a></li>
<li><a href="#q-038"><span class="qv-number">Q38</span>命令會照送出的順序完成嗎？</a></li>
<li><a href="#q-337"><span class="qv-number">Q337</span>Compare and Write 怎麼做到「先比再寫」中間不被插隊？</a></li>
<li><a href="#q-041"><span class="qv-number">Q41</span>很多個 SQ 都有命令時，controller 先處理哪一個？</a></li>
</ol></nav>
<article class="qv-question" id="q-031" data-question="31" data-merged=""><h2><span class="qv-number">Q31</span>一筆命令裡寫了哪些事？</h2>
<h3>答案</h3><p>要做什麼（Opcode）、對哪個 namespace 做（NSID）、資料在記憶體的哪裡（Data Pointer）、這次的細節（Command Dword 10～15），還有這一筆的編號（CID）。</p>
<h3>原因</h3><p>所有命令共用一種格式，controller 就能先用同樣的方式讀懂開頭，再依 Opcode 解讀後面的細節。</p>
<h3>容易搞混</h3><p>命令裡放的是資料的位置，不是資料本身。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b92">Figure 92</a>（139–140 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b93">Figure 93</a>（140–142 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-031">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-034" data-question="34" data-merged="37"><span class="qv-anchor" id="q-037"></span><h2><span class="qv-number">Q34 · Q37</span>CQE 告訴 Host 哪些事？</h2>
<h3>答案</h3><p>哪一筆命令結束了（SQID 加 CID）、結果如何（Status）、SQ 被取走到哪裡（SQHD），以及這筆結果是不是新的（Phase Tag）。</p>
<h3>原因</h3><p>命令不一定照順序完成，所以每筆結果都要自己說明是誰的。</p>
<h3>容易搞混</h3><p>CQE 放進 CQ，不代表 Host 已經看到。中斷只是提醒，沒有中斷時，CQE 還是在那裡。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b97">Figure 97</a>（144 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b98">Figure 98</a>（144 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b99">Figure 99</a>（145 頁）、§3.3.1（90 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-034">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-035" data-question="35" data-merged="36 98"><span class="qv-anchor" id="q-036"></span><h2><span class="qv-number">Q35 · Q36 · Q98</span>Status 怎麼讀？失敗後可以直接重送嗎？</h2>
<h3>答案</h3><p>先看 SCT 是哪一類，再看 SC 是哪一種，兩個都是 0 才是成功。能不能重送先看 DNR：1 表示同樣的命令再送仍會失敗，0 只表示有可能成功。</p>
<h3>原因</h3><p>同一個 SC 在不同的 SCT 裡意思不同，所以不能只看代碼。</p>
<h3>容易搞混</h3><p>More=1 是說 Error Information log 裡有更多說明，不是說錯誤更嚴重。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b101">Figure 101</a>（145–146 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b102">Figure 102</a>（146 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（147 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-035">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-032" data-question="32" data-merged="93"><h2><span class="qv-number">Q32 · Q93</span>命令的內容填錯時，會得到什麼 Status？</h2>
<h3>答案</h3><p>Opcode 不認得，是 Invalid Command Opcode。其他欄位的值不合法，通常是 Invalid Field in Command。CID 和未完成的命令重複，是 Command ID Conflict。</p>
<h3>原因</h3><p>錯的地方不同，Host 要改的也不同。Invalid Field in Command 是通用的答案，有更明確的 Status 時就不會用它。</p>
<h3>容易搞混</h3><p>保留的「欄位」和保留的「值」不一樣：前者填了東西，controller 可以不檢查；後者一定要回報錯誤。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（147 頁）、§1.4.1（3 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b92">Figure 92</a>（139–140 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-032">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-338" data-question="338" data-merged=""><h2><span class="qv-number">Q338</span>兩筆命令用了同一個 CID，會怎樣？</h2>
<h3>答案</h3><p>同一個 SQ 裡，如果前一筆還沒完成，controller 可能回報 Command ID Conflict，也可能沒有發現。</p>
<h3>原因</h3><p>CID 加上 SQ 的編號，才認得出一筆命令。重複之後，Host 收到 CQE 也分不出是哪一筆，可能放掉還在使用的記憶體。</p>
<h3>容易搞混</h3><p>不同 SQ 可以用相同的 CID；同一個 SQ 裡，前一筆完成之後也可以再用。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b92">Figure 92</a>（139 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（147 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b99">Figure 99</a>（145 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-338">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-033" data-question="33" data-merged=""><h2><span class="qv-number">Q33</span>NSID 填錯時，為什麼有兩種 Status？</h2>
<h3>答案</h3><p>編號超出範圍，是 Invalid Namespace or Format。編號在範圍內，但沒有接到這個 controller，是 Invalid Field in Command。</p>
<h3>原因</h3><p>規格把它們分別叫做 invalid 和 inactive。前者是編號本身不能用，後者是編號可以用，只是在這裡沒有對應的 namespace。</p>
<h3>容易搞混</h3><p>廣播值是另一回事。它代表所有 namespace，只有部分命令支援，不支援時也是 Invalid Field in Command。</p>
<p class="qv-source">答案來自：Base 2.4 §3.2.1（78 頁）、Figure 66（79 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b93">Figure 93</a>（140 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-033">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-038" data-question="38" data-merged="39"><span class="qv-anchor" id="q-039"></span><h2><span class="qv-number">Q38 · Q39</span>命令會照送出的順序完成嗎？</h2>
<h3>答案</h3><p>不一定。一般命令彼此獨立，controller 可以用任何順序處理，也可以用任何順序完成，同一個 SQ 裡也一樣。</p>
<h3>原因</h3><p>同時處理很多命令，才能有效利用儲存媒體。如果一定要照順序，快的命令就得等慢的。</p>
<h3>容易搞混</h3><p>需要先後順序時，由 Host 負責：等前一筆的 CQE 回來，再送下一筆。</p>
<p class="qv-source">答案來自：Base 2.4 §3.4.1（101 頁）、§3.4.4（102–103 頁）、§3.4.2（102 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-038">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-337" data-question="337" data-merged=""><h2><span class="qv-number">Q337</span>Compare and Write 怎麼做到「先比再寫」中間不被插隊？</h2>
<h3>答案</h3><p>把 Compare 和 Write 兩筆命令標成一組（fused），controller 會依序執行，中間不會夾進其他命令。</p>
<h3>原因</h3><p>比對相同才寫入。不同時 Write 會被中止，資料保持原樣，Host 就知道有人先改過了。</p>
<h3>容易搞混</h3><p>要防的如果是別台 Host，大小還不能超過 ACWU，也不能跨過原子邊界。</p>
<p class="qv-source">答案來自：Base 2.4 §3.4.2（102 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b92">Figure 92</a>（139–140 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（147 頁）；NVM Command Set 1.3 §2.1.3.1（14–15 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-337">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-041" data-question="41" data-merged="42 43"><span class="qv-anchor" id="q-042"></span><span class="qv-anchor" id="q-043"></span><h2><span class="qv-number">Q41 · Q42 · Q43</span>很多個 SQ 都有命令時，controller 先處理哪一個？</h2>
<h3>答案</h3><p>看 CC.AMS 選了哪一種仲裁。Round Robin 讓所有 SQ 平等輪流；加權的方式先處理 Admin，再處理 Urgent，最後由 High、Medium、Low 依權重分配。</p>
<h3>原因</h3><p>加權的方式讓 Host 可以把重要的工作排在前面。每個 controller 都支援 Round Robin，加權是選配。</p>
<h3>容易搞混</h3><p>SQ 的優先等級只有在選了加權時才有作用，用 Round Robin 時會被忽略。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 80（103 頁）、Figure 81（104 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b41">Figure 41</a>（61 頁）、Figure 577（530 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b467">Figure 467</a>（460 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-041">看詳細版的圖表和解說</a></p>
</article>
<section class="qv-moved"><h2>併到其他冊的題目</h2><ul><li id="q-040">Q40 → <a href="/nvme/question-bank/doorbells/zh-tw/#q-028">Q28</a></li></ul></section>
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
