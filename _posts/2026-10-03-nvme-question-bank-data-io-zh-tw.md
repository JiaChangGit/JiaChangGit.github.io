---
layout: post
title: "NVMe 自問自答題庫 · 讀寫資料：成功到底保證了什麼"
date: 2026-10-03 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/data-io/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/data-io.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/data-io.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/data-io/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">一筆讀寫成功，代表的事比想像中少。資料可能還在快取、可能和別人的寫入混在一起，也可能根本沒有檢查過內容。這一冊從實際碰到的疑問出發，說明每一種命令保證了什麼、沒有保證什麼。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-321"><span class="qv-number">Q321</span>讀寫長度要符合哪些限制？超過會怎樣？</a></li>
<li><a href="#q-359"><span class="qv-number">Q359</span>寫入要對齊哪些大小，效能才會好？</a></li>
<li><a href="#q-322"><span class="qv-number">Q322</span>寫入已經成功，斷電後資料一定還在嗎？</a></li>
<li><a href="#q-323"><span class="qv-number">Q323</span>兩個程式同時寫同一個地方，會不會各留一半？</a></li>
<li><a href="#q-324"><span class="qv-number">Q324</span>Read、Compare、Verify 都成功了，各能證明什麼？</a></li>
<li><a href="#q-325"><span class="qv-number">Q325</span>刪除過的資料，讀出來一定是 0 嗎？</a></li>
<li><a href="#q-326"><span class="qv-number">Q326</span>資料已經壞了，PI 檢查為什麼沒有發現？</a></li>
<li><a href="#q-327"><span class="qv-number">Q327</span>Copy 做到一半失敗，怎麼知道哪些已經複製了？</a></li>
<li><a href="#q-360"><span class="qv-number">Q360</span>Copy 和「讀出來再寫回去」差在哪裡？有什麼限制？</a></li>
<li><a href="#q-361"><span class="qv-number">Q361</span>Streams 和 FDP 都是分類寫入，差在哪裡？</a></li>
<li><a href="#q-362"><span class="qv-number">Q362</span>有人一直佔滿頻寬，可以限制速度嗎？</a></li>
<li><a href="#q-363"><span class="qv-number">Q363</span>想要讀取延遲穩定，Predictable Latency Mode 怎麼運作？</a></li>
<li><a href="#q-328"><span class="qv-number">Q328</span>讀取出現 Unrecovered Read Error，一定是媒體壞了嗎？</a></li>
</ol></nav>
<article class="qv-question" id="q-321" data-question="321" data-merged=""><h2><span class="qv-number">Q321</span>讀寫長度要符合哪些限制？超過會怎樣？</h2>
<h3>答案</h3><p>要同時符合兩種限制。一筆命令傳輸的資料不能超過 MDTS，讀寫的範圍也不能超出 namespace 的結尾。</p>
<h3>原因</h3><p>兩者的 Status 不同。超過 MDTS 是 Invalid Field in Command，超出結尾是 LBA Out of Range。</p>
<h3>容易搞混</h3><p>MDTS 是 0 表示沒有上限。不傳資料的命令，例如 Verify 和 Write Zeroes，不受 MDTS 管，另外有自己的限制。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（342 頁）；NVM Command Set 1.3 §3.1.2（25 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（85 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-321">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-359" data-question="359" data-merged=""><h2><span class="qv-number">Q359</span>寫入要對齊哪些大小，效能才會好？</h2>
<h3>答案</h3><p>看 Identify Namespace 的建議值。長度用 NPWG 的倍數，起點對齊 NPWA，並且不要跨過 NOIOB 的邊界。</p>
<h3>原因</h3><p>裝置內部一次處理一整塊。只寫其中一部分，它就要先把其他部分讀出來，合併之後再寫，因此變慢。</p>
<h3>容易搞混</h3><p>這些都是建議。沒有照做，資料還是正確的，只是比較慢。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 §5.2.2（122–123 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（90–91 頁）、Figure 145（124 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（85 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-359">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-322" data-question="322" data-merged=""><h2><span class="qv-number">Q322</span>寫入已經成功，斷電後資料一定還在嗎？</h2>
<h3>答案</h3><p>不一定。controller 如果開著會因斷電消失的快取，資料可能還在裡面就回報成功了。</p>
<h3>原因</h3><p>要確定留下來，有三種做法。寫入時設定 FUA，這一筆會先寫進媒體再回報；事後送 Flush，把之前完成的寫入都存好；或走完關機流程再斷電。</p>
<h3>容易搞混</h3><p>Flush 只管送出它之前已經完成的命令，還在路上的不算。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 §2.1.4.3.2（18 頁）、<a href="/nvme/figure-reference/io/zh-tw/#figure-n71">Figure 71</a>（54 頁）；Base 2.4 §7.2（567 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（374 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-322">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-323" data-question="323" data-merged=""><h2><span class="qv-number">Q323</span>兩個程式同時寫同一個地方，會不會各留一半？</h2>
<h3>答案</h3><p>看寫入的大小。不超過 AWUN 或 NAWUN，而且沒有跨過原子邊界，結果一定是其中一筆完整的內容。超過了，就不保證整筆完整。</p>
<h3>原因</h3><p>斷電是另一個數字。AWUPF 或 NAWUPF 以內的寫入，斷電後不是全舊就是全新。</p>
<h3>容易搞混</h3><p>大小足夠卻跨過邊界，保證一樣會失效，這是最容易漏掉的條件。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 Figure 5（17 頁）、§2.1.4.3（17–18 頁）、<a href="/nvme/figure-reference/io/zh-tw/#figure-n8">Figure 8</a>（19 頁）、<a href="/nvme/figure-reference/io/zh-tw/#figure-n4">Figure 4</a>（15–16 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-323">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-324" data-question="324" data-merged=""><h2><span class="qv-number">Q324</span>Read、Compare、Verify 都成功了，各能證明什麼？</h2>
<h3>答案</h3><p>Read 證明資料讀得出來，內容對不對要 Host 自己看。Verify 證明 controller 讀得到，也通過它的檢查，但資料沒有傳給 Host。Compare 證明內容和 Host 提供的完全一樣。</p>
<h3>原因</h3><p>想定期巡檢又不想佔頻寬，用 Verify。想確認寫進去的就是那一份，用 Compare。</p>
<h3>容易搞混</h3><p>Compare 預設不一定比對媒體上的那一份，要加上 FUA 才會先寫進媒體再比。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 §3.3.5（51 頁）、§3.3.1（27–28 頁）、Figure 27（28 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-324">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-325" data-question="325" data-merged=""><h2><span class="qv-number">Q325</span>刪除過的資料，讀出來一定是 0 嗎？</h2>
<h3>答案</h3><p>看用哪一個命令。Write Zeroes 成功後讀成功，一定是 0。Deallocate 只是建議 controller 收回空間，可以不做，所以沒有這種保證。</p>
<h3>原因</h3><p>真的收回之後，讀到什麼由 DLFEAT 說明，可能是全 0、全 1，或沒有說明是哪一種。</p>
<h3>容易搞混</h3><p>Host 也可以要求讀到這種區塊時直接失敗，這時會得到 Deallocated or Unwritten Logical Block。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 §3.3.8（57 頁）、Figure 46（44–45 頁）、§3.3.3.2.1（47–48 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-325">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-326" data-question="326" data-merged=""><h2><span class="qv-number">Q326</span>資料已經壞了，PI 檢查為什麼沒有發現？</h2>
<h3>答案</h3><p>先看有沒有真的檢查。PRCHK 用三個位元決定要比哪幾項，沒有打開的就不比。另外，儲存的 Application Tag 如果是全 1，Type 1 和 Type 2 的檢查會整個關閉。</p>
<h3>原因</h3><p>PI 是跟著每個區塊的小標籤，裡面有內容的檢查碼，以及它應該在哪個位置。</p>
<h3>容易搞混</h3><p>還有一種漏網。Host 寫入時讓 controller 自動產生 PI，壞掉的內容也會得到正確的檢查碼。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 §5.3.3（151–152 頁）、Figure 11（21–22 頁）、§5.3.2.1（141–142 頁）、<a href="/nvme/figure-reference/io/zh-tw/#figure-n155">Figure 155</a>（131 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-326">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-327" data-question="327" data-merged=""><h2><span class="qv-number">Q327</span>Copy 做到一半失敗，怎麼知道哪些已經複製了？</h2>
<h3>答案</h3><p>看 CQE 的 Dword 0，它是編號最小、沒有成功的那一段。在它前面的都成功了，從它開始，後面的都不能確定。</p>
<h3>原因</h3><p>Copy 可以一次指定好幾段來源，controller 不一定照順序做，所以後面的可能已經完成，也可能只做了一部分。</p>
<h3>容易搞混</h3><p>Dword 0 是 0 有兩種可能，什麼都沒寫，或第一段就沒有成功。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 §3.3.2.5（43 頁）、Figure 43（43–44 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-327">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-360" data-question="360" data-merged=""><h2><span class="qv-number">Q360</span>Copy 和「讀出來再寫回去」差在哪裡？有什麼限制？</h2>
<h3>答案</h3><p>Copy 讓資料留在裝置裡搬，不用傳到 Host 再傳回去，省下頻寬和 CPU。一筆命令可以指定好幾段來源，合併寫到一段連續的目的地。</p>
<h3>原因</h3><p>限制有三個：一段最長多少、總共多少、最多幾段，分別看 MSSRL、MCL 和 MSRC。</p>
<h3>容易搞混</h3><p>Host 完全看不到內容，所以中間不能修改資料。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 §3.3.2（30 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（91 頁）、§3.3.2.1（38–39 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-360">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-361" data-question="361" data-merged=""><h2><span class="qv-number">Q361</span>Streams 和 FDP 都是分類寫入，差在哪裡？</h2>
<h3>答案</h3><p>Streams 只說「這些資料是一組」，怎麼放完全由 controller 決定。FDP 讓 Host 指定寫到哪一堆，還能知道每一堆多大、還剩多少。</p>
<h3>原因</h3><p>兩種都是為了讓壽命相近的資料放在一起，減少內部搬移。FDP 多了回報，Host 才知道分類有沒有效果。</p>
<h3>容易搞混</h3><p>寫入命令裡用同一個欄位說明類型，所以一筆命令只能選一種。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 702（617 頁）、§8.1.9.3（620 頁）、§8.1.12.1（647–648 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-361">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-362" data-question="362" data-merged=""><h2><span class="qv-number">Q362</span>有人一直佔滿頻寬，可以限制速度嗎？</h2>
<h3>答案</h3><p>可以，支援 Rate Limiting 的裝置能替每個 controller 設定頻寬和每秒命令數的上限。</p>
<h3>原因</h3><p>有兩種模式。Hard Limit 無論如何都不超過；Soft Limit 在其他人沒有用到時，可以多用一點。</p>
<h3>容易搞混</h3><p>限制的對象是 controller，不是 namespace 或程式。想分開限制，要先讓它們使用不同的 controller。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 §5.10（165–166 頁）、§5.10.1（166–167 頁）、§5.10.2（168 頁）、Figure 106（73 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-362">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-363" data-question="363" data-merged=""><h2><span class="qv-number">Q363</span>想要讀取延遲穩定，Predictable Latency Mode 怎麼運作？</h2>
<h3>答案</h3><p>把時間分成兩種。一種時段延遲穩定，適合服務使用者；另一種時段讓裝置整理內部，延遲不保證。Host 可以安排兩種時段輪流。</p>
<h3>原因</h3><p>延遲不穩，多半是裝置在背景整理資料。集中在特定時段做，其他時間就安靜了。</p>
<h3>容易搞混</h3><p>穩定時段有額度。讀寫超過額度或時間用完，裝置可能自己切換。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.21（682 頁）、Figure 751（682 頁）、§8.1.21.1（683–684 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（346 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-363">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-328" data-question="328" data-merged=""><h2><span class="qv-number">Q328</span>讀取出現 Unrecovered Read Error，一定是媒體壞了嗎？</h2>
<h3>答案</h3><p>不一定。有人對那個位置用過 Write Uncorrectable，之後讀取就會得到同樣的錯誤，這是故意標記的。</p>
<h3>原因</h3><p>RAID 這類軟體會用它，把「這塊資料已經遺失」明白標示出來，不讓錯的內容被當成正確的讀走。</p>
<h3>容易搞混</h3><p>想解除很簡單，重新寫入那個位置就好。如果是媒體真的壞掉，重寫能不能恢復，要看 controller 怎麼處理。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 §3.3.7（56 頁）；Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（223 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-328">看詳細版的圖表和解說</a></p>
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
