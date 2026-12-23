---
layout: post
title: "NVMe 圖表判讀與情境練習 · Features、電源、效能與資源"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/features/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-quick-reference/features.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="系列與版本"><a href="/nvme/figure-reference/zh-tw/">圖表總索引</a><a href="/DOCS/nvme-quick-reference/features.html">詳細版（主圖和解說）</a><a href="/nvme/figure-reference/features/en/">English</a><a href="/nvme/question-bank/zh-tw/">題庫</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 圖表判讀與情境練習 · 重點版</p><p class="qv-intro">同一個 Feature 可以讀出四種東西，設定值、拿到的值和真正發生的事也不一定相同。這一冊練習看清楚：這個數字是能力、要求、目前的設定，還是實際的結果。</p><p class="qv-note">頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="exercises" aria-label="本冊情境"><ol>
<li><a href="#exercise-features-01"><span class="qv-number">情境 1</span>Get Features 成功了，讀到的數字為什麼不是目前的設定？</a></li>
<li><a href="#exercise-features-02"><span class="qv-number">情境 2</span>要求的 queue 數量，為什麼和拿到的不一樣？</a></li>
<li><a href="#exercise-features-03"><span class="qv-number">情境 3</span>自動省電的表格裡有好幾列，省電的順序要怎麼讀？</a></li>
<li><a href="#exercise-features-04"><span class="qv-number">情境 4</span>溫度變高又變慢，就能說是熱管理造成的嗎？</a></li>
<li><a href="#exercise-features-05"><span class="qv-number">情境 5</span>HMB 的位址沒有變，就能說是還回同一塊記憶體嗎？</a></li>
<li><a href="#exercise-features-06"><span class="qv-number">情境 6</span>權重設定好了，IOPS 為什麼沒有照比例？</a></li>
<li><a href="#figure-index"><span class="qv-number">速查</span>本冊其他圖表</a></li>
</ol></nav>
<article class="qv-question" id="exercise-features-01" data-situation="features-01"><span class="qv-anchor" id="figure-b198"></span><span class="qv-anchor" id="figure-b201"></span><span class="qv-anchor" id="figure-b466"></span><h2><span class="qv-number">情境 1</span>Get Features 成功了，讀到的數字為什麼不是目前的設定？</h2>
<h3>答案</h3><p>因為問的不是目前的設定。SEL 決定要讀目前、預設、保存的值，還是「這個 Feature 能怎麼改」。</p>
<h3>看哪張圖</h3><p>先看 Figure 198 的 SEL。選了「能力」的那一種，回傳的內容要用 Figure 201 解讀，不能用 Feature 自己的欄位表。</p>
<h3>容易讀錯</h3><p>紀錄只留回傳的數字，沒有留 SEL，之後就不知道它是什麼意思。</p>
<p class="qv-source">圖表：Base 2.4 Figure 198（210 頁）、Figure 198（210 頁）、Figure 201（212 頁）、Figure 466（457–459 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/features.html#exercise-features-01">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-features-02" data-situation="features-02"><span class="qv-anchor" id="figure-b472"></span><span class="qv-anchor" id="figure-b473"></span><h2><span class="qv-number">情境 2</span>要求的 queue 數量，為什麼和拿到的不一樣？</h2>
<h3>答案</h3><p>設定的時候填的是要求，完成的時候回傳的才是分配到的數量。controller 可以少給，也可以多給。</p>
<h3>看哪張圖</h3><p>要求寫在 Figure 472 的 Dword 11，結果在 Figure 473 的 CQE Dword 0。SQ 和 CQ 分開算，兩個都從 0 開始算。</p>
<h3>容易讀錯</h3><p>分配到數量，還不等於 queue 已經建立好。</p>
<p class="qv-source">圖表：Base 2.4 Figure 472（465 頁）、Figure 473（466 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（55–58 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/features.html#exercise-features-02">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-features-03" data-situation="features-03"><span class="qv-anchor" id="figure-b475"></span><span class="qv-anchor" id="figure-b477"></span><span class="qv-anchor" id="figure-b340"></span><span class="qv-anchor" id="figure-b468"></span><h2><span class="qv-number">情境 3</span>自動省電的表格裡有好幾列，省電的順序要怎麼讀？</h2>
<h3>答案</h3><p>每一列的位置代表「現在在哪個 state」，內容說明「閒置多久、要換到哪個 state」。從現在的 state 那一列開始，一列一列接下去。</p>
<h3>看哪張圖</h3><p>表格的格式看 Figure 477 的 ITPT 和 ITPS，整個功能有沒有打開看 Figure 475 的 APSTE。</p>
<h3>容易讀錯</h3><p>每換一次 state，閒置的時間重新算，不是從一開始就全部一起倒數。</p>
<p class="qv-source">圖表：Base 2.4 Figure 475（468 頁）、Figure 477（469 頁）、Figure 477（469 頁）、Figure 340（386 頁）、Figure 468（461 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/features.html#exercise-features-03">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-features-04" data-situation="features-04"><span class="qv-anchor" id="figure-b482"></span><h2><span class="qv-number">情境 4</span>溫度變高又變慢，就能說是熱管理造成的嗎？</h2>
<h3>答案</h3><p>還不能。要看熱管理有沒有真的啟動過，證據在 SMART 的轉換次數和時間，不在溫度。</p>
<h3>看哪張圖</h3><p>門檻設定看 Figure 482 的 TMT1 和 TMT2，目前溫度和啟動的次數看 Figure 213，支不支援看 Identify 的 HCTMA。</p>
<h3>容易讀錯</h3><p>次數增加，只證明這段期間啟動過，不能證明整段變慢都是它造成的。</p>
<p class="qv-source">圖表：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（359–360 頁）、Figure 482（472 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（221 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（221–225 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/features.html#exercise-features-04">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-features-05" data-situation="features-05"><span class="qv-anchor" id="figure-b545"></span><h2><span class="qv-number">情境 5</span>HMB 的位址沒有變，就能說是還回同一塊記憶體嗎？</h2>
<h3>答案</h3><p>不能。MR 的意思是「和之前同一塊，而且內容沒有動過」。只要內容被清掉或改過，就不能這樣宣稱。</p>
<h3>看哪張圖</h3><p>看 Figure 545 的 EHM 和 MR：一個是要不要啟用，一個是這塊記憶體是不是原來那一塊。</p>
<h3>容易讀錯</h3><p>內容動過了，就當成新的 HMB，不要設 MR。</p>
<p class="qv-source">圖表：Base 2.4 Figure 545（517 頁）、Figure 545（517 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（357 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/features.html#exercise-features-05">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-features-06" data-situation="features-06"><span class="qv-anchor" id="figure-b467"></span><h2><span class="qv-number">情境 6</span>權重設定好了，IOPS 為什麼沒有照比例？</h2>
<h3>答案</h3><p>權重分配的是「拿命令的機會」，不是完成的速度。命令大小和讀寫比例不同，同樣的機會做出來的 IOPS 就不同。</p>
<h3>看哪張圖</h3><p>先看 Figure 41 的 AMS，有沒有選用權重的方式；再看 Figure 467 的 HPW、MPW、LPW 和 AB；最後看各個 SQ 的優先權。</p>
<h3>容易讀錯</h3><p>SQ 裡沒有命令在等時，輪到它也沒有作用。</p>
<p class="qv-source">圖表：Base 2.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（58 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b41">Figure 41</a>（61 頁）、Figure 467（460 頁）、Figure 467（460 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/features.html#exercise-features-06">看詳細版的主圖和解說</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>本冊其他圖表</h2><p>上面的情境沒有打開這幾張，但查詢時常會翻到。</p><ul class="qv-figures"><li id="figure-b464"><span class="qv-number">Base 2.4 Figure 464</span> Set Features 的共同部分<br>Set Features 的共同部分。看 FID 是哪一個 Feature，SV 是要不要保存。 （457 頁）</li><li id="figure-b294"><span class="qv-number">Base 2.4 Figure 294</span> FDP 的一種設定<br>一種 FDP 設定的內容：分成幾組、有幾個 handle、一個 Reclaim Unit 多大。 （293–295 頁）</li><li id="figure-n21"><span class="qv-number">NVM Command Set 1.3 Figure 21</span> Reclaim Unit Handle 的狀態<br>一個 Reclaim Unit Handle 現在還能寫多少、大概還能用多久。 （26 頁）</li><li id="figure-b471"><span class="qv-number">Base 2.4 Figure 471</span> Volatile Write Cache：現在有沒有開啟<br>揮發寫入快取現在有沒有開啟。怎麼配合 FUA 和 Flush 一起判斷，見 <a href="/nvme/figure-reference/io/zh-tw/#exercise-io-04">「I/O 命令與資料完整性」情境 4</a>。 （464–465 頁）</li><li id="figure-b543"><span class="qv-number">Base 2.4 Figure 543</span> Interrupt Coalescing：中斷合併的條件<br>中斷合併的兩個條件：累積幾筆、最多等多久。沒有收到中斷時也要看，見 <a href="/nvme/figure-reference/init/zh-tw/#exercise-init-05">「初始化、佇列與 PCIe」情境 5</a>。 （515 頁）</li></ul></section>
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
