---
layout: post
title: "NVMe 圖表判讀與情境練習 · Identify、Namespace 與資料格式"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/identify/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-quick-reference/identify.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="系列與版本"><a href="/nvme/figure-reference/zh-tw/">圖表總索引</a><a href="/DOCS/nvme-quick-reference/identify.html">詳細版（主圖和解說）</a><a href="/nvme/figure-reference/identify/en/">English</a><a href="/nvme/question-bank/zh-tw/">題庫</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 圖表判讀與情境練習 · 重點版</p><p class="qv-intro">Identify 能問到的資料很多，數字也長得很像。這一冊練習先選對要問的結構，再分清楚一個數字是上限、現在的數量，還是編號。</p><p class="qv-note">頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="exercises" aria-label="本冊情境"><ol>
<li><a href="#exercise-identify-01"><span class="qv-number">情境 1</span>最多還能建立幾個 namespace，要看哪些數字？</a></li>
<li><a href="#exercise-identify-02"><span class="qv-number">情境 2</span>namespace 明明存在，為什麼這個 controller 看不到？</a></li>
<li><a href="#exercise-identify-03"><span class="qv-number">情境 3</span>重開機之後 NSID 變了，怎麼確認是同一份資料？</a></li>
<li><a href="#exercise-identify-04"><span class="qv-number">情境 4</span>NSZE、NCAP、NUSE 三個數字，各在說什麼？</a></li>
<li><a href="#exercise-identify-05"><span class="qv-number">情境 5</span>資料長度沒有超過，為什麼還是碰到 MDTS？</a></li>
<li><a href="#exercise-identify-06"><span class="qv-number">情境 6</span>限制的欄位是 0，是沒有限制，還是不支援？</a></li>
<li><a href="#exercise-identify-07"><span class="qv-number">情境 7</span>軟體認得這份 log，controller 就一定有嗎？</a></li>
<li><a href="#figure-index"><span class="qv-number">速查</span>本冊其他圖表</a></li>
</ol></nav>
<article class="qv-question" id="exercise-identify-01" data-situation="identify-01"><span class="qv-anchor" id="figure-b338"></span><span class="qv-anchor" id="figure-b336"></span><h2><span class="qv-number">情境 1</span>最多還能建立幾個 namespace，要看哪些數字？</h2>
<h3>答案</h3><p>用數量的上限減掉已經建立的數量。上限看 MNAN，已經建立的看 Allocated 清單。NN 是編號的最大值，不是數量。</p>
<h3>看哪張圖</h3><p>MNAN、MAXCNA 和 NN 都在 Figure 338；兩種清單用 Figure 336 的 CNS 選擇。</p>
<h3>容易讀錯</h3><p>有名額不代表一定建得起來，還要看剩下的容量。</p>
<p class="qv-source">圖表：Base 2.4 Figure 338（370 頁）、Figure 338（378 頁）、Figure 336（338–339 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b446">Figure 446</a>（447 頁）；NVM Command Set 1.3 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-n134">Figure 134</a>（112–113 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-01">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-identify-02" data-situation="identify-02"><h2><span class="qv-number">情境 2</span>namespace 明明存在，為什麼這個 controller 看不到？</h2>
<h3>答案</h3><p>它存在，但沒有附加到這個 controller。Allocated 清單列出所有建立過的，Active 清單只列出附加到這個 controller 的。</p>
<h3>看哪張圖</h3><p>用 Figure 336 的 CNS 分別讀兩份清單。想知道它附加在哪裡，再讀這個 namespace 附加的 controller 清單。</p>
<h3>容易讀錯</h3><p>只看 Active 清單，會把沒有附加誤判成資料不見了。</p>
<p class="qv-source">圖表：Base 2.4 <a href="#figure-b336">Figure 336</a>（338–339 頁）、<a href="#figure-b336">Figure 336</a>（338–339 頁）、<a href="#figure-b336">Figure 336</a>（338–339 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b443">Figure 443</a>（445 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-02">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-identify-03" data-situation="identify-03"><span class="qv-anchor" id="figure-b342"></span><span class="qv-anchor" id="figure-b346"></span><h2><span class="qv-number">情境 3</span>重開機之後 NSID 變了，怎麼確認是同一份資料？</h2>
<h3>答案</h3><p>比對 namespace 的識別碼，例如 UUID，不要比 NSID 或容量。NSID 是命令用的編號，可能會變。</p>
<h3>看哪張圖</h3><p>讀 Namespace Identification Descriptor list，用 Figure 342 的欄位先看種類和長度，再取出識別碼。</p>
<h3>容易讀錯</h3><p>識別碼相同，表示是同一個 namespace，不表示裡面的資料沒有改過。</p>
<p class="qv-source">圖表：Base 2.4 <a href="#figure-b336">Figure 336</a>（338–339 頁）、Figure 342（388 頁）、Figure 342（388 頁）、Figure 346（391 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-03">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-identify-04" data-situation="identify-04"><span class="qv-anchor" id="figure-n123"></span><span class="qv-anchor" id="figure-n125"></span><h2><span class="qv-number">情境 4</span>NSZE、NCAP、NUSE 三個數字，各在說什麼？</h2>
<h3>答案</h3><p>NSZE 是位址的範圍，NCAP 是最多能配置多少，NUSE 是現在配置了多少。三個是同一個 namespace 的三種看法，不能相加。</p>
<h3>看哪張圖</h3><p>三個都在 Figure 123，單位是 LBA。一個 LBA 多大，要從 FLBAS 找到現在用的格式，再看 Figure 125 的 LBADS。</p>
<h3>容易讀錯</h3><p>NUSE 不是檔案系統的已用空間。</p>
<p class="qv-source">圖表：NVM Command Set 1.3 Figure 123（85 頁）、Figure 123（86 頁）、Figure 125（94 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-04">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-identify-05" data-situation="identify-05"><h2><span class="qv-number">情境 5</span>資料長度沒有超過，為什麼還是碰到 MDTS？</h2>
<h3>答案</h3><p>可能是 metadata 也算進去了。metadata 和資料放在一起傳時，要看 CTRATT 的 MEM，才知道 MDTS 算不算它。</p>
<h3>看哪張圖</h3><p>上限在 Figure 338 的 MDTS，單位是 CAP.MPSMIN 的頁大小（Figure 36）。每個 LBA 的 metadata 看 Figure 125 的 MS。</p>
<h3>容易讀錯</h3><p>MDTS 用的是 MPSMIN，不是 Host 在 CC 選的頁大小。</p>
<p class="qv-source">圖表：Base 2.4 <a href="#figure-b338">Figure 338</a>（342 頁）、<a href="#figure-b338">Figure 338</a>（344–345 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（56 頁）；NVM Command Set 1.3 <a href="#figure-n123">Figure 123</a>（86 頁）、<a href="#figure-n125">Figure 125</a>（94 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-05">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-identify-06" data-situation="identify-06"><span class="qv-anchor" id="figure-n129"></span><h2><span class="qv-number">情境 6</span>限制的欄位是 0，是沒有限制，還是不支援？</h2>
<h3>答案</h3><p>要先看支援不支援，再看限制。以 Dataset Management 為例，ONCS 的 bit 說有支援，限制欄位的 0 才是「沒有回報限制」。</p>
<h3>看哪張圖</h3><p>支援看 Figure 338 的 ONCS，限制看 Figure 129 的 DMRL、DMRSL 和 DMSL。</p>
<h3>容易讀錯</h3><p>0 在每個欄位的意思不同，一定要看那一列的說明。</p>
<p class="qv-source">圖表：Base 2.4 <a href="#figure-b338">Figure 338</a>（371–372 頁）；NVM Command Set 1.3 Figure 129（104–105 頁）、<a href="/nvme/figure-reference/io/zh-tw/#figure-n47">Figure 47</a>（45 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-06">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-identify-07" data-situation="identify-07"><h2><span class="qv-number">情境 7</span>軟體認得這份 log，controller 就一定有嗎？</h2>
<h3>答案</h3><p>不一定。軟體認得的是規格裡的名稱，controller 有沒有做，要看 Supported Log Pages。</p>
<h3>看哪張圖</h3><p>讀 Supported Log Pages 這份 log，用 Figure 211 的 LSUPP 看目標那一項。支援之後，才去看那份 log 自己要填什麼。</p>
<h3>容易讀錯</h3><p>支援不代表裡面有資料。沒有事件、還沒產生、不支援，是三件事。</p>
<p class="qv-source">圖表：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b211">Figure 211</a>（218 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b211">Figure 211</a>（218 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b204">Figure 204</a>（213 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b205">Figure 205</a>（214 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b208">Figure 208</a>（214–215 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-07">看詳細版的主圖和解說</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>本冊其他圖表</h2><p>上面的情境沒有打開這幾張，但查詢時常會翻到。</p><ul class="qv-figures"><li id="figure-b333"><span class="qv-number">Base 2.4 Figure 333</span> Identify 的 Dword 10：選哪一種結構<br>Identify 命令的 Dword 10。CNS 決定要哪一種結構，CNTID 只有部分 CNS 會用到。 （337 頁）</li><li id="figure-n127"><span class="qv-number">NVM Command Set 1.3 Figure 127</span> NVM Command Set 專屬的 namespace 資料<br>和 NVM Command Set 有關的 namespace 資料：保護資訊的能力、Storage Tag，以及延伸的 LBA 格式。 （97–101 頁）</li><li id="figure-n128"><span class="qv-number">NVM Command Set 1.3 Figure 128</span> 延伸的 LBA 格式<br>一種延伸 LBA 格式的細節：保護資訊用多長的 Guard，Storage Tag 占多少。 （101–102 頁）</li></ul></section>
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
