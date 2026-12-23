---
layout: post
title: "NVMe 自問自答題庫 · Format 與 Sanitize：改格式和清除資料"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/format-sanitize/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/format-sanitize.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/format-sanitize.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/format-sanitize/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">兩個命令都會讓原來的資料不見，目的卻不同：Format 用來改變資料的格式，Sanitize 用來把資料徹底清掉。這一冊先比較兩者，再分別說明它們能做什麼、會被什麼擋住、進行中不能做什麼，以及怎麼確認結果。最後幾題處理失敗、重設和只清除一個 namespace 的情況。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-119"><span class="qv-number">Q119</span>Format、Secure Erase 和 Sanitize 差在哪裡？</a></li>
<li><a href="#q-118"><span class="qv-number">Q118</span>怎麼知道裝置支援哪些清除方法？</a></li>
<li><a href="#q-348"><span class="qv-number">Q348</span>Sanitize 要選哪一種方法？三種各適合什麼？</a></li>
<li><a href="#q-120"><span class="qv-number">Q120</span>Format 會改變什麼？做完之後要重新讀哪些資料？</a></li>
<li><a href="#q-121"><span class="qv-number">Q121</span>Format 被拒絕，通常是什麼原因？</a></li>
<li><a href="#q-122"><span class="qv-number">Q122</span>Format 或清除進行中，還能送哪些命令？</a></li>
<li><a href="#q-123"><span class="qv-number">Q123</span>Format 中途斷電或重設，怎麼知道有沒有做完？</a></li>
<li><a href="#q-128"><span class="qv-number">Q128</span>Sanitize 的命令已經成功，為什麼還在進行中？怎麼看進度？</a></li>
<li><a href="#q-127"><span class="qv-number">Q127</span>清除之後，讀出來會是什麼？NDAS 有什麼用？</a></li>
<li><a href="#q-130"><span class="qv-number">Q130</span>清除到一半重設或斷電，會停下來嗎？</a></li>
<li><a href="#q-131"><span class="qv-number">Q131</span>清除失敗之後，要怎麼恢復？</a></li>
<li><a href="#q-133"><span class="qv-number">Q133</span>清除結束時，Host 會怎麼知道？</a></li>
<li><a href="#q-134"><span class="qv-number">Q134</span>怎麼只清除一個 namespace？會影響其他的嗎？</a></li>
</ol></nav>
<article class="qv-question" id="q-119" data-question="119" data-merged=""><h2><span class="qv-number">Q119</span>Format、Secure Erase 和 Sanitize 差在哪裡？</h2>
<h3>答案</h3><p>Format 用來改變 namespace 的資料格式，例如 LBA 大小。Secure Erase 是 Format 的一個選項，改格式時順便清除資料。Sanitize 是另一個命令，專門用來清除。</p>
<h3>原因</h3><p>Sanitize 清得比較廣，連快取和已經釋放的空間都要處理，而且開始之後不能取消，重設也會繼續。</p>
<h3>容易搞混</h3><p>完成的時間也不同：Format 的 CQE 表示已經做完，Sanitize 的 CQE 只表示已經開始。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.11（206 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b195">Figure 195</a>（208 頁）、Figure 770（711–712 頁）、§8.1.27（712 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-119">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-118" data-question="118" data-merged="126"><span class="qv-anchor" id="q-126"></span><h2><span class="qv-number">Q118 · Q126</span>怎麼知道裝置支援哪些清除方法？</h2>
<h3>答案</h3><p>Format 看 OACS 和 FNA。Sanitize 看 SANICAP，不是 0 就有支援，CES、BES、OWS 說明有哪些方法。Sanitize Namespace 查 Commands Supported and Effects log。</p>
<h3>原因</h3><p>支援命令、支援某種方法、現在能不能執行，是三件事。</p>
<h3>容易搞混</h3><p>裝置支援 Overwrite，不表示可以用它清除單一 namespace。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（352–353 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（373 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（361–362 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b217">Figure 217</a>（228–229 頁）、§5.2.27（452 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-118">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-348" data-question="348" data-merged=""><h2><span class="qv-number">Q348</span>Sanitize 要選哪一種方法？三種各適合什麼？</h2>
<h3>答案</h3><p>先看裝置支援哪幾種，再看規定有沒有指定。Crypto Erase 換掉金鑰，原來的資料就解不開；Block Erase 用媒體自己的抹除方式；Overwrite 用指定的內容寫過去。</p>
<h3>原因</h3><p>三種都要讓資料讀不回來，差在怎麼做到，所以花的時間和對媒體的損耗不同。</p>
<h3>容易搞混</h3><p>只清除單一 namespace 時沒有得選，只能用 Crypto Erase。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.27.2（713–715 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（361–362 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b312">Figure 312</a>（317 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-348">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-120" data-question="120" data-merged="124"><span class="qv-anchor" id="q-124"></span><h2><span class="qv-number">Q120 · Q124</span>Format 會改變什麼？做完之後要重新讀哪些資料？</h2>
<h3>答案</h3><p>它改變 LBA 資料的大小、metadata 的大小和傳送方式，以及要不要用保護資訊。原來的資料也會不見。</p>
<h3>原因</h3><p>做完之後，要重新讀 Identify Namespace。FLBAS 和 DPS 會是新的設定，NSZE 和 NCAP 也可能不同，因為它們用邏輯區塊的數量計算。</p>
<h3>容易搞混</h3><p>如果裝置的 Format 影響所有 namespace，每一個都要重新讀，不能只看指定的那個。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b195">Figure 195</a>（208–209 頁）、§5.2.11（208 頁）；NVM Command Set 1.3 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-n91">Figure 91</a>（63 頁）、§4.1.2（62 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（85–87 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-120">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-121" data-question="121" data-merged=""><h2><span class="qv-number">Q121</span>Format 被拒絕，通常是什麼原因？</h2>
<h3>答案</h3><p>三類原因：選的格式不行、namespace 現在不能改，或時機不對。從 Status 可以分辨。</p>
<h3>原因</h3><p>Invalid Format 是格式不支援。Namespace is Write Protected 是有寫入保護。Command Sequence Error 是還有其他命令正在使用這個 namespace。</p>
<h3>容易搞混</h3><p>這些都是規格允許的保護。時機不對的那一種，等其他命令做完再送就可以，不用改命令的內容。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.11（207–208 頁）、Figure 196（209 頁）、§5.1.1（178 頁）；NVM Command Set 1.3 §4.1.2（63 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-121">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-122" data-question="122" data-merged="129"><span class="qv-anchor" id="q-129"></span><h2><span class="qv-number">Q122 · Q129</span>Format 或清除進行中，還能送哪些命令？</h2>
<h3>答案</h3><p>查詢、通知和管理 queue 的命令大多可以，例如 Identify、Get Features、Abort、非同步事件，以及指定的幾種 Log。會讀寫使用者資料的不行。</p>
<h3>原因</h3><p>整個 subsystem 在清除時最嚴格，所有 controller 都受影響，讀寫命令得到 Sanitize In Progress。</p>
<h3>容易搞混</h3><p>允許的範圍要細看。例如 Get Log Page 可以用，但清除時不能讀 Persistent Event Log。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 144（178–179 頁）、Figure 145（179–180 頁）、§8.1.27.5（730–732 頁）、§7.2（567 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-122">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-123" data-question="123" data-merged="125"><span class="qv-anchor" id="q-125"></span><h2><span class="qv-number">Q123 · Q125</span>Format 中途斷電或重設，怎麼知道有沒有做完？</h2>
<h3>答案</h3><p>不能靠 CQE，因為可能根本沒有收到。要從現在的狀態和紀錄判斷：FPI 說明還剩多少，FLBAS 說明現在是哪種格式，Persistent Event Log 的完成事件說明結果。</p>
<h3>原因</h3><p>規格沒有保證 Format 會在重設後繼續，這點和 Sanitize 不同。</p>
<h3>容易搞混</h3><p>沒有做完時，資料可能已經改了一部分。不能當成沒發生過，通常要重新 Format。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.11（209 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b346">Figure 346</a>（393 頁）、Figure 248（260 頁）、Figure 249（260–261 頁）、§3.7.2（122 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-123">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-128" data-question="128" data-merged="306"><h2><span class="qv-number">Q128 · Q306</span>Sanitize 的命令已經成功，為什麼還在進行中？怎麼看進度？</h2>
<h3>答案</h3><p>命令成功只表示清除已經開始，真正的清除在背景進行。要看 Sanitize Status log：SOS 說明結果，SPROG 說明進度，SANS 說明走到哪個階段。</p>
<h3>原因</h3><p>清除可能要很久，不適合讓一筆命令一直等著，所以分成「啟動」和「查詢」。</p>
<h3>容易搞混</h3><p>不要只看 SPROG。它在沒有清除時也是滿的，看起來像已經做完。先看 SOS。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.27.1（712 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b312">Figure 312</a>（314 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b312">Figure 312</a>（315–316 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b312">Figure 312</a>（319 頁）、Figure 772（720 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-128">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-127" data-question="127" data-merged=""><h2><span class="qv-number">Q127</span>清除之後，讀出來會是什麼？NDAS 有什麼用？</h2>
<h3>答案</h3><p>看清除的方法，以及空間有沒有釋放。一般清除後會把空間釋放，讀到的就是「沒有寫過的區塊」的內容，看不出清除的效果。</p>
<h3>原因</h3><p>NDAS 是要求不要釋放，讓 Host 讀到清除後真正留在儲存媒體上的內容，用來檢查。</p>
<h3>容易搞混</h3><p>Host 要求了，不一定能照做。NDI 為 1 的裝置不支援，會拒絕命令，或照樣清除但仍然釋放空間，並在結果裡說明。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b451">Figure 451</a>（450–451 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（361–362 頁）、§8.1.27.3（719 頁）；NVM Command Set 1.3 Figure 201（174 頁）、§3.3.3.2.1（48 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-127">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-130" data-question="130" data-merged=""><h2><span class="qv-number">Q130</span>清除到一半重設或斷電，會停下來嗎？</h2>
<h3>答案</h3><p>不會取消。規格要求清除在重設和斷電之後繼續進行，恢復之後用 Sanitize Status log 查進度。</p>
<h3>原因</h3><p>可以這樣理解：如果重設就能停止清除，有人只要拔電，就能把資料留下來。</p>
<h3>容易搞混</h3><p>重設可能取消的是「驗證階段」，不是清除。MVCNCLD 為 1，只表示 Host 失去了檢查的機會，清除本身仍然要做完。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.27（712 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b312">Figure 312</a>（314–315 頁）、§5.2.13.1.38（313 頁）、Figure 778（728 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-130">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-131" data-question="131" data-merged="132"><span class="qv-anchor" id="q-132"></span><h2><span class="qv-number">Q131 · Q132</span>清除失敗之後，要怎麼恢復？</h2>
<h3>答案</h3><p>再清除一次，成功就恢復。另一個方法是 Exit Failure Mode，它只解除限制，不會把資料清掉，而且只有在當初允許時才能用。</p>
<h3>原因</h3><p>能不能用 Exit Failure Mode，由啟動時的 AUSE 決定。設為 1，失敗後可以直接離開；設為 0，一定要清除成功才行。</p>
<h3>容易搞混</h3><p>離開之後 SANS 回到 Idle，但 SOS 仍然顯示失敗。Idle 不代表清除成功。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b451">Figure 451</a>（451 頁）、§8.1.27.4.3（723–724 頁）、Figure 777（727 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b312">Figure 312</a>（316 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-131">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-133" data-question="133" data-merged=""><h2><span class="qv-number">Q133</span>清除結束時，Host 會怎麼知道？</h2>
<h3>答案</h3><p>controller 會用非同步事件通知，Host 再去讀 Sanitize Status log。事件有三種：清除結束、結束但有非預期的釋放、進入驗證階段。</p>
<h3>原因</h3><p>名稱裡的 Completed 只表示「結束了」，失敗也是用這個事件。結果要看 SOS。</p>
<h3>容易搞混</h3><p>通知只從收到命令的那個 controller 發出。其他 controller 的 Host 不會收到，要自己查 log。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 156（189–190 頁）、§8.1.27.1（712–713 頁）、§8.1.27.4.2（723 頁）、Figure 250（261 頁）、Figure 251（261–262 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-133">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-134" data-question="134" data-merged="135"><span class="qv-anchor" id="q-135"></span><h2><span class="qv-number">Q134 · Q135</span>怎麼只清除一個 namespace？會影響其他的嗎？</h2>
<h3>答案</h3><p>用 Sanitize Namespace 命令，指定一個使用中的 NSID。它只有 Crypto Erase 一種方法，其他 namespace 可以照常讀寫。</p>
<h3>原因</h3><p>範圍較小，所以可以同時清除好幾個，上限寫在 MNSOIP。超過上限會被拒絕。</p>
<h3>容易搞混</h3><p>每個 namespace 都清一遍，不等於清除整個 subsystem。CMB、PMR 這些地方不在範圍內，GDE 也不會變成 1。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.27（452–453 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b454">Figure 454</a>（453 頁）、Figure 770（711–712 頁）、§8.1.27（711 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b312">Figure 312</a>（319 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/format-sanitize.html#q-134">看詳細版的圖表和解說</a></p>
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
