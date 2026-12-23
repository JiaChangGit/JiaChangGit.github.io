---
layout: post
title: "NVMe 圖表判讀與情境練習 · 命令格式、資料指標與完成狀態"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/command/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-quick-reference/command.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="系列與版本"><a href="/nvme/figure-reference/zh-tw/">圖表總索引</a><a href="/DOCS/nvme-quick-reference/command.html">詳細版（主圖和解說）</a><a href="/nvme/figure-reference/command/en/">English</a><a href="/nvme/question-bank/zh-tw/">題庫</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 圖表判讀與情境練習 · 重點版</p><p class="qv-intro">一筆命令出問題時，手上通常只有一段 SQE 和一段 CQE。這一冊練習把它們對到正確的圖：先確認是哪一筆命令，再看 Status 屬於哪一張錯誤表，最後才去查欄位和位址。</p><p class="qv-note">頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="exercises" aria-label="本冊情境"><ol>
<li><a href="#exercise-command-01"><span class="qv-number">情境 1</span>同一個 CID 出現兩次，是重複完成嗎？</a></li>
<li><a href="#exercise-command-02"><span class="qv-number">情境 2</span>Invalid Field in Command，到底是哪個欄位填錯？</a></li>
<li><a href="#exercise-command-03"><span class="qv-number">情境 3</span>PRP2 這個位址，指到的是資料還是清單？</a></li>
<li><a href="#exercise-command-04"><span class="qv-number">情境 4</span>SGL 的位址都正確，為什麼還是說長度不對？</a></li>
<li><a href="#exercise-command-05"><span class="qv-number">情境 5</span>一份 log 要分段讀，長度和起點要看哪裡？</a></li>
<li><a href="#exercise-command-06"><span class="qv-number">情境 6</span>Effects log 說這個命令會改 namespace，表示剛才改過了嗎？</a></li>
<li><a href="#figure-index"><span class="qv-number">速查</span>本冊其他圖表</a></li>
</ol></nav>
<article class="qv-question" id="exercise-command-01" data-situation="command-01"><span class="qv-anchor" id="figure-b99"></span><span class="qv-anchor" id="figure-b98"></span><span class="qv-anchor" id="figure-b92"></span><span class="qv-anchor" id="figure-b97"></span><h2><span class="qv-number">情境 1</span>同一個 CID 出現兩次，是重複完成嗎？</h2>
<h3>答案</h3><p>不一定。CID 只在同一個 SQ 裡不能重複，所以要把 SQID 和 CID 一起看，才認得出是哪一筆命令。</p>
<h3>看哪張圖</h3><p>先看 CQE 的 Phase Tag，確認這一格是新的；再從同一個 CQE 讀 SQID 和 CID，回去找當時的 SQE。</p>
<h3>容易讀錯</h3><p>Phase Tag 不對的那一格，是上一輪留下來的內容，不能當成新的完成。</p>
<p class="qv-source">圖表：Base 2.4 Figure 99（145 頁）、Figure 98（144 頁）、Figure 99（145 頁）、Figure 92（139–140 頁）、Figure 97（144 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/command.html#exercise-command-01">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-command-02" data-situation="command-02"><span class="qv-anchor" id="figure-b101"></span><span class="qv-anchor" id="figure-b102"></span><span class="qv-anchor" id="figure-b103"></span><span class="qv-anchor" id="figure-b93"></span><h2><span class="qv-number">情境 2</span>Invalid Field in Command，到底是哪個欄位填錯？</h2>
<h3>答案</h3><p>CQE 只說有欄位填錯，沒有說是哪一個。位置寫在 Error Information log 的 Parameter Error Location。</p>
<h3>看哪張圖</h3><p>先用 Figure 101 和 102 確認是哪一類錯誤，再到 Figure 212 找 SQID 和 CID 相同的那一筆，讀出 byte 和 bit，最後對回 SQE。</p>
<h3>容易讀錯</h3><p>找到的是位置，不是答案。那個位置是什麼欄位，要看這筆命令自己的格式。</p>
<p class="qv-source">圖表：Base 2.4 Figure 101（145–146 頁）、Figure 102（146 頁）、Figure 103（147 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b212">Figure 212</a>（218–219 頁）、Figure 93（140–142 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/command.html#exercise-command-02">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-command-03" data-situation="command-03"><span class="qv-anchor" id="figure-b111"></span><span class="qv-anchor" id="figure-b113"></span><h2><span class="qv-number">情境 3</span>PRP2 這個位址，指到的是資料還是清單？</h2>
<h3>答案</h3><p>看這筆資料總共跨過幾個記憶體頁。兩頁以內，PRP2 直接指到第二頁的資料；超過兩頁，它指到一份清單。</p>
<h3>看哪張圖</h3><p>頁有多大看 Figure 41 的 MPS，第一頁從哪裡開始看 PRP1 的 offset（Figure 111），清單的樣子看 Figure 113。</p>
<h3>容易讀錯</h3><p>SQE 裡沒有欄位說明 PRP2 是哪一種，要自己算跨了幾頁。</p>
<p class="qv-source">圖表：Base 2.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b41">Figure 41</a>（61 頁）、Figure 111（158 頁）、<a href="#figure-b93">Figure 93</a>（141–142 頁）、Figure 113（159 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/command.html#exercise-command-03">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-command-04" data-situation="command-04"><span class="qv-anchor" id="figure-b116"></span><span class="qv-anchor" id="figure-b119"></span><span class="qv-anchor" id="figure-b121"></span><span class="qv-anchor" id="figure-b114"></span><h2><span class="qv-number">情境 4</span>SGL 的位址都正確，為什麼還是說長度不對？</h2>
<h3>答案</h3><p>位址只說資料放在哪裡，長度才說能放多少。把所有 Data Block 的長度加起來，要剛好夠這筆命令用。</p>
<h3>看哪張圖</h3><p>先用 Figure 116 看描述子的種類，再用 Figure 119 讀 Data Block 的長度。Segment 的長度（Figure 121）是清單自己的大小，不能加進去。</p>
<h3>容易讀錯</h3><p>加總的時候把清單的大小也算進去，缺少的資料就會被蓋住，看不出來。</p>
<p class="qv-source">圖表：Base 2.4 Figure 116（161 頁）、Figure 119（162–163 頁）、Figure 121（163 頁）、Figure 114（161 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/command.html#exercise-command-04">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-command-05" data-situation="command-05"><h2><span class="qv-number">情境 5</span>一份 log 要分段讀，長度和起點要看哪裡？</h2>
<h3>答案</h3><p>長度分成兩半，放在兩個 Dword；起點又在另外兩個 Dword。三張圖要一起看。</p>
<h3>看哪張圖</h3><p>長度的低半部在 Figure 204，高半部在 Figure 205。起點在 Log Page Offset，是位置還是編號，看 Figure 208 的 OT。</p>
<h3>容易讀錯</h3><p>長度的單位是 Dword，而且從 0 開始算。有些 log 還有自己的規則，不能全部照這套算。</p>
<p class="qv-source">圖表：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b204">Figure 204</a>（213 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b205">Figure 205</a>（214 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b208">Figure 208</a>（214–215 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b232">Figure 232</a>（246 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/command.html#exercise-command-05">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-command-06" data-situation="command-06"><h2><span class="qv-number">情境 6</span>Effects log 說這個命令會改 namespace，表示剛才改過了嗎？</h2>
<h3>答案</h3><p>不是。這份 log 說的是「這種命令做了之後可能影響什麼」，不是「剛才發生了什麼」。</p>
<h3>看哪張圖</h3><p>能力看 Figure 217 的 CSUPP 和 NIC；有沒有真的改變，要看那一筆命令的 Status，再重新讀 Identify 的清單。</p>
<h3>容易讀錯</h3><p>看到 NIC 就把 namespace 數量加一，遇到刪除或失敗的命令就會算錯。</p>
<p class="qv-source">圖表：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b217">Figure 217</a>（229 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b217">Figure 217</a>（229 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b336">Figure 336</a>（338–339 頁）、<a href="#figure-b101">Figure 101</a>（146 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/command.html#exercise-command-06">看詳細版的主圖和解說</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>本冊其他圖表</h2><p>上面的情境沒有打開這幾張，但查詢時常會翻到。</p><ul class="qv-figures"><li id="figure-b104"><span class="qv-number">Base 2.4 Figure 104</span> 命令專屬的錯誤<br>命令專屬的錯誤。同一個代碼在不同命令可能是不同的意思，查之前先確認是哪一筆命令。 （151–152 頁）</li><li id="figure-b107"><span class="qv-number">Base 2.4 Figure 107</span> 媒體和資料完整性的錯誤<br>媒體和資料完整性的錯誤：讀不出來、寫不進去、保護資訊檢查失敗。 （154–155 頁）</li><li id="figure-b110"><span class="qv-number">Base 2.4 Figure 110</span> PRP：頁的位址和 offset<br>一個 PRP 怎麼分成頁的位址和頁內的 offset。分界跟 CC.MPS 選的頁大小有關。 （158 頁）</li><li id="figure-b122"><span class="qv-number">Base 2.4 Figure 122</span> SGL Last Segment：指到最後一段清單<br>最後一段清單的描述子。它仍然指到清單，不是指到資料。 （164 頁）</li><li id="figure-n18"><span class="qv-number">NVM Command Set 1.3 Figure 18</span> NVM Command Set 補充的通用錯誤<br>NVM Command Set 補充的通用錯誤，例如 LBA 超出範圍、容量用完。 （25 頁）</li><li id="figure-n19"><span class="qv-number">NVM Command Set 1.3 Figure 19</span> NVM Command Set 的命令專屬錯誤<br>NVM Command Set 的命令專屬錯誤，Copy 的限制大多在這裡。 （25 頁）</li><li id="figure-n20"><span class="qv-number">NVM Command Set 1.3 Figure 20</span> NVM Command Set 補充的媒體錯誤<br>NVM Command Set 補充的媒體錯誤：Compare 不相同，以及讀到已經 deallocate 或沒寫過的區塊。 （26 頁）</li></ul></section>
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
