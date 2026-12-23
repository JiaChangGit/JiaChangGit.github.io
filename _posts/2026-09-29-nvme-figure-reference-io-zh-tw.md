---
layout: post
title: "NVMe 圖表判讀與情境練習 · I/O 命令與資料完整性"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/io/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-quick-reference/io.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="系列與版本"><a href="/nvme/figure-reference/zh-tw/">圖表總索引</a><a href="/DOCS/nvme-quick-reference/io.html">詳細版（主圖和解說）</a><a href="/nvme/figure-reference/io/en/">English</a><a href="/nvme/question-bank/zh-tw/">題庫</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 圖表判讀與情境練習 · 重點版</p><p class="qv-intro">寫入成功、不怕斷電、不會寫一半、資料沒有壞，是四件不同的事，也寫在不同的圖裡。這一冊練習把問題對到正確的那一張。</p><p class="qv-note">頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="exercises" aria-label="本冊情境"><ol>
<li><a href="#exercise-io-01"><span class="qv-number">情境 1</span>AWUN 看起來夠大，斷電時也不會只寫一半嗎？</a></li>
<li><a href="#exercise-io-02"><span class="qv-number">情境 2</span>NAWUPF 是 0，表示斷電時完全沒有保證嗎？</a></li>
<li><a href="#exercise-io-03"><span class="qv-number">情境 3</span>長度一樣的兩筆寫入，為什麼只有一筆有原子性的保證？</a></li>
<li><a href="#exercise-io-04"><span class="qv-number">情境 4</span>寫入成功了，要怎麼確認斷電後還在？</a></li>
<li><a href="#exercise-io-05"><span class="qv-number">情境 5</span>兩筆寫入都設了 FUA，為什麼還要自己排順序？</a></li>
<li><a href="#exercise-io-06"><span class="qv-number">情境 6</span>PRACT 設成 1，Host 還要準備 metadata 嗎？</a></li>
<li><a href="#exercise-io-07"><span class="qv-number">情境 7</span>Deallocate 之後讀到的不是 0，是不是失敗了？</a></li>
<li><a href="#figure-index"><span class="qv-number">速查</span>本冊其他圖表</a></li>
</ol></nav>
<article class="qv-question" id="exercise-io-01" data-situation="io-01"><span class="qv-anchor" id="figure-n4"></span><span class="qv-anchor" id="figure-n71"></span><h2><span class="qv-number">情境 1</span>AWUN 看起來夠大，斷電時也不會只寫一半嗎？</h2>
<h3>答案</h3><p>不能這樣推。AWUN 是正常運作時的保證，斷電時的保證是另一個欄位 AWUPF，通常比較小。</p>
<h3>看哪張圖</h3><p>兩個欄位的意思看 NVM Command Set 的 Figure 4。先看 namespace 有沒有自己的值（Figure 123），沒有才用 controller 的。</p>
<h3>容易讀錯</h3><p>寫入超過 AWUPF，不代表一定會寫一半，只是沒有保證。</p>
<p class="qv-source">圖表：NVM Command Set 1.3 Figure 4（15–16 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（85 頁）、Figure 71（54 頁）；Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（374 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-01">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-io-02" data-situation="io-02"><h2><span class="qv-number">情境 2</span>NAWUPF 是 0，表示斷電時完全沒有保證嗎？</h2>
<h3>答案</h3><p>不是。namespace 的這個欄位是 0，表示「沒有另外規定，沿用 controller 的 AWUPF」。</p>
<h3>看哪張圖</h3><p>先看 Figure 123 的 NSABP，確定 namespace 的欄位有效；再看 NAWUPF 是不是 0；是 0 就回到 Identify Controller 的 AWUPF。</p>
<h3>容易讀錯</h3><p>controller 的 AWUPF 是 0 時，意思又不一樣：它從 0 開始算，0 就是一個 LBA。</p>
<p class="qv-source">圖表：NVM Command Set 1.3 <a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（85 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（88 頁）、<a href="#figure-n4">Figure 4</a>（15–16 頁）；Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（374 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-02">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-io-03" data-situation="io-03"><span class="qv-anchor" id="figure-n8"></span><h2><span class="qv-number">情境 3</span>長度一樣的兩筆寫入，為什麼只有一筆有原子性的保證？</h2>
<h3>答案</h3><p>因為另一筆跨過了邊界。有些 namespace 每隔固定的距離有一條線，一筆寫入跨過它，就不保證是一個整體。</p>
<h3>看哪張圖</h3><p>邊界的大小和起點看 Figure 123 的 NABSN、NABSPF 和 NABO，Figure 8 用圖說明哪些寫入會跨過。</p>
<h3>容易讀錯</h3><p>所以長度要比，起點也要比。</p>
<p class="qv-source">圖表：NVM Command Set 1.3 <a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（88–89 頁）、Figure 8（19 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（85 頁）、<a href="#figure-n4">Figure 4</a>（15–16 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-03">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-io-04" data-situation="io-04"><h2><span class="qv-number">情境 4</span>寫入成功了，要怎麼確認斷電後還在？</h2>
<h3>答案</h3><p>先看有沒有開啟會揮發的寫入快取。有，就要看這筆寫入有沒有設 FUA，或之後有沒有成功的 Flush。</p>
<h3>看哪張圖</h3><p>能力看 Identify 的 VWC，現在有沒有開看 Figure 471 的 WCE，FUA 看 Figure 71。</p>
<h3>容易讀錯</h3><p>成功的 CQE 沒有說資料在快取還是媒體。兩種都有可能，不能只挑一種說。</p>
<p class="qv-source">圖表：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（374 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b471">Figure 471</a>（465 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b346">Figure 346</a>（391 頁）、§7.2（567 頁）；NVM Command Set 1.3 <a href="#figure-n71">Figure 71</a>（54 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-04">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-io-05" data-situation="io-05"><h2><span class="qv-number">情境 5</span>兩筆寫入都設了 FUA，為什麼還要自己排順序？</h2>
<h3>答案</h3><p>FUA 只管自己這一筆：完成之前要寫進媒體。兩筆誰先完成，FUA 沒有規定，同一個 SQ 的先後也沒有。</p>
<h3>看哪張圖</h3><p>FUA 的意思看 Figure 71，順序的規則看 NVM Command Set 的 §2.1.2。</p>
<h3>容易讀錯</h3><p>要讓資料比索引先保存，就先送資料，等它成功，再送索引。</p>
<p class="qv-source">圖表：NVM Command Set 1.3 <a href="#figure-n71">Figure 71</a>（54 頁）、§2.1.2（14 頁）、<a href="#figure-n4">Figure 4</a>（15–16 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-05">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-io-06" data-situation="io-06"><span class="qv-anchor" id="figure-n174"></span><span class="qv-anchor" id="figure-n175"></span><span class="qv-anchor" id="figure-n154"></span><h2><span class="qv-number">情境 6</span>PRACT 設成 1，Host 還要準備 metadata 嗎？</h2>
<h3>答案</h3><p>看 metadata 有多大。剛好等於保護資訊的大小時，controller 會自己產生，Host 不用傳；比它大時，Host 還是要傳整份 metadata。</p>
<h3>看哪張圖</h3><p>metadata 多大看 Figure 125 的 MS，寫入時的處理看 Figure 174，讀取看 Figure 175。</p>
<h3>容易讀錯</h3><p>PRACT 決定誰處理保護資訊，不是「metadata 少傳一點」的開關。</p>
<p class="qv-source">圖表：NVM Command Set 1.3 <a href="/nvme/figure-reference/identify/zh-tw/#figure-n125">Figure 125</a>（94 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-n128">Figure 128</a>（102 頁）、Figure 174（143 頁）、Figure 175（145 頁）、Figure 154（130 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-06">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-io-07" data-situation="io-07"><span class="qv-anchor" id="figure-n47"></span><h2><span class="qv-number">情境 7</span>Deallocate 之後讀到的不是 0，是不是失敗了？</h2>
<h3>答案</h3><p>不一定。讀出來是什麼，由裝置回報。可能全部是 0，可能全部是 1，也可能沒有固定的值。</p>
<h3>看哪張圖</h3><p>看 Figure 123 的 DLFEAT。另外看 Error Recovery 的 DULBE，它開啟時，讀取這種區塊會得到錯誤，而不是資料。</p>
<h3>容易讀錯</h3><p>讀到什麼，都不能證明舊資料已經安全清除。</p>
<p class="qv-source">圖表：NVM Command Set 1.3 <a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（88 頁）、Figure 47（45 頁）、§4.1.3.3（66 頁）；Base 2.4 <a href="/nvme/figure-reference/features/zh-tw/#figure-b198">Figure 198</a>（210 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-07">看詳細版的主圖和解說</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>本冊其他圖表</h2><p>上面的情境沒有打開這幾張，但查詢時常會翻到。</p><ul class="qv-figures"><li id="figure-n22"><span class="qv-number">NVM Command Set 1.3 Figure 22</span> I/O 命令的編號<br>I/O 命令的編號表。先確認是哪個 command set，同一個編號在別的 command set 是另一種命令。 （27 頁）</li><li id="figure-n53"><span class="qv-number">NVM Command Set 1.3 Figure 53</span> Read 的起點<br>Read 從哪個 LBA 開始，分成兩個 Dword。 （49 頁）</li><li id="figure-n54"><span class="qv-number">NVM Command Set 1.3 Figure 54</span> Read 的長度和選項<br>Read 的選項：NLB 是讀幾個 LBA（從 0 開始算），還有 FUA 和保護資訊的檢查。 （49 頁）</li><li id="figure-n70"><span class="qv-number">NVM Command Set 1.3 Figure 70</span> Write 的起點<br>Write 從哪個 LBA 開始。它是 LBA，不是記憶體位址。 （54 頁）</li><li id="figure-n39"><span class="qv-number">NVM Command Set 1.3 Figure 39</span> Copy 來源的格式<br>Copy 的來源描述有好幾種格式。看能不能指定別的 namespace，以及保護資訊用哪一種。 （32 頁）</li><li id="figure-n83"><span class="qv-number">NVM Command Set 1.3 Figure 83</span> Write Zeroes 的選項<br>Write Zeroes 的選項：多長、要不要同時 deallocate、要不要整個 namespace。 （59–60 頁）</li><li id="figure-n153"><span class="qv-number">NVM Command Set 1.3 Figure 153</span> metadata 和資料接在一起<br>metadata 接在每個 LBA 的資料後面時，buffer 裡怎麼排。 （129 頁）</li><li id="figure-n155"><span class="qv-number">NVM Command Set 1.3 Figure 155</span> 16-bit Guard 的保護資訊<br>最小的一種保護資訊：Guard、Application Tag 和 Reference Tag 各在哪裡。 （131 頁）</li><li id="figure-n157"><span class="qv-number">NVM Command Set 1.3 Figure 157</span> 32-bit Guard 的保護資訊<br>Guard 比較長的格式。後面一塊由 Storage Tag 和 Reference Tag 分著用。 （133 頁）</li><li id="figure-n159"><span class="qv-number">NVM Command Set 1.3 Figure 159</span> 64-bit Guard 的保護資訊<br>Guard 最長的格式。一樣要看 Storage Tag 占多少，才知道 Reference Tag 剩多少。 （134 頁）</li></ul></section>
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
