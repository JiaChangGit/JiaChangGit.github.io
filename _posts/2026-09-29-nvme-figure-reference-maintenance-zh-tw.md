---
layout: post
title: "NVMe 圖表判讀與情境練習 · 維護與管理操作"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/maintenance/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-quick-reference/maintenance.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="系列與版本"><a href="/nvme/figure-reference/zh-tw/">圖表總索引</a><a href="/DOCS/nvme-quick-reference/maintenance.html">詳細版（主圖和解說）</a><a href="/nvme/figure-reference/maintenance/en/">English</a><a href="/nvme/question-bank/zh-tw/">題庫</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 圖表判讀與情境練習 · 重點版</p><p class="qv-intro">更新韌體、Format、Sanitize 和寫入保護，都是做錯就很難回頭的操作。這一冊練習在送出命令之前，看清楚支援的是哪個命令、會影響誰；送出之後，看清楚現在走到哪一步。</p><p class="qv-note">頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="exercises" aria-label="本冊情境"><ol>
<li><a href="#exercise-maintenance-01"><span class="qv-number">情境 1</span>支援 Overwrite，就能只對一個 namespace 做 Overwrite 嗎？</a></li>
<li><a href="#exercise-maintenance-02"><span class="qv-number">情境 2</span>一個 namespace 清除成功，是不是整顆都清乾淨了？</a></li>
<li><a href="#exercise-maintenance-03"><span class="qv-number">情境 3</span>新韌體已經在 slot 2，現在跑的就是它嗎？</a></li>
<li><a href="#exercise-maintenance-04"><span class="qv-number">情境 4</span>Format 填了 NSID，就只會影響那一個嗎？</a></li>
<li><a href="#exercise-maintenance-05"><span class="qv-number">情境 5</span>寫入保護不能保存，重設之後就會解除嗎？</a></li>
<li><a href="#exercise-maintenance-06"><span class="qv-number">情境 6</span>Boot Partition 的保護狀態是 0，表示沒有保護嗎？</a></li>
<li><a href="#figure-index"><span class="qv-number">速查</span>本冊其他圖表</a></li>
</ol></nav>
<article class="qv-question" id="exercise-maintenance-01" data-situation="maintenance-01"><span class="qv-anchor" id="figure-b451"></span><span class="qv-anchor" id="figure-b454"></span><h2><span class="qv-number">情境 1</span>支援 Overwrite，就能只對一個 namespace 做 Overwrite 嗎？</h2>
<h3>答案</h3><p>不能。支援 Overwrite 說的是清除整個 NVM subsystem 的 Sanitize 命令。只清除一個 namespace 的是另一個命令，它只有 Crypto Erase。</p>
<h3>看哪張圖</h3><p>比較兩張圖的 SANACT：Figure 451 是 Sanitize，Figure 454 是 Sanitize Namespace，能選的動作不一樣。</p>
<h3>容易讀錯</h3><p>做不到時要說清楚，不能偷偷改成清除整顆。</p>
<p class="qv-source">圖表：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（361–362 頁）、Figure 451（451 頁）、Figure 454（453 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b217">Figure 217</a>（229 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/maintenance.html#exercise-maintenance-01">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-maintenance-02" data-situation="maintenance-02"><span class="qv-anchor" id="figure-b312"></span><h2><span class="qv-number">情境 2</span>一個 namespace 清除成功，是不是整顆都清乾淨了？</h2>
<h3>答案</h3><p>不是。同一份 Sanitize Status log，填不同的 NSID，說的是不同的對象。成功只屬於你問的那一個。</p>
<h3>看哪張圖</h3><p>在 Figure 312 先看這份結果屬於誰，再看 SSTAT 的狀態。要證明整顆，就要讀整個 subsystem 的那一份。</p>
<h3>容易讀錯</h3><p>有些欄位只在某一種對象有意義，另一種會填固定的值。</p>
<p class="qv-source">圖表：Base 2.4 Figure 312（319 頁）、Figure 312（315–316 頁）、Figure 312（314 頁）、Figure 312（319 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/maintenance.html#exercise-maintenance-02">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-maintenance-03" data-situation="maintenance-03"><span class="qv-anchor" id="figure-b215"></span><span class="qv-anchor" id="figure-b187"></span><h2><span class="qv-number">情境 3</span>新韌體已經在 slot 2，現在跑的就是它嗎？</h2>
<h3>答案</h3><p>不一定。放進 slot 和開始執行是兩件事。現在執行的是哪一個，看 Firmware Slot Information 的 AFI。</p>
<h3>看哪張圖</h3><p>Figure 215 的 AFI 有兩個部分：現在執行的 slot，和下次重設後要用的 slot。旁邊的版本字串只說明每個 slot 放了什麼。</p>
<h3>容易讀錯</h3><p>要確認更新成功，重設之後再讀一次，不要只看 slot 裡的版本。</p>
<p class="qv-source">圖表：Base 2.4 Figure 215（226 頁）、Figure 215（226 頁）、Figure 215（226 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（353–354 頁）、Figure 187（203 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/maintenance.html#exercise-maintenance-03">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-maintenance-04" data-situation="maintenance-04"><span class="qv-anchor" id="figure-b195"></span><span class="qv-anchor" id="figure-n91"></span><h2><span class="qv-number">情境 4</span>Format 填了 NSID，就只會影響那一個嗎？</h2>
<h3>答案</h3><p>不一定。有些 controller 的 Format 或 secure erase 會作用在所有 namespace，填了 NSID 也一樣。</p>
<h3>看哪張圖</h3><p>送出之前，看 Identify 的 FNA。FNS 管格式變更，SENS 管 secure erase，兩個範圍分開看。</p>
<h3>容易讀錯</h3><p>命令上的 NSID 看起來很精確，卻不能說明實際的範圍。</p>
<p class="qv-source">圖表：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（373–374 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（373–374 頁）、Figure 195（208 頁）；NVM Command Set 1.3 Figure 91（63 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/maintenance.html#exercise-maintenance-04">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-maintenance-05" data-situation="maintenance-05"><span class="qv-anchor" id="figure-b541"></span><h2><span class="qv-number">情境 5</span>寫入保護不能保存，重設之後就會解除嗎？</h2>
<h3>答案</h3><p>不會這樣推。「能不能保存」和「會持續多久」是兩件事。會不會解除，看現在是哪一種保護狀態。</p>
<h3>看哪張圖</h3><p>看 Figure 541 的 WPS。有的狀態要斷電才解除，有的是永久的。能力看 Identify 的 NWPC。</p>
<h3>容易讀錯</h3><p>只做重設、沒有斷電，「直到斷電」的保護還會在。</p>
<p class="qv-source">圖表：Base 2.4 Figure 541（512 頁）、§8.1.18（664–666 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b201">Figure 201</a>（212 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（375 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/maintenance.html#exercise-maintenance-05">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-maintenance-06" data-situation="maintenance-06"><span class="qv-anchor" id="figure-b542"></span><h2><span class="qv-number">情境 6</span>Boot Partition 的保護狀態是 0，表示沒有保護嗎？</h2>
<h3>答案</h3><p>不是。在這個 Feature，設定時填 0 的意思是「這個 partition 不要動」，不是解除保護。</p>
<h3>看哪張圖</h3><p>看 Figure 542 的 BP0WPS 和 BP1WPS，要先分清楚是在設定還是在讀取。namespace 的保護是另一個 Feature，0 的意思也不同（Figure 541）。</p>
<h3>容易讀錯</h3><p>共用一個解碼函式，就會把「不要動」顯示成「沒有保護」。</p>
<p class="qv-source">圖表：Base 2.4 Figure 542（513–514 頁）、<a href="#figure-b541">Figure 541</a>（512 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/maintenance.html#exercise-maintenance-06">看詳細版的主圖和解說</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>本冊其他圖表</h2><p>上面的情境沒有打開這幾張，但查詢時常會翻到。</p><ul class="qv-figures"><li id="figure-b191"><span class="qv-number">Base 2.4 Figure 191</span> Firmware Download：這一段多長<br>下載韌體時，這一段有多長。單位是 Dword，從 0 開始算，還要符合 Identify 回報的大小要求。 （205 頁）</li><li id="figure-b177"><span class="qv-number">Base 2.4 Figure 177</span> Device Self-test：選哪一種測試<br>要做哪一種自我測試，或中止正在進行的測試。 （199 頁）</li><li id="figure-b218"><span class="qv-number">Base 2.4 Figure 218</span> Device Self-test Log<br>自我測試現在有沒有在跑、做到哪裡，後面接著歷次結果。用法見 <a href="/nvme/figure-reference/logs/zh-tw/#exercise-logs-05">「健康、事件與診斷紀錄」情境 5</a>。 （230 頁）</li><li id="figure-b219"><span class="qv-number">Base 2.4 Figure 219</span> 一次自我測試的結果<br>一次自我測試的結果，以及哪些欄位有效。用法見 <a href="/nvme/figure-reference/logs/zh-tw/#exercise-logs-05">「健康、事件與診斷紀錄」情境 5</a>。 （231–232 頁）</li><li id="figure-b443"><span class="qv-number">Base 2.4 Figure 443</span> Namespace Attachment：附加或分離<br>附加或分離 namespace 是同一個命令的兩種動作，用 SEL 選。看不到 namespace 時見 <a href="/nvme/figure-reference/identify/zh-tw/#exercise-identify-02">「Identify、Namespace 與資料格式」情境 2</a>。 （445 頁）</li><li id="figure-b446"><span class="qv-number">Base 2.4 Figure 446</span> Namespace Management：要做的動作<br>建立、刪除，或把 namespace 恢復成預設的設定，是同一個命令的三種動作。能建立幾個，見 <a href="/nvme/figure-reference/identify/zh-tw/#exercise-identify-01">「Identify、Namespace 與資料格式」情境 1</a>。 （446–447 頁）</li><li id="figure-n134"><span class="qv-number">NVM Command Set 1.3 Figure 134</span> 建立 namespace 時要填的欄位<br>建立 namespace 時，Host 要填哪些欄位：大小、容量、格式和放在哪裡。 （112–113 頁）</li></ul></section>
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
