---
layout: post
title: "NVMe 自問自答題庫 · 關機、斷電與重設之後"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/reset-shutdown/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/reset-shutdown.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/reset-shutdown.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/reset-shutdown/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">重設和關機有什麼不同，「Controller 初始化與停用」的第 8 題已經說明。這一冊從工作上會遇到的狀況開始，說明準備斷電時要等什麼、突然斷電之後要看什麼，以及重設之後，做到一半的工作還在不在。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-182"><span class="qv-number">Q182</span>準備關機了，還有命令沒有完成，該怎麼辦？</a></li>
<li><a href="#q-183"><span class="qv-number">Q183</span>通知關機之後，什麼時候才可以真的斷電？</a></li>
<li><a href="#q-184"><span class="qv-number">Q184</span>正常關機、緊急關機和直接斷電，差在哪裡？</a></li>
<li><a href="#q-349"><span class="qv-number">Q349</span>整個 subsystem 一起關機，和單一 controller 關機差在哪裡？</a></li>
<li><a href="#q-186"><span class="qv-number">Q186</span>明明有正常關機，非預期斷電次數為什麼還是增加？</a></li>
<li><a href="#q-187"><span class="qv-number">Q187</span>突然斷電之後，先看哪幾份紀錄？</a></li>
<li><a href="#q-350"><span class="qv-number">Q350</span>平台發出即將斷電的訊號，controller 會做什麼？</a></li>
<li><a href="#q-351"><span class="qv-number">Q351</span>閒置時直接斷電（Runtime D3）划算嗎？怎麼判斷？</a></li>
<li><a href="#q-175"><span class="qv-number">Q175</span>更新韌體後重設了，版本卻沒變。重設的種類有關係嗎？</a></li>
<li><a href="#q-176"><span class="qv-number">Q176</span>工作做到一半被重設，回來之後怎麼知道還在不在？</a></li>
</ol></nav>
<article class="qv-question" id="q-182" data-question="182" data-merged="185"><span class="qv-anchor" id="q-185"></span><h2><span class="qv-number">Q182 · Q185</span>準備關機了，還有命令沒有完成，該怎麼辦？</h2>
<h3>答案</h3><p>先停止送新的 I/O，等送出去的做完，刪除 I/O queue，再用 CC.SHN 通知正常關機，最後等 CSTS.SHST 回報完成。</p>
<h3>原因</h3><p>controller 收尾的時候，最好沒有新的工作一直進來。所以先清空 I/O，再通知它。</p>
<h3>容易搞混</h3><p>不用等所有命令都消失。等待事件的 AER 本來就不會自己結束，關機完成時還留著是正常的。</p>
<p class="qv-source">答案來自：Base 2.4 §3.6.1（114 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b41">Figure 41</a>（61 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（64–65 頁）、§3.6.1（115 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（147 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-182">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-183" data-question="183" data-merged=""><h2><span class="qv-number">Q183</span>通知關機之後，什麼時候才可以真的斷電？</h2>
<h3>答案</h3><p>等 CSTS.SHST 顯示完成。如果 CAP.CPS 說電源範圍包含好幾個 controller，就要等全部都準備好。</p>
<h3>原因</h3><p>RTD3E 只是一般需要的時間，不是保證。時間到了，工作不一定做完，所以要看狀態，不能只算時間。</p>
<h3>容易搞混</h3><p>準備好了，也可能再變回沒準備好。關機完成後又重新啟用，就一定要再關機一次；只是重設的話，規格允許兩種結果，所以也要重新關機才有把握。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（64 頁）、Figure 85（113 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（56 頁）、§3.6.1（115 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（342 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-183">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-184" data-question="184" data-merged=""><h2><span class="qv-number">Q184</span>正常關機、緊急關機和直接斷電，差在哪裡？</h2>
<h3>答案</h3><p>正常關機先把 I/O 做完再通知；緊急關機只停止送新的 I/O，就馬上通知；直接斷電沒有通知。</p>
<h3>原因</h3><p>差別在 controller 有多少準備時間。正常關機時，Host 會等它處理完；緊急關機時，Host 可能等，也可能不等。</p>
<h3>容易搞混</h3><p>緊急關機不等於失敗。只要等到 CSTS.SHST 顯示完成才斷電，controller 一樣是準備好的。</p>
<p class="qv-source">答案來自：Base 2.4 §3.6.1（114 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b41">Figure 41</a>（61 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（223 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-184">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-349" data-question="349" data-merged=""><h2><span class="qv-number">Q349</span>整個 subsystem 一起關機，和單一 controller 關機差在哪裡？</h2>
<h3>答案</h3><p>單一 controller 關機，每個 controller 要各自通知、各自等待。NVM Subsystem Shutdown 只要從一個 controller 發起，同一個範圍裡的 controller 就一起關機。</p>
<h3>原因</h3><p>完成的時候，所有 controller 都會顯示完成，所以看任何一個都可以。</p>
<h3>容易搞混</h3><p>代價是恢復比較麻煩。之後要用，得先做 NVM Subsystem Reset，只重新啟用 controller 不夠。</p>
<p class="qv-source">答案來自：Base 2.4 §3.6.3（117 頁）、§3.6.3.1（117–118 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（64–65 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-349">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-186" data-question="186" data-merged="308"><h2><span class="qv-number">Q186 · Q308</span>明明有正常關機，非預期斷電次數為什麼還是增加？</h2>
<h3>答案</h3><p>因為它看的是斷電那一刻。當時 CSTS.SHST 如果不是「完成」，UPL 就會加 1，不管之前送過哪一種關機通知。</p>
<h3>原因</h3><p>常見的原因是還在處理就斷電，或完成之後又重設、重新啟用，然後才斷電。</p>
<h3>容易搞混</h3><p>只有重設、沒有斷電，UPL 不會增加。這個欄位以前叫 Unsafe Shutdowns，舊文件可能還用舊名稱。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（223 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（65 頁）、Figure 244（256 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-186">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-187" data-question="187" data-merged=""><h2><span class="qv-number">Q187</span>突然斷電之後，先看哪幾份紀錄？</h2>
<h3>答案</h3><p>先讀 SMART 和 Persistent Event，再做其他測試。UPL 說明這次算不算非預期斷電，Persistent Event 說明斷電前後發生過什麼。</p>
<h3>原因</h3><p>斷電時，沒有完成的命令不會有 CQE，所以要從留下來的紀錄去推。新的測試會產生新的紀錄，因此要先存下來。</p>
<h3>容易搞混</h3><p>Error Information 是空的，不代表沒有出錯。規格建議斷電後清空它。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（223 頁）、Figure 241（253–254 頁）、Figure 243（255 頁）、§5.2.13.1.2（218 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-187">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-350" data-question="350" data-merged=""><h2><span class="qv-number">Q350</span>平台發出即將斷電的訊號，controller 會做什麼？</h2>
<h3>答案</h3><p>要先設定過才有用。啟用 Power Loss Signaling 之後，controller 收到訊號就停止取新的命令，開始準備斷電。</p>
<h3>原因</h3><p>有兩種模式。Forced Quiescence 會盡量做完已經取走的命令，電源沒有真的中斷時，可以接著工作。Emergency Power Fail 直接丟掉它們，爭取最短的時間。</p>
<h3>容易搞混</h3><p>它和關機流程不同，不需要 Host 一步一步通知。</p>
<p class="qv-source">答案來自：Base 2.4 §8.2.6（747–748 頁）、§8.2.6.2（752–753 頁）、§8.2.6.3（753–754 頁）、Figure 498（480 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-350">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-351" data-question="351" data-merged=""><h2><span class="qv-number">Q351</span>閒置時直接斷電（Runtime D3）划算嗎？怎麼判斷？</h2>
<h3>答案</h3><p>比較兩個數字。進入要花的時間（RTD3E）加上回來要花的時間（RTD3R），如果比預期的閒置時間短很多，才划算。</p>
<h3>原因</h3><p>Runtime D3 會關掉 controller 的主電源，閒置很久時可以再多省一些電，但回來時要重新初始化。</p>
<h3>容易搞混</h3><p>閒置時間短的時候，用不處理 I/O 的 power state 比較合適，醒來快得多。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.19.4（669–670 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（342 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-351">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-175" data-question="175" data-merged=""><h2><span class="qv-number">Q175</span>更新韌體後重設了，版本卻沒變。重設的種類有關係嗎？</h2>
<h3>答案</h3><p>有關係。有些韌體要等 Conventional Reset 才會啟用，這時做 Controller Reset 或 FLR 都不會換版本。</p>
<h3>原因</h3><p>這三種都會停止命令、刪除 I/O queue，差別在影響多深。Controller Reset 只由 CC.EN 觸發，PCI 暫存器不會重設；另外兩種由 PCIe 定義，連 PCI 暫存器也會重設。</p>
<h3>容易搞混</h3><p>重設後 queue 都不見了，不代表做的是最徹底的那一種。</p>
<p class="qv-source">答案來自：Base 2.4 §3.11（136 頁）、§3.7.2（122–123 頁）、§3.7.2（123 頁）；PCIe Transport 1.4 §3.3（11 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-175">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-176" data-question="176" data-merged="180"><span class="qv-anchor" id="q-180"></span><h2><span class="qv-number">Q176 · Q180</span>工作做到一半被重設，回來之後怎麼知道還在不在？</h2>
<h3>答案</h3><p>看是哪一種工作。一般命令和 queue 都結束了；Sanitize 和完整的自我測試會繼續；短的自我測試會中止；下載到一半的韌體會丟掉。</p>
<h3>原因</h3><p>命令只屬於重設前的那一次使用，所以跟著消失。Sanitize 這類背景工作，規格要求跨過重設繼續做。</p>
<h3>容易搞混</h3><p>CSTS.RDY 變成 1 只代表可以處理命令，不代表背景工作做完了。</p>
<p class="qv-source">答案來自：Base 2.4 §3.7.2（122 頁）、§8.1.27（712 頁）、§8.1.8（615 頁）、§8.1.8（616 頁）、§5.2.10（205 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-176">看詳細版的圖表和解說</a></p>
</article>
<section class="qv-moved"><h2>併到其他冊的題目</h2><ul><li id="q-174">Q174 → <a href="/nvme/question-bank/initialization/zh-tw/#q-008">Q8</a></li><li id="q-177">Q177 → <a href="/nvme/question-bank/initialization/zh-tw/#q-004">Q4</a></li><li id="q-178">Q178 → <a href="/nvme/question-bank/initialization/zh-tw/#q-009">Q9</a></li><li id="q-179">Q179 → <a href="/nvme/question-bank/recovery/zh-tw/#q-115">Q115</a></li><li id="q-181">Q181 → <a href="/nvme/question-bank/initialization/zh-tw/#q-006">Q6</a></li></ul></section>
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
