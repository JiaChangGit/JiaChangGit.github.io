---
layout: post
title: "NVMe 自問自答題庫 · 安全：上鎖、解鎖與禁止命令"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/security/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/security.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/security.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/security/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">NVMe 有兩套不同的限制。一套保護資料，由 TCG 這類安全協定負責，NVMe 只幫忙傳遞；另一套禁止某些命令，叫做 Lockdown，由 NVMe 自己定義。先分清楚是哪一套，才知道要去哪裡解除。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-237"><span class="qv-number">Q237</span>想用 TCG 上鎖，NVMe 的命令負責哪一部分？</a></li>
<li><a href="#q-238"><span class="qv-number">Q238</span>命令顯示成功，為什麼還是沒有解鎖？</a></li>
<li><a href="#q-240"><span class="qv-number">Q240</span>裝置被鎖住時，會看到什麼錯誤？重新開機會解開嗎？</a></li>
<li><a href="#q-357"><span class="qv-number">Q357</span>RPMB 是什麼？為什麼別人不能偷偷改它的內容？</a></li>
<li><a href="#q-358"><span class="qv-number">Q358</span>每個 I/O 用不同的金鑰加密，怎麼做到？</a></li>
<li><a href="#q-242"><span class="qv-number">Q242</span>Lockdown 可以禁止哪些事？不能禁止哪些？</a></li>
<li><a href="#q-243"><span class="qv-number">Q243</span>已經 Lockdown 了，為什麼命令還能執行？</a></li>
<li><a href="#q-244"><span class="qv-number">Q244</span>怎麼查現在禁止了哪些命令？</a></li>
<li><a href="#q-245"><span class="qv-number">Q245</span>斷電之後，Lockdown 還有效嗎？</a></li>
</ol></nav>
<article class="qv-question" id="q-237" data-question="237" data-merged=""><h2><span class="qv-number">Q237</span>想用 TCG 上鎖，NVMe 的命令負責哪一部分？</h2>
<h3>答案</h3><p>只負責傳送。Security Send 把安全協定的內容送給 controller，Security Receive 把結果拿回來。內容是什麼意思，由那個協定自己規定。</p>
<h3>原因</h3><p>NVMe 不需要懂密碼或鎖定範圍，換一種協定，命令還是同樣這兩個。</p>
<h3>容易搞混</h3><p>支援哪些協定也要用 Security Receive 去問，不能只看命令有沒有支援。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.29（455 頁）、§5.2.28（454 頁）、§5.2.28.2（455 頁）、Figure 459（455 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-237">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-238" data-question="238" data-merged="239"><span class="qv-anchor" id="q-239"></span><h2><span class="qv-number">Q238 · Q239</span>命令顯示成功，為什麼還是沒有解鎖？</h2>
<h3>答案</h3><p>因為有兩層結果。CQE 的 Status 說的是 NVMe 這個命令有沒有成功，解鎖成不成功寫在 Security Receive 拿回來的內容裡。</p>
<h3>原因</h3><p>密碼錯誤是協定裡的失敗，命令本身照樣可以成功完成。</p>
<h3>容易搞混</h3><p>反過來，Status 是 Invalid Field in Command 時，問題在命令的欄位，例如協定編號不支援，協定根本還沒開始處理。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 457（454 頁）、Figure 461（456 頁）、§5.2.29（455 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-238">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-240" data-question="240" data-merged="241"><span class="qv-anchor" id="q-241"></span><h2><span class="qv-number">Q240 · Q241</span>裝置被鎖住時，會看到什麼錯誤？重新開機會解開嗎？</h2>
<h3>答案</h3><p>因為權限不足被拒絕時，讀寫資料的命令通常得到 Access Denied，其他命令得到 Operation Denied。看到這兩種，就往安全設定去查。</p>
<h3>原因</h3><p>哪些範圍被鎖、哪些命令受影響，由安全協定決定，NVMe 只規定用哪個 Status 回報。</p>
<h3>容易搞混</h3><p>重設或斷電後會不會重新上鎖，也是協定的規則。以 TCG 來說，常見的設定是斷電就上鎖，所以重開機反而可能多出鎖定。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b107">Figure 107</a>（154 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（148 頁）、§5.2.28（454 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-240">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-357" data-question="357" data-merged=""><h2><span class="qv-number">Q357</span>RPMB 是什麼？為什麼別人不能偷偷改它的內容？</h2>
<h3>答案</h3><p>RPMB 是一小塊特別的儲存區，寫入時要附上用 key 算出來的驗證碼。不知道 key 的人算不出來，controller 就會拒絕。</p>
<h3>原因</h3><p>它還防止「重播」。每寫一次，計數就加一，驗證碼也包含這個計數，所以把以前錄下來的合法要求再送一次，會因為計數不對而失敗。</p>
<h3>容易搞混</h3><p>適合存放不能被倒回舊版的東西，例如安全設定。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.24（690 頁）、§8.1.24.2.3（696–697 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（358 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-357">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-358" data-question="358" data-merged=""><h2><span class="qv-number">Q358</span>每個 I/O 用不同的金鑰加密，怎麼做到？</h2>
<h3>答案</h3><p>用 Key Per I/O。Host 先用安全協定把許多金鑰放進 SSD，每一把有一個編號。之後讀寫命令附上編號，controller 就用那一把加密或解密。</p>
<h3>原因</h3><p>這樣同一個 namespace 裡，不同客戶的資料可以用不同的金鑰，刪掉一把，就等於清掉那個客戶的資料。</p>
<h3>容易搞混</h3><p>讀取時要用寫入時的同一個編號，否則解不開。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.15（658 頁）、Figure 734（658–659 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（364 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-358">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-242" data-question="242" data-merged=""><h2><span class="qv-number">Q242</span>Lockdown 可以禁止哪些事？不能禁止哪些？</h2>
<h3>答案</h3><p>它禁止的是管理動作：某個 Admin 命令、修改某一個 Feature，或管理介面自己的命令。讀取和寫入這類 I/O 命令不在範圍內。</p>
<h3>原因</h3><p>能禁止哪些由廠商決定，要先讀 Lockdown 的 log 才知道。</p>
<h3>容易搞混</h3><p>它不是保護資料的鎖。想避免資料被讀走，要用安全協定；想避免資料被改，用 namespace 的寫入保護。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.5（597 頁）、Figure 365（406 頁）、§5.2.13.1.20（279 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-242">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-243" data-question="243" data-merged="316"><h2><span class="qv-number">Q243 · Q316</span>已經 Lockdown 了，為什麼命令還能執行？</h2>
<h3>答案</h3><p>先看禁止的是哪個入口、哪個 controller。只禁止 Admin Queue 時，管理介面仍然可以用；只禁止一個 controller 時，其他的不受影響。</p>
<h3>原因</h3><p>真的被禁止的命令，會得到 Command Prohibited by Command and Feature Lockdown。看不到這個 Status，通常表示禁令沒有涵蓋到它。</p>
<h3>容易搞混</h3><p>也可能根本沒有設定成功。有些命令不允許被禁止，Lockdown 命令當時就會失敗。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.5（598 頁）、§8.1.5（598 頁）、Figure 367（408 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-243">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-244" data-question="244" data-merged=""><h2><span class="qv-number">Q244</span>怎麼查現在禁止了哪些命令？</h2>
<h3>答案</h3><p>讀 Command and Feature Lockdown log，並且在命令裡說清楚要問什麼。同一份 log 可以回答三種問題：可以禁止哪些、Admin Queue 現在禁止哪些、管理介面現在禁止哪些。</p>
<h3>原因</h3><p>拿到的是一串編號，是命令還是 Feature，要看 SS 說明的種類。</p>
<h3>容易搞混</h3><p>一般格式只回答「所有 controller 共同」的部分。只禁止某一個 controller 的，要用增強格式才看得到。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 274（280 頁）、Figure 276（281 頁）、Figure 278（283 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-244">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-245" data-question="245" data-merged=""><h2><span class="qv-number">Q245</span>斷電之後，Lockdown 還有效嗎？</h2>
<h3>答案</h3><p>預設不會。禁令持續到 subsystem 斷電，或有另一個 Lockdown 命令解除它。單純的 Controller Reset 不在解除的條件裡。</p>
<h3>原因</h3><p>想跨過斷電保留，要裝置支援 Lockdown Persistence 並且開啟，而且只有對整個 subsystem 的禁令才適用。</p>
<h3>容易搞混</h3><p>所以產線上設定一次就出貨，到客戶手上可能已經失效。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.5（597–598 頁）、Figure 518（493 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/security.html#q-245">看詳細版的圖表和解說</a></p>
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
