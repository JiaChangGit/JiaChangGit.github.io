---
layout: post
title: "NVMe 圖表判讀與情境練習 · 健康、事件與診斷紀錄"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/logs/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-quick-reference/logs.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="系列與版本"><a href="/nvme/figure-reference/zh-tw/">圖表總索引</a><a href="/DOCS/nvme-quick-reference/logs.html">詳細版（主圖和解說）</a><a href="/nvme/figure-reference/logs/en/">English</a><a href="/nvme/question-bank/zh-tw/">題庫</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 圖表判讀與情境練習 · 重點版</p><p class="qv-intro">log 裡的數字有三種：現在的狀態、從出廠累計到現在的數量，以及某個時間留下的快照。這一冊練習先分清楚是哪一種，再決定能說什麼。</p><p class="qv-note">頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="exercises" aria-label="本冊情境"><ol>
<li><a href="#exercise-logs-01"><span class="qv-number">情境 1</span>Percentage Used 超過 100，是不是已經不能用了？</a></li>
<li><a href="#exercise-logs-02"><span class="qv-number">情境 2</span>Data Units Written 的差值，能算出精確的寫入量嗎？</a></li>
<li><a href="#exercise-logs-03"><span class="qv-number">情境 3</span>讀 SMART 時填了 NSID，就會得到那個 namespace 的資料嗎？</a></li>
<li><a href="#exercise-logs-04"><span class="qv-number">情境 4</span>兩個 namespace 都發出警告，是兩個問題還是同一個？</a></li>
<li><a href="#exercise-logs-05"><span class="qv-number">情境 5</span>自我測試沒有在跑，畫面為什麼還有進度和故障位置？</a></li>
<li><a href="#exercise-logs-06"><span class="qv-number">情境 6</span>Telemetry 分段讀完，怎麼知道是同一次的資料？</a></li>
<li><a href="#exercise-logs-07"><span class="qv-number">情境 7</span>Persistent Event Log 的第二筆，為什麼總是對不準？</a></li>
<li><a href="#figure-index"><span class="qv-number">速查</span>本冊其他圖表</a></li>
</ol></nav>
<article class="qv-question" id="exercise-logs-01" data-situation="logs-01"><span class="qv-anchor" id="figure-b213"></span><h2><span class="qv-number">情境 1</span>Percentage Used 超過 100，是不是已經不能用了？</h2>
<h3>答案</h3><p>不是。它是壽命的估計，規格允許超過 100。能不能用，要看其他欄位和實際的讀寫。</p>
<h3>看哪張圖</h3><p>在 Figure 213 裡把三種資訊分開看：Critical Warning 是現在的警告，Available Spare 是剩下的備用空間，Percentage Used 是估計用掉多少壽命。</p>
<h3>容易讀錯</h3><p>不要把它們合成一個健康分數，原因會不見。</p>
<p class="qv-source">圖表：Base 2.4 Figure 213（221 頁）、Figure 213（221 頁）、Figure 213（221 頁）、Figure 213（223 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-01">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-logs-02" data-situation="logs-02"><h2><span class="qv-number">情境 2</span>Data Units Written 的差值，能算出精確的寫入量嗎？</h2>
<h3>答案</h3><p>不能，只能知道大概。它以一大塊為單位，而且會進位，所以前後兩次各有一點誤差。</p>
<h3>看哪張圖</h3><p>Figure 213 說明它的單位，也說明怎麼取整。想知道某一筆命令寫了多少，要看命令的 NLB 和 LBA 的大小。</p>
<h3>容易讀錯</h3><p>它是 Host 寫了多少，不是 NAND 實際寫了多少。</p>
<p class="qv-source">圖表：Base 2.4 <a href="#figure-b213">Figure 213</a>（222 頁）、<a href="#figure-b213">Figure 213</a>（223 頁）；NVM Command Set 1.3 <a href="/nvme/figure-reference/io/zh-tw/#figure-n71">Figure 71</a>（54 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-n125">Figure 125</a>（94 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-02">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-logs-03" data-situation="logs-03"><span class="qv-anchor" id="figure-b225"></span><h2><span class="qv-number">情境 3</span>讀 SMART 時填了 NSID，就會得到那個 namespace 的資料嗎？</h2>
<h3>答案</h3><p>不會。這一版規格的 SMART 沒有任何 namespace 專屬的內容。controller 就算接受 NSID，讀到的也和整個 controller 的一樣。</p>
<h3>看哪張圖</h3><p>能不能填 NSID，看 Figure 338 的 LPA；讀到的是誰的資料，看 §5.2.13.1.3 表格前面的說明。</p>
<h3>容易讀錯</h3><p>把它複製給每個 namespace 再加起來，同一份量就會重複計算。</p>
<p class="qv-source">圖表：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（355–356 頁）、§5.2.13.1.3（220 頁）、Figure 225（238–239 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-03">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-logs-04" data-situation="logs-04"><span class="qv-anchor" id="figure-b205"></span><h2><span class="qv-number">情境 4</span>兩個 namespace 都發出警告，是兩個問題還是同一個？</h2>
<h3>答案</h3><p>看它們是不是在同一個 Endurance Group。在同一組，警告就只有一個來源。</p>
<h3>看哪張圖</h3><p>先從 Identify 讀每個 namespace 的 ENDGID，再用這個編號去讀 Endurance Group 的 log。編號填在 LSI，不是 NSID。</p>
<h3>容易讀錯</h3><p>把 NSID 填到 LSI，會讀到另一組的資料。</p>
<p class="qv-source">圖表：NVM Command Set 1.3 <a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（92 頁）；Base 2.4 Figure 205（214 頁）、<a href="#figure-b225">Figure 225</a>（238 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-04">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-logs-05" data-situation="logs-05"><h2><span class="qv-number">情境 5</span>自我測試沒有在跑，畫面為什麼還有進度和故障位置？</h2>
<h3>答案</h3><p>因為那些欄位現在沒有意義，畫面不該顯示它們。有沒有在跑、結果有沒有效，要先看控制它們的欄位。</p>
<h3>看哪張圖</h3><p>進度要先看 Figure 218 的目前動作；故障位置要先看 Figure 219 的有效位元，還有結果代碼。</p>
<h3>容易讀錯</h3><p>欄位裡是 0，也可能只是沒有填，不代表 LBA 0 壞了。</p>
<p class="qv-source">圖表：Base 2.4 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b218">Figure 218</a>（230 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b219">Figure 219</a>（231 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b219">Figure 219</a>（231 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b219">Figure 219</a>（232 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-05">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-logs-06" data-situation="logs-06"><span class="qv-anchor" id="figure-b223"></span><span class="qv-anchor" id="figure-b204"></span><h2><span class="qv-number">情境 6</span>Telemetry 分段讀完，怎麼知道是同一次的資料？</h2>
<h3>答案</h3><p>比對開頭的世代編號。讀之前記下來，讀完再看一次，一樣才能當成同一份。</p>
<h3>看哪張圖</h3><p>編號和各區的範圍都在 Figure 223 的開頭。分段讀的時候，還要注意 RAE，不要在中途讓 controller 以為你已經讀完。</p>
<h3>容易讀錯</h3><p>編號變了，就全部重讀，不要只換掉後面幾段。</p>
<p class="qv-source">圖表：Base 2.4 Figure 223（237 頁）、Figure 223（237 頁）、Figure 223（236–237 頁）、Figure 204（213 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-06">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-logs-07" data-situation="logs-07"><span class="qv-anchor" id="figure-b232"></span><span class="qv-anchor" id="figure-b233"></span><span class="qv-anchor" id="figure-b234"></span><h2><span class="qv-number">情境 7</span>Persistent Event Log 的第二筆，為什麼總是對不準？</h2>
<h3>答案</h3><p>每一筆的長度不一樣，要用這一筆的開頭算出下一筆在哪裡。開頭有多長、內容有多長，分別是兩個欄位。</p>
<h3>看哪張圖</h3><p>看 Figure 234 的 EHL 和 EL。EL 已經包含廠商資料（VSIL），不要再加一次。整份的開頭和總長度看 Figure 233。</p>
<h3>容易讀錯</h3><p>讀之前還要先建立 context，動作在 Figure 232。</p>
<p class="qv-source">圖表：Base 2.4 Figure 232（246 頁）、Figure 233（247 頁）、Figure 234（249 頁）、Figure 234（250 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-07">看詳細版的主圖和解說</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>本冊其他圖表</h2><p>上面的情境沒有打開這幾張，但查詢時常會翻到。</p><ul class="qv-figures"><li id="figure-b221"><span class="qv-number">Base 2.4 Figure 221</span> Host-Initiated Telemetry 的開頭<br>Host 要求產生的 Telemetry 的開頭：各區到哪裡為止、是第幾次產生。和 controller 自己產生的那一份對照著看。 （234–235 頁）</li><li id="figure-b236"><span class="qv-number">Base 2.4 Figure 236</span> Persistent Event 的種類<br>事件種類的對照表，每一種指到自己的內容格式。 （251 頁）</li><li id="figure-p75"><span class="qv-number">PCIe Transport 1.4 Figure 75</span> 眼圖量測的開頭<br>眼圖量測的開頭：有沒有量完、總共幾筆。 （42–43 頁）</li><li id="figure-p76"><span class="qv-number">PCIe Transport 1.4 Figure 76</span> 一個 lane 的眼圖結果<br>一個 lane 的眼圖結果：有沒有成功、眼睛的四個邊在哪裡。 （43–45 頁）</li><li id="figure-b208"><span class="qv-number">Base 2.4 Figure 208</span> Get Log Page Dword 14：起點的單位<br>讀 log 的起點用 byte 還是用第幾筆，以及屬於哪個 command set。分段讀的方法見 <a href="/nvme/figure-reference/command/zh-tw/#exercise-command-05">「命令格式、資料指標與完成狀態」情境 5</a>。 （214–215 頁）</li><li id="figure-b211"><span class="qv-number">Base 2.4 Figure 211</span> Supported Log Pages：一份 log 有沒有支援<br>每一份 log 有沒有支援、起點能不能用第幾筆。用法見 <a href="/nvme/figure-reference/identify/zh-tw/#exercise-identify-07">「Identify、Namespace 與資料格式」情境 7</a>。 （217–218 頁）</li><li id="figure-b212"><span class="qv-number">Base 2.4 Figure 212</span> Error Information 的一筆<br>一筆錯誤紀錄：哪一個命令、錯在哪個 byte 和 bit。用法見 <a href="/nvme/figure-reference/command/zh-tw/#exercise-command-02">「命令格式、資料指標與完成狀態」情境 2</a>。 （218–220 頁）</li><li id="figure-b217"><span class="qv-number">Base 2.4 Figure 217</span> Commands Supported and Effects<br>每個命令有沒有支援、執行後可能影響什麼。用法見 <a href="/nvme/figure-reference/command/zh-tw/#exercise-command-06">「命令格式、資料指標與完成狀態」情境 6</a>。 （228–229 頁）</li></ul></section>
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
