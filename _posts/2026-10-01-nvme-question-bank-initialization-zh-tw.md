---
layout: post
title: "NVMe 自問自答題庫 · Controller 初始化與停用"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/initialization/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/initialization.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/initialization.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/initialization/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">controller 剛上電時還不能處理命令。Host 要先了解它的能力、告訴它管理用的 queue 放在哪裡，再請它啟用，等它回報就緒。這一冊從這裡講起，接著說明怎麼停用、出了嚴重錯誤怎麼辦，最後比較幾種重設。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-001"><span class="qv-number">Q1</span>從 CAP 和 VS 可以知道 controller 的哪些能力？</a></li>
<li><a href="#q-002"><span class="qv-number">Q2</span>Admin Queue 為什麼用暫存器設定？設定順序有什麼道理？</a></li>
<li><a href="#q-003"><span class="qv-number">Q3</span>EN 設為 1 之後要等多久才算就緒？兩種 ready mode 差在哪？</a></li>
<li><a href="#q-004"><span class="qv-number">Q4</span>清除 CC.EN 之後，什麼時候才能重新啟用？</a></li>
<li><a href="#q-005"><span class="qv-number">Q5</span>RDY=0 時，可以送命令或寫 Doorbell 嗎？</a></li>
<li><a href="#q-006"><span class="qv-number">Q6</span>CSTS.CFS=1 表示什麼？Host 要怎麼恢復？</a></li>
<li><a href="#q-008"><span class="qv-number">Q8</span>停用、各種重設和關機，差在哪裡？</a></li>
<li><a href="#q-009"><span class="qv-number">Q9</span>Controller Reset 之後，什麼還在、什麼不見了？</a></li>
<li><a href="#q-334"><span class="qv-number">Q334</span>初始化做到一半失敗，從哪一步開始查？</a></li>
</ol></nav>
<article class="qv-question" id="q-001" data-question="1" data-merged=""><h2><span class="qv-number">Q1</span>從 CAP 和 VS 可以知道 controller 的哪些能力？</h2>
<h3>答案</h3><p>VS 說明 controller 照哪一版規格做，CAP 說明它的介面支援什麼，例如 queue 最長多長、可以用哪些 page size、有哪些命令集。</p>
<h3>原因</h3><p>Host 必須先知道對方做得到什麼，才能在 CC 裡選出合法的設定，所以這兩個暫存器要最先讀。</p>
<h3>容易搞混</h3><p>CAP 是 controller 的能力，CC 是 Host 的選擇。兩邊即使有同名的欄位，編碼方式也不一定相同。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（55–58 頁）、Figure 37–38（58–59 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b41">Figure 41</a>（60–63 頁）、§3.5.1（105–106 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-001">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-002" data-question="2" data-merged="10"><h2><span class="qv-number">Q2 · Q10</span>Admin Queue 為什麼用暫存器設定？設定順序有什麼道理？</h2>
<h3>答案</h3><p>建立一般的 queue 要送命令，可是第一個 queue 出現之前沒有地方送命令，所以 Admin Queue 的位置和長度改用 AQA、ASQ、ACQ 三個暫存器告訴 controller。</p>
<h3>原因</h3><p>這些設定和 CC 的主要選項要在 controller 停用時寫好，最後才啟用。controller 一啟用就會照著它們工作，中途更換的結果沒有保證。</p>
<h3>容易搞混</h3><p>寫暫存器不會產生 CQE，所以設定錯誤通常收不到錯誤回報。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b44">Figure 44</a>（66 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b45">Figure 45–46</a>（66–67 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b41">Figure 41</a>（59–63 頁）、§3.5.1（105–106 頁）、§3.7.4（124 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-002">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-003" data-question="3" data-merged="7"><span class="qv-anchor" id="q-007"></span><h2><span class="qv-number">Q3 · Q7</span>EN 設為 1 之後要等多久才算就緒？兩種 ready mode 差在哪？</h2>
<h3>答案</h3><p>從 EN 變成 1 開始計時，等 CSTS.RDY 變成 1。最久等多久，要看選的是哪一種 ready mode。</p>
<h3>原因</h3><p>With Media 模式要等儲存媒體也準備好，才回報就緒，期限是 CRWMT。Independent of Media 模式讓 controller 先回報就緒，期限是較短的 CRIMT，媒體則最晚在 CRWMT 之前準備好。</p>
<h3>容易搞混</h3><p>兩個期限都從 EN 變成 1 算起，CRWMT 不會等 RDY=1 之後才重新計時。</p>
<p class="qv-source">答案來自：Base 2.4 §3.5.3（109–110 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b57">Figure 57</a>（73 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（57 頁）、Figure 84（110–111 頁）、§3.5.4（111–112 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-003">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-004" data-question="4" data-merged="177"><h2><span class="qv-number">Q4 · Q177</span>清除 CC.EN 之後，什麼時候才能重新啟用？</h2>
<h3>答案</h3><p>等 CSTS.RDY 從 1 變成 0，才能再把 EN 設為 1。最久等多久，看 CAP.TO。</p>
<h3>原因</h3><p>EN 是 Host 提出的要求，RDY 是 controller 的回報。controller 收到停用要求後需要時間收尾，RDY 變成 0 才表示它收完了。</p>
<h3>容易搞混</h3><p>停用和重新啟用都要等 RDY 跟上。RDY 還沒變，就反過來改 EN，結果是 undefined。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b41">Figure 41</a>（63 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（65 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（57 頁）、§3.7.2（122–123 頁）、§3.4.5（105 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-004">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-005" data-question="5" data-merged=""><h2><span class="qv-number">Q5</span>RDY=0 時，可以送命令或寫 Doorbell 嗎？</h2>
<h3>答案</h3><p>不應該。規格建議等 RDY=1 才提交命令，提早送的結果是 undefined。</p>
<h3>原因</h3><p>在 PCIe 上，命令寫進記憶體還不算提交，寫了 SQ Tail Doorbell 才算。所以 Host 可以先把命令放好，等就緒之後再寫 Doorbell。</p>
<h3>容易搞混</h3><p>命令送得太早而沒有回應，不代表 controller 不支援那個命令。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（65 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b41">Figure 41</a>（63 頁）、§1.5.19（7 頁）；PCIe Transport 1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-p5">Figure 5</a>（10 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-005">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-006" data-question="6" data-merged="105 181 311"><h2><span class="qv-number">Q6 · Q105 · Q181 · Q311</span>CSTS.CFS=1 表示什麼？Host 要怎麼恢復？</h2>
<h3>答案</h3><p>CFS=1 表示 controller 發生嚴重錯誤，而且無法用一般的完成結果告訴 Host。Host 應該先做 Controller Reset；如果 CFS 還是 1，再考慮 NVM Subsystem Reset。</p>
<h3>原因</h3><p>平常的錯誤寫在 CQE 裡，但嚴重錯誤可能讓 CQE 也寫不出來，所以規格另外留了這個狀態位元，讓 Host 直接讀取。</p>
<h3>容易搞混</h3><p>CFS 不會觸發中斷。Host 遇到命令逾時或錯誤一再發生時，要自己去讀。</p>
<p class="qv-source">答案來自：Base 2.4 §9.5（825–826 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（65 頁）、§3.9.5（134 頁）、Figure 153（185 頁）、§8.2.7（757 頁）、Figure 243（255–256 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-006">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-008" data-question="8" data-merged="174 250 318"><h2><span class="qv-number">Q8 · Q174 · Q250 · Q318</span>停用、各種重設和關機，差在哪裡？</h2>
<h3>答案</h3><p>停用就是 Controller Reset，只影響一個 controller。NVM Subsystem Reset 影響整個 subsystem 或一個 domain，Queue Level Reset 只影響一個 queue。關機（Shutdown）不屬於重設，它是斷電前的準備。</p>
<h3>原因</h3><p>重設的目的是清掉目前的狀態重新開始，關機的目的是讓資料安全地停下來。目的不同，所以不能互相代替。</p>
<h3>容易搞混</h3><p>關機完成後，controller 不會自己回到可用狀態，要經過重設和重新啟用。</p>
<p class="qv-source">答案來自：Base 2.4 §3.7.3（124 頁）、§3.7.2（122–123 頁）、§3.7.1（120–122 頁）、§3.6.1（114–115 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（64–65 頁）；PCIe Transport 1.4 §3.3（11 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-008">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-009" data-question="9" data-merged="21 178 314"><h2><span class="qv-number">Q9 · Q21 · Q178 · Q314</span>Controller Reset 之後，什麼還在、什麼不見了？</h2>
<h3>答案</h3><p>Admin Queue 的位置和長度設定還在，但裡面的內容作廢；I/O queue 全部刪除，CC 的設定也會重設，要重新來過。</p>
<h3>原因</h3><p>Controller Reset 的用意是讓 controller 回到乾淨的狀態，同時保留 Host 找得到它的最少資訊，所以只留下少數暫存器和 PCIe 的設定。</p>
<h3>容易搞混</h3><p>位置還在，不代表舊的完成結果還有效。Host 要先把 Admin CQ 清乾淨，才不會把舊結果當成新的。</p>
<p class="qv-source">答案來自：Base 2.4 §3.7.2（122–123 頁）、§3.7.4（124 頁）、§4.2.4（156–157 頁）、Figure 126–127（167–168 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b466">Figure 466</a>（458–459 頁）；PCIe Transport 1.4 §3.3（11 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-009">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-334" data-question="334" data-merged=""><h2><span class="qv-number">Q334</span>初始化做到一半失敗，從哪一步開始查？</h2>
<h3>答案</h3><p>從最早沒有完成的那一步查起，順序是：RDY 有沒有變成 1、第一筆 Admin 命令有沒有完成、queue 有沒有建立成功。</p>
<h3>原因</h3><p>前兩步之前還沒有 CQE 可以看，只能靠暫存器判斷。Admin 命令能完成之後，錯誤才會寫在 CQE 裡。</p>
<h3>容易搞混</h3><p>超過期限之後，RDY 仍然可能變成 1，所以 RDY=1 不等於初始化成功。</p>
<p class="qv-source">答案來自：Base 2.4 §3.5.1（105–106 頁）、§3.5.4（111–112 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（65 頁）、Figure 243（255–256 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-334">看詳細版的圖表和解說</a></p>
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
