---
layout: post
title: "NVMe 自問自答題庫 · PRP 與 SGL：告訴 controller 資料在哪裡"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/pointers/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/pointers.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/pointers.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/pointers/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">命令裡放不下資料，只能寫資料在記憶體的哪裡。寫法有兩種，PRP 以 memory page 為單位，SGL 以任意長度的區塊為單位。這一冊用圖說明兩種寫法怎麼指到資料，以及寫錯時會發生什麼事。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-276"><span class="qv-number">Q276</span>PRP2 有時候是資料，有時候是清單，怎麼分？</a></li>
<li><a href="#q-278"><span class="qv-number">Q278</span>資料很大時，PRP List 怎麼接下去？哪些位址要對齊？</a></li>
<li><a href="#q-281"><span class="qv-number">Q281</span>SGL 怎麼把散在各處的資料串起來？</a></li>
<li><a href="#q-283"><span class="qv-number">Q283</span>什麼時候用 PRP，什麼時候可以用 SGL？</a></li>
<li><a href="#q-354"><span class="qv-number">Q354</span>metadata 放在哪裡？和資料放一起或分開有什麼差別？</a></li>
<li><a href="#q-280"><span class="qv-number">Q280</span>資料的位址填錯了，會看到什麼錯誤？</a></li>
</ol></nav>
<article class="qv-question" id="q-276" data-question="276" data-merged="277"><span class="qv-anchor" id="q-277"></span><h2><span class="qv-number">Q276 · Q277</span>PRP2 有時候是資料，有時候是清單，怎麼分？</h2>
<h3>答案</h3><p>看資料跨過幾次 memory page 的邊界。沒有跨過，只用 PRP1；跨過一次，PRP2 是第二頁；跨過兩次以上，PRP2 是 PRP List 的位置。</p>
<h3>原因</h3><p>命令裡只有兩個位置可以放位址，所以短的資料直接寫，長的就改成寫一張清單。</p>
<h3>容易搞混</h3><p>要算的是跨頁次數，不是長度。同樣的長度，起點不在頁首時，可能多跨一頁。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b93">Figure 93</a>（141–142 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b110">Figure 110–111</a>（158 頁）、§4.3.1（159 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/pointers.html#q-276">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-278" data-question="278" data-merged="279"><span class="qv-anchor" id="q-279"></span><h2><span class="qv-number">Q278 · Q279</span>資料很大時，PRP List 怎麼接下去？哪些位址要對齊？</h2>
<h3>答案</h3><p>清單用完一個 memory page 還不夠時，最後一列不寫資料，改成寫下一頁清單的位置，一頁一頁接下去。</p>
<h3>原因</h3><p>清單每一列的大小固定，controller 可以直接跳到需要的那一列，不用從頭讀，所以能先搬後面的資料。</p>
<h3>容易搞混</h3><p>只有第一段資料和第一張清單可以從頁的中間開始。其他的 PRP 都要對齊頁首。</p>
<p class="qv-source">答案來自：Base 2.4 §4.3.1（158 頁）、Figure 112–113（159 頁）、§4.3.1（159 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b111">Figure 111</a>（158 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/pointers.html#q-278">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-281" data-question="281" data-merged=""><h2><span class="qv-number">Q281</span>SGL 怎麼把散在各處的資料串起來？</h2>
<h3>答案</h3><p>SGL 由一個個 descriptor 組成，每個寫著位址和長度。一段寫不完，就用這一段的最後一個 descriptor 指到下一段。</p>
<h3>原因</h3><p>指到下一段的有兩種。Segment 表示後面還有，Last Segment 表示下一段就是最後一段。</p>
<h3>容易搞混</h3><p>Last Segment 說的是「下一段」是最後，不是自己是最後。最後一段裡不能再有這兩種 descriptor。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 125（166 頁）、Figure 117（161–162 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b121">Figure 121–122</a>（163–164 頁）、Figure 120（163 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/pointers.html#q-281">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-283" data-question="283" data-merged=""><h2><span class="qv-number">Q283</span>什麼時候用 PRP，什麼時候可以用 SGL？</h2>
<h3>答案</h3><p>在 PCIe 上，Admin 命令一定用 PRP。I/O 命令可以選，但 controller 要先在 SGLS 說明支援 SGL，每筆命令再用 PSDT 標明用哪一種。</p>
<h3>原因</h3><p>兩種各有長處。PRP 每一列大小固定，容易跳著讀；SGL 一個 descriptor 可以描述任意長度，資料塊大而少時比較省。</p>
<h3>容易搞混</h3><p>支援 SGL 不表示每種都支援。對齊要求、Bit Bucket 這些，SGLS 還有各自的位元。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b92">Figure 92</a>（139–140 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（377–379 頁）、§4.3.2（160 頁）、§4.3.1（158 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/pointers.html#q-283">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-354" data-question="354" data-merged=""><h2><span class="qv-number">Q354</span>metadata 放在哪裡？和資料放一起或分開有什麼差別？</h2>
<h3>答案</h3><p>看 namespace 格式化時的選擇。一種是接在每個 LBA 的資料後面，一起傳；另一種是放在另一塊記憶體，用命令裡的 MPTR 指過去。</p>
<h3>原因</h3><p>兩種寫在媒體上的內容相同，差別在 Host 的記憶體怎麼排。放一起只要一個指標；分開放，資料的位址才會整齊。</p>
<h3>容易搞混</h3><p>不能每筆命令自己選。要換，得重新 Format。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 §2.1.6（22 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-n91">Figure 91</a>（63 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（86 頁）；Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b93">Figure 93</a>（140–141 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/pointers.html#q-354">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-280" data-question="280" data-merged="282 284 285"><span class="qv-anchor" id="q-282"></span><span class="qv-anchor" id="q-284"></span><span class="qv-anchor" id="q-285"></span><h2><span class="qv-number">Q280 · Q282 · Q284 · Q285</span>資料的位址填錯了，會看到什麼錯誤？</h2>
<h3>答案</h3><p>要看錯在哪裡。格式不對，會得到 PRP Offset Invalid 或 SGL 的幾種 Status。位址根本存取不到，會得到 Data Transfer Error。</p>
<h3>原因</h3><p>controller 只看得出寫法合不合規則，以及那個位址能不能存取。它不知道你原本想放在哪裡。</p>
<h3>容易搞混</h3><p>最危險的是位址合法、卻不是你要的那一個。命令會成功，資料則寫到別的地方。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（147–149 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b114">Figure 114</a>（161 頁）、§4.3.2（160 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b111">Figure 111</a>（158 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b212">Figure 212</a>（219 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/pointers.html#q-280">看詳細版的圖表和解說</a></p>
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
