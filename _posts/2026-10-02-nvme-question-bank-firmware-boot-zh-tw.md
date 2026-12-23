---
layout: post
title: "NVMe 自問自答題庫 · 韌體更新與 Boot Partition"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/firmware-boot/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/firmware-boot.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/firmware-boot.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/firmware-boot/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">更新韌體的流程是：下載、Commit、啟用，三步都可能在現場出狀況。這一冊從回報的現象開始，說明要看 slot 的哪些資訊、下載的片段有哪些規則、Commit 的動作怎麼選，以及斷電或載入失敗之後裝置會怎樣。最後兩題談 Boot Partition，它和 controller 的韌體用同一組命令更新，但用途不同。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-136"><span class="qv-number">Q136</span>更新之前，怎麼知道有幾個 slot、哪個可以寫、現在用哪一個？</a></li>
<li><a href="#q-137"><span class="qv-number">Q137</span>下載分成好幾段，漏了一段或重疊會怎樣？</a></li>
<li><a href="#q-139"><span class="qv-number">Q139</span>Firmware Commit 的動作怎麼選？馬上啟用和等重設差在哪？</a></li>
<li><a href="#q-144"><span class="qv-number">Q144</span>Firmware Commit 已經回報成功，版本為什麼還是舊的？</a></li>
<li><a href="#q-142"><span class="qv-number">Q142</span>更新到一半斷電，或新韌體載入失敗，裝置會怎樣？</a></li>
<li><a href="#q-141"><span class="qv-number">Q141</span>不重設就啟用時，Host 會看到什麼？之後要重新查什麼？</a></li>
<li><a href="#q-146"><span class="qv-number">Q146</span>Boot Partition 是什麼？和韌體更新有什麼不同？</a></li>
<li><a href="#q-147"><span class="qv-number">Q147</span>更新 Boot Partition 時，怎麼避免開不了機？</a></li>
</ol></nav>
<article class="qv-question" id="q-136" data-question="136" data-merged=""><h2><span class="qv-number">Q136</span>更新之前，怎麼知道有幾個 slot、哪個可以寫、現在用哪一個？</h2>
<h3>答案</h3><p>slot 的數量和 slot 1 能不能寫，看 Identify Controller 的 FRMW。現在用哪個 slot、下次重設要用哪個，看 Firmware Slot Information log 的 CAFS 和 NAFS。</p>
<h3>原因</h3><p>能力是 controller 的固定資訊，所以放在 Identify；用到哪裡是會變的狀態，所以放在 log。</p>
<h3>容易搞混</h3><p>FR 只說正在執行的版本，不說每個 slot 放了什麼。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（354 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b215">Figure 215</a>（226 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b215">Figure 215</a>（226 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b187">Figure 187</a>（203 頁）、Figure 189（204 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-136">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-137" data-question="137" data-merged="138"><span class="qv-anchor" id="q-138"></span><h2><span class="qv-number">Q137 · Q138</span>下載分成好幾段，漏了一段或重疊會怎樣？</h2>
<h3>答案</h3><p>每一段用 OFST 和 NUMD 說明自己在 image 的哪個範圍。各段可以不照順序送，但從頭開始的那一段，offset 必須是 0。Host 應該避免範圍重疊，也應該符合 FWUG。</p>
<h3>原因</h3><p>Download 只負責把片段放進去，整份完不完整，要到 Commit 才驗證。缺口、重疊、不從 0 開始，都會讓 image 被視為無效。</p>
<h3>容易搞混</h3><p>下載被中止是「可以」，不是一定：重疊時可以回 Overlapping Range，不符合 FWUG 時可以回 Invalid Field in Command。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b191">Figure 191</a>（205–206 頁）、Figure 193（205–206 頁）、§3.11（135 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（359 頁）、Figure 189（204 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-137">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-139" data-question="139" data-merged="140"><span class="qv-anchor" id="q-140"></span><h2><span class="qv-number">Q139 · Q140</span>Firmware Commit 的動作怎麼選？馬上啟用和等重設差在哪？</h2>
<h3>答案</h3><p>Firmware 有四種動作：只存進 slot；存好，下次重設啟用；啟用 slot 裡原有的 image，也是下次重設；存好並馬上啟用。</p>
<h3>原因</h3><p>馬上啟用時，Commit 要等啟用結束才完成。等重設的做法，Commit 成功之後，任何一種 Controller Level Reset 都會啟用，除非 Status 另有要求。</p>
<h3>容易搞混</h3><p>馬上啟用不一定成功。FAWR 是 0 的 controller 要重設才能換韌體，成功時 image 也可能只是存好了。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b187">Figure 187</a>（203 頁）、Figure 189（204–205 頁）、§3.11（136–137 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（354 頁）、§5.2.9（204 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-139">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-144" data-question="144" data-merged="305"><h2><span class="qv-number">Q144 · Q305</span>Firmware Commit 已經回報成功，版本為什麼還是舊的？</h2>
<h3>答案</h3><p>先查 Commit 用的動作，只存不啟用的，版本一定不會變。再讀 Firmware Slot Information log 的 NAFS，非 0 表示有 slot 在等下一次重設。</p>
<h3>原因</h3><p>接著看那筆 Commit 的 Status。要求 Conventional Reset 或 NVM Subsystem Reset 的，做比較輕的重設不會啟用；要求 Controller Level Reset 的，下一次 Controller Level Reset 就會啟用。</p>
<h3>容易搞混</h3><p>最後才考慮載入失敗。新 image 載入失敗，controller 會退回舊的，並用 Firmware Image Load Error 回報。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b187">Figure 187</a>（203 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b215">Figure 215</a>（226 頁）、Figure 189（204 頁）、§3.11（137 頁）、Figure 153（185 頁）、§3.11（137 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-144">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-142" data-question="142" data-merged="143"><span class="qv-anchor" id="q-143"></span><h2><span class="qv-number">Q142 · Q143</span>更新到一半斷電，或新韌體載入失敗，裝置會怎樣？</h2>
<h3>答案</h3><p>下載到一半、Commit 還沒完成就發生重設，下載的片段會全部丟棄，要重新下載。載入失敗時，controller 必須退回最近啟用的 slot，或唯讀的基準韌體（如果有），並用 Firmware Image Load Error 回報。</p>
<h3>原因</h3><p>Commit 送出之後、完成之前進入 D3cold，controller 可以用原本的版本，也可以用新啟用的版本。</p>
<h3>容易搞混</h3><p>規格寫的是重設，沒有寫斷電會不會留下片段。</p>
<p class="qv-source">答案來自：Base 2.4 §3.11（137 頁）、§3.11（137 頁）、§3.11（137 頁）、Figure 153（185 頁）、§5.2.10（205–206 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-142">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-141" data-question="141" data-merged="145"><span class="qv-anchor" id="q-145"></span><h2><span class="qv-number">Q141 · Q145</span>不重設就啟用時，Host 會看到什麼？之後要重新查什麼？</h2>
<h3>答案</h3><p>Commit 會一直進行到啟用結束。controller 開始啟用時，如果有開啟 Firmware Activation Notices，受影響的 controller 會送 Firmware Activation Starting。這段時間 controller 暫停處理命令，CSTS.PP 是 1。</p>
<h3>原因</h3><p>暫停的時間有上限，MTFA 就是這個上限，超過的啟用不會做。</p>
<h3>容易搞混</h3><p>事件說的是「開始」，不是成功。</p>
<p class="qv-source">答案來自：Base 2.4 §3.11（136 頁）、Figure 155（186 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（64 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（357 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（364 頁）、Figure 474（468 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-141">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-146" data-question="146" data-merged="148"><span class="qv-anchor" id="q-148"></span><h2><span class="qv-number">Q146 · Q148</span>Boot Partition 是什麼？和韌體更新有什麼不同？</h2>
<h3>答案</h3><p>Boot Partition 是一塊選配的儲存區，Host 不用建立 queue、也不用啟用 controller，就能讀出來，用來放開機最早期要載入的程式。有支援的 controller 有兩個大小相同的 Boot Partition。</p>
<h3>原因</h3><p>它和韌體更新用同一組命令，但放的東西不同：韌體由 controller 自己執行，Boot Partition 的內容是給 Host 讀的。</p>
<h3>容易搞混</h3><p>韌體更新不會改動 Boot Partition。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.3（586 頁）、§8.1.3（587 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（56 頁）、Figure 49（69 頁）、§5.2.10（205 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b187">Figure 187</a>（203 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-146">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-147" data-question="147" data-merged=""><h2><span class="qv-number">Q147</span>更新 Boot Partition 時，怎麼避免開不了機？</h2>
<h3>答案</h3><p>用兩個 Boot Partition 輪流：寫其中一個，讀回驗證，確認沒問題，再用 Commit 標記成 active。建議驗證之後才標記。</p>
<h3>原因</h3><p>原因在於中途出錯，內容可能是舊的、新的，或兩者混合。active 那一個不動，開機就還有一份可用。</p>
<h3>容易搞混</h3><p>寫入有保護：要先解鎖才能寫，寫完要再鎖回去。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.3（587–588 頁）、§8.1.3（588 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b187">Figure 187</a>（203 頁）、Figure 681（590 頁）、Figure 189（205 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（348 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/firmware-boot.html#q-147">看詳細版的圖表和解說</a></p>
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
