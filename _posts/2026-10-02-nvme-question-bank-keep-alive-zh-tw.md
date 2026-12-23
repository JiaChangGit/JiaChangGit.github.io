---
layout: post
title: "NVMe 自問自答題庫 · Keep Alive：確認對方還在"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/keep-alive/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/keep-alive.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/keep-alive.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/keep-alive/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">Keep Alive 是一個倒數的計時器。只要 Host 還有消息，時間就重新開始算；太久沒有消息，controller 就認定失去聯繫並停下來。這一冊從設定它、以及莫名其妙逾時的狀況開始。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-217"><span class="qv-number">Q217</span>用 PCIe 接的裝置，也需要 Keep Alive 嗎？</a></li>
<li><a href="#q-218"><span class="qv-number">Q218</span>設定的 Keep Alive 時間，讀回來為什麼不一樣？重設後還在嗎？</a></li>
<li><a href="#q-219"><span class="qv-number">Q219</span>一直都有讀寫，為什麼還是 Keep Alive 逾時？</a></li>
<li><a href="#q-220"><span class="qv-number">Q220</span>Keep Alive 逾時之後，Host 會看到什麼？</a></li>
</ol></nav>
<article class="qv-question" id="q-217" data-question="217" data-merged=""><h2><span class="qv-number">Q217</span>用 PCIe 接的裝置，也需要 Keep Alive 嗎？</h2>
<h3>答案</h3><p>可以不用。PCIe 的規格沒有要求一定要開，預設也是關閉的。要不要用，先看 Identify 的 KAS，0 表示這個 controller 不支援。</p>
<h3>原因</h3><p>Keep Alive 用來發現對方不見了。有些傳輸方式自己不容易及早發現斷線，規格才要求一定要開啟。</p>
<h3>容易搞混</h3><p>KAS 不只是支援與否。不是 0 的時候，它也說明時間可以設定得多細。</p>
<p class="qv-source">答案來自：Base 2.4 §3.9（129 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（359 頁）、Figure 481（471 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/keep-alive.html#q-217">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-218" data-question="218" data-merged="221"><span class="qv-anchor" id="q-221"></span><h2><span class="qv-number">Q218 · Q221</span>設定的 Keep Alive 時間，讀回來為什麼不一樣？重設後還在嗎？</h2>
<h3>答案</h3><p>controller 會把 KATO 往上調整到它的刻度，太短的也會改成它能支援的最小值。所以設定之後，要用 Get Features 讀回真正使用的時間。</p>
<h3>原因</h3><p>它的用意是容忍比較久，不會比 Host 要求的更早逾時。</p>
<h3>容易搞混</h3><p>重設之後要重新設定。PCIe 上的預設值是 0，也就是關閉，所以忘了設定時不會逾時，只是少了這層保護。</p>
<p class="qv-source">答案來自：Base 2.4 §3.9.1（130 頁）、Figure 481（471 頁）、§3.9.2（130 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b466">Figure 466</a>（458 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/keep-alive.html#q-218">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-219" data-question="219" data-merged="222"><span class="qv-anchor" id="q-222"></span><h2><span class="qv-number">Q219 · Q222</span>一直都有讀寫，為什麼還是 Keep Alive 逾時？</h2>
<h3>答案</h3><p>因為這個 controller 只認 Keep Alive 命令。看 Identify 的 TBKAS，0 表示一般讀寫不算數，Host 仍然要定期送 Keep Alive。</p>
<h3>原因</h3><p>TBKAS 是 1 時，controller 會看這段時間有沒有取得任何命令。有，就不算逾時，所以忙的時候可以少送。</p>
<h3>容易搞混</h3><p>不要等到快逾時才送。規格建議 Host 以逾時時間的一半為間隔來送，用一般流量時則每四分之一檢查一次。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（346 頁）、§3.9.3.1（131 頁）、§3.9.4.1（132 頁）、Figure 90（133 頁）、§3.9.3.2（131 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/keep-alive.html#q-219">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-220" data-question="220" data-merged=""><h2><span class="qv-number">Q220</span>Keep Alive 逾時之後，Host 會看到什麼？</h2>
<h3>答案</h3><p>controller 會停止處理命令、設定 CSTS.CFS，並在 Error Information 記下 Keep Alive Timeout Expired。Host 看到的是命令都沒有回應。</p>
<h3>原因</h3><p>它認為 Host 已經不在了，繼續處理舊命令可能有危險，所以選擇停下來。</p>
<h3>容易搞混</h3><p>這不一定是 controller 壞了。恢復的方法和其他 CFS 一樣，先重設，再重新初始化。</p>
<p class="qv-source">答案來自：Base 2.4 §3.9.5（134–135 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（366 頁）、§9.5（825–826 頁）、§9.6.1（826–827 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/keep-alive.html#q-220">看詳細版的圖表和解說</a></p>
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
