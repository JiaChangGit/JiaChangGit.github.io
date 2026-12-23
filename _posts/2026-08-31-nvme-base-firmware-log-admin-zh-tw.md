---
detail: /DOCS/nvme-spec-report/base-admin-fw-logs/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Base 2.4：Firmware Update 與 LID 03h 驗證"
date: 2026-09-01
description: "從主題主軸到關鍵機制、條件與例子的 NVMe 技術報告。"
lang: zh-Hant-TW
img: posts/2026/dogMC_title.jpg
tags: [NVMe, PCIe, Specification]
category: NVMe
author: Jia-Chang
github: JiaChangGit/JiaChangGit.github.io/tree/main/DOCS/nvme-spec-report
toc: yes
nvme_notes: true
---
[English]({% post_url 2026-08-31-nvme-base-firmware-log-admin-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">廠商出了新韌體，修掉一個會讓 SSD 卡住的問題。你把檔案送進去，工具說成功，重開機後卻發現還是舊版。原因通常是把幾件事當成一件：傳進去、放好、換上，是三個動作，每個都可能單獨成功。這篇照順序講更新韌體的每一步，還有怎麼確認現在執行的是哪一版。</span></p>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>傳進去、放好、換上，是三步</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">每一步有自己的命令和結果。做完一步，不代表下一步也做了。</span></p></article>
<article><span class="axis-number">02</span><h3>裝置有好幾個放韌體的位置</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">新版放進另一個位置，舊版還留著。出問題時有退路。</span></p></article>
<article><span class="axis-number">03</span><h3>要看現在執行的是哪一版</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">位置裡有新版，不等於正在執行新版。要查的是「現在用的是哪個位置」。</span></p></article>
</div>
<div class="overview-connections"><h3>換上新韌體的四步</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">看圖 1。①把映像檔分幾段送給控制器。②請控制器檢查整份，放進一個位置，規格叫 firmware slot。這時執行的還是舊版。③通常要重設控制器，才會換上新版；有的裝置可以不重設就換。④最後查一次版本。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>firmware slot</dt><dd>裝置裡放韌體的位置，最多 7 個，每個放一份。</dd></div></dl>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">新版載入失敗時，控制器必須退回上一個能用的版本，並通知主機。這就是為什麼不要覆蓋正在用的位置：蓋掉了，就少一條退路。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 338" role="img"><title>換上新韌體的四步</title><desc>圖 1　①②做完，新版只是放進 2 號位置，執行的還是舊版。③換上之後才是新版，④再查一次確認。</desc><rect x="6" y="8" width="230" height="60" rx="6" class="v-command"/><text x="121" y="34" text-anchor="middle" font-size="15" font-weight="700">① 分段傳送</text><text x="121" y="55" text-anchor="middle" font-size="13" font-weight="400">控制器先收著</text><path d="M121,68 L121,94" class="v-line"/><path d="M116,87 L121,94 L126,87" class="v-line"/><rect x="6" y="94" width="230" height="60" rx="6" class="v-command"/><text x="121" y="120" text-anchor="middle" font-size="15" font-weight="700">② 放進 2 號位置</text><text x="121" y="141" text-anchor="middle" font-size="13" font-weight="400">檢查過才放</text><path d="M121,154 L121,180" class="v-line"/><path d="M116,173 L121,180 L126,173" class="v-line"/><rect x="6" y="180" width="230" height="60" rx="6" class="v-decision"/><text x="121" y="206" text-anchor="middle" font-size="15" font-weight="700">③ 重設，換上新版</text><text x="121" y="227" text-anchor="middle" font-size="13" font-weight="400">有的裝置不用重設</text><path d="M121,240 L121,266" class="v-line"/><path d="M116,259 L121,266 L126,259" class="v-line"/><rect x="6" y="266" width="230" height="60" rx="6" class="v-success"/><text x="121" y="292" text-anchor="middle" font-size="15" font-weight="700">④ 查現在是哪一版</text><text x="121" y="313" text-anchor="middle" font-size="13" font-weight="400">版本和位置都對</text><rect x="268" y="8" width="146" height="218" rx="6" class="v-object"/><text x="341" y="34" text-anchor="middle" font-size="14" font-weight="700">執行的是舊版</text><text x="341" y="62" text-anchor="middle" font-size="13" font-weight="400">1 號：舊版</text><text x="341" y="86" text-anchor="middle" font-size="13" font-weight="400">2 號：放入新版</text><rect x="268" y="240" width="146" height="86" rx="6" class="v-success"/><text x="341" y="268" text-anchor="middle" font-size="14" font-weight="700">執行的是新版</text><text x="341" y="294" text-anchor="middle" font-size="13" font-weight="400">1 號的舊版還在</text></svg></div><figcaption>圖 1　①②做完，新版只是放進 2 號位置，執行的還是舊版。③換上之後才是新版，④再查一次確認。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-fw-capability-plan"><h2 id="heading-fw-capability-plan"><span class="section-number">01</span> 更新前先問四件事</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">控制器的自我介紹（Identify Controller）說明有幾個位置、每段要多大、要暫停多久，以及影響到哪些控制器。先讀，才知道流程要怎麼走。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Identify Controller</dt><dd>控制器的自我介紹，主機用 Identify 命令讀，上面寫著支援哪些功能。</dd></div></dl>
<!-- claim:BASEFWLOG-CAP-FRMW -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">FRMW 裡有四件事：會不會偵測更新重疊（SMUD）、能不能不重設就換上（FAWR）、這個 domain 有幾個位置（NOFS，1 到 7）、1 號位置是不是只能讀（FFSRO）。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>domain</dt><dd>裝置內部的一個部分，有自己的電源和狀態；多數 SSD 只有一個。</dd></div><div><dt>FFSRO</dt><dd>First Firmware Slot Read Only。1 號位置是不是只能讀。</dd></div><div><dt>FAWR</dt><dd>Firmware Activation Without Reset。能不能不重設就換上新韌體。</dd></div><div><dt>FRMW</dt><dd>Firmware Updates。Identify Controller 裡的一個欄位，說明更新韌體的能力。</dd></div><div><dt>NOFS</dt><dd>Number Of Firmware Slots。有幾個放韌體的位置，1 到 7 個。</dd></div><div><dt>SMUD</dt><dd>Support Multiple Update Detection。會不會發現有兩個更新流程撞在一起。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.14.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.14.1, 文件頁 354, PDF 頁 380</p></details>
<div class="table-wrap"><table><caption>更新前要讀的能力</caption><thead><tr><th scope="col">先問什麼</th><th scope="col">看哪裡</th><th scope="col">影響什麼</th></tr></thead><tbody><tr><td>有幾個位置、1 號能不能寫</td><td>FRMW 的 NOFS、FFSRO</td><td>新版放哪裡</td></tr><tr><td>能不能不重設就換上</td><td>FRMW 的 FAWR</td><td>要不要停機</td></tr><tr><td>每段多大、怎麼對齊</td><td>FWUG</td><td>映像檔怎麼切</td></tr><tr><td>最多要等多久</td><td>MTFA、MPTFAWR</td><td>逾時設多長</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>MPTFAWR</dt><dd>Maximum Processing Time for Firmware Activation Without Reset。不重設就換上新韌體的命令，最多要做多久。</dd></div><div><dt>FWUG</dt><dd>Firmware Update Granularity。分段傳送時，每一段的大小和起點要對齊多少。</dd></div><div><dt>MTFA</dt><dd>Maximum Time for Firmware Activation。換上新韌體時，最多暫停處理命令多久。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">裝置有 3 個位置，1 號只能讀，現在執行的是 2 號。新版就該放 3 號：1 號寫不進去，2 號正在用。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>更新的能力</td><td>FRMW（Firmware Updates）：NOFS（Number Of Firmware Slots）、FFSRO（First Firmware Slot Read Only）、FAWR（Firmware Activation Without Reset）、SMUD（Support Multiple Update Detection）</td><td>Identify Controller</td></tr><tr><td>每段的大小和對齊</td><td>FWUG（Firmware Update Granularity）</td><td>1 是 4 KiB，0 是沒說，FFh 是沒有限制</td></tr><tr><td>時間</td><td>MTFA（Maximum Time for Firmware Activation）、MPTFAWR（Maximum Processing Time for Firmware Activation Without Reset）</td><td>單位是 100 毫秒</td></tr><tr><td>影響的範圍</td><td>domain，MDS（Multi-Domain Subsystem）、DID（Domain Identifier）</td><td>多數 SSD 只有一個</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-fw-download-geometry"><h2 id="heading-fw-download-geometry"><span class="section-number">02</span> 把映像檔分段送進去</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">用 Firmware Image Download 命令，一次送一段。每一段說明兩件事：從哪裡開始（OFST）、多長（NUMD）。兩個都以 4 bytes 為單位。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NUMD</dt><dd>Number of Dwords。這一段有多長，以 4 bytes 為單位，從 0 算起。</dd></div><div><dt>OFST</dt><dd>Offset。這一段從整份映像檔的哪裡開始，以 4 bytes 為單位。</dd></div></dl>
<!-- claim:BASEFWLOG-DOWNLOAD-RANGE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">韌體映像檔可以分段送，而且可以不照順序。主機應該避免範圍重疊，並符合 FWUG。更新開機分割區時，各段必須照順序送。</span></p><details class="source-note"><summary>來源：Base 2.4 §5.2.10</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.10, 文件頁 205-206, PDF 頁 231-232</p></details>
<div class="table-wrap"><table><caption>一段資料的三個欄位</caption><thead><tr><th scope="col">每段要說的事</th><th scope="col">怎麼填</th><th scope="col">容易填錯</th></tr></thead><tbody><tr><td>資料在主機哪裡</td><td>記憶體位址</td><td>命令還沒完成就把緩衝區拿去用</td></tr><tr><td>從哪裡開始</td><td>離映像檔開頭多遠，除以 4</td><td>直接填 bytes</td></tr><tr><td>多長</td><td>長度除以 4 再減 1</td><td>忘記減 1</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">12 KiB 的映像檔，裝置說每段要是 4 KiB 的倍數，就切成三段。三段都成功，才進行下一步。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>傳送的命令</td><td>Firmware Image Download</td><td>可以和其他命令同時進行</td></tr><tr><td>起點、長度</td><td>OFST（Offset）、NUMD（Number of Dwords）</td><td>OFST 直接是 4 bytes 的個數；NUMD 要再減 1</td></tr><tr><td>每段 4 KiB（自己算的例子）</td><td>NUMD=03FFh，OFST（Offset）依序是 0、400h、800h</td><td>4096 除以 4 是 1024，減 1 是 03FFh</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-fw-commit-state"><h2 id="heading-fw-commit-state"><span class="section-number">03</span> 放好，和換上</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">Firmware Commit 命令請控制器檢查剛送來的映像檔，放進一個位置。要不要換上、什麼時候換，由命令裡的 Commit Action（CA）決定。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CA</dt><dd>Commit Action。Firmware Commit 命令要做的動作，例如換掉一塊、改用哪一塊。</dd></div></dl>
<!-- claim:BASEFWLOG-COMMIT-PURPOSE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">Firmware Commit 檢查最後送來的映像檔，放進一個位置，並照 Commit Action 決定只放好、下次重設時換上，還是馬上換上。成功不一定表示已經在執行新版。</span></p><details class="source-note"><summary>來源：Base 2.4 §5.2.9</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.9, 文件頁 202-203, PDF 頁 228-229</p></details>
<div class="table-wrap"><table><caption>Commit Action 的四種選擇</caption><thead><tr><th scope="col">要控制器做什麼</th><th scope="col">結果</th><th scope="col">什麼時候執行新版</th></tr></thead><tbody><tr><td>只放好</td><td>新版在位置裡</td><td>之後再另外下命令</td></tr><tr><td>放好，下次重設時換上</td><td>同上，而且排好了</td><td>重設之後</td></tr><tr><td>換成某個位置裡已有的版本</td><td>沒有放新的</td><td>重設之後</td></tr><tr><td>放好，馬上換上</td><td>命令會等到換完才結束</td><td>成功時就是新版</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">要求馬上換上，得到的結果是「需要重設」。映像檔其實已經放好了，不要再送一次；照結果說的方式重設就好。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>放好和換上的命令</td><td>Firmware Commit</td><td>CA 選動作，FS 選位置（0 讓控制器選）</td></tr><tr><td>四種動作</td><td>CA（Commit Action）：000b、001b、010b、011b</td><td>照上表的順序</td></tr><tr><td>需要重設</td><td>Firmware Activation Requires … Reset</td><td>0Bh 一般重設、10h 整顆、11h 控制器</td></tr><tr><td>撞到別的更新</td><td>MUD（Multiple Update Detected）</td><td>成功或失敗都可能有</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-fw-lid03-proof"><h2 id="heading-fw-lid03-proof"><span class="section-number">04</span> 確認現在執行的是哪一版</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">讀 Firmware Slot Information 這份紀錄（LID 03h）。它列出每個位置裡的版本，也說明現在用哪個位置、下次重設後要用哪個。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>LID 03h</dt><dd>Firmware Slot Information log page 的 identifier 03h。</dd></div><div><dt>LID</dt><dd>Log Page Identifier。紀錄的編號，讀紀錄時用它指定要哪一份。</dd></div></dl>
<!-- claim:BASEFWLOG-LOG-COMMAND -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">讀 LID 03h 不針對 namespace，所以 NSID 必須是 0h。DPTR 用 PRP 指向 512 bytes 的緩衝區。其他欄位：LSP、LSI、LPOL、LPOU、OT、UIDX 都是 0；CSI 對這份紀錄沒有用，控制器會忽略。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div><div><dt>DPTR</dt><dd>Data Pointer。命令裡的欄位，寫著資料在主機記憶體的哪裡。</dd></div><div><dt>LPOL</dt><dd>Log Page Offset Lower。從紀錄的哪裡開始讀，低 32 bits。</dd></div><div><dt>LPOU</dt><dd>Log Page Offset Upper。從紀錄的哪裡開始讀，高 32 bits。</dd></div><div><dt>NSID</dt><dd>Namespace Identifier。namespace 的編號，命令用它說明要找哪一個。</dd></div><div><dt>UIDX</dt><dd>UUID Index。用 UUID 清單裡的第幾個。</dd></div><div><dt>CSI</dt><dd>Command Set Identifier。這個 namespace 用哪一套命令，一般讀寫區塊的那一套是 0。</dd></div><div><dt>LSI</dt><dd>Log Specific Identifier。讀紀錄時另外指定的編號，例如要看哪一個群組。</dd></div><div><dt>LSP</dt><dd>Log Specific Parameter。某些紀錄才用的額外選項。</dd></div><div><dt>PRP</dt><dd>Physical Region Page。說明資料在哪幾頁記憶體的一種寫法。</dd></div><div><dt>OT</dt><dd>Offset Type。上面的起點是幾個 bytes，還是第幾項。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §4.1.1, 5.2.13</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §4.1.1, 5.2.13, 文件頁 140-142, 212-215, PDF 頁 166-168, 238-241</p></details>
<div class="table-wrap"><table><caption>四個線索一起看</caption><thead><tr><th scope="col">想知道</th><th scope="col">看哪裡</th><th scope="col">只看它的話</th></tr></thead><tbody><tr><td>現在用哪個位置（CAFS）</td><td>紀錄的開頭</td><td>還不知道是哪一版</td></tr><tr><td>下次用哪個（NAFS）</td><td>紀錄的開頭</td><td>0 表示控制器沒有說</td></tr><tr><td>每個位置裡是哪一版</td><td>後面的版本清單</td><td>還不知道哪個在用</td></tr><tr><td>現在執行的版本（FR）</td><td>Identify Controller</td><td>可以拿來核對</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>CAFS</dt><dd>Current Active Firmware Slot。現在執行的韌體來自哪個位置。</dd></div><div><dt>NAFS</dt><dd>Next Active Firmware Slot。下次重設之後要用哪個位置，0 表示沒有說。</dd></div><div><dt>FR</dt><dd>Firmware Revision。現在執行的韌體版本。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">2 號位置已經是 3.1 版，但現在用的是 1 號，下次才是 2 號。結論：新版放好了，還沒重設，所以執行的是舊版。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>這份紀錄</td><td>Firmware Slot Information，LID（Log Page Identifier）03h</td><td>固定 512 bytes</td></tr><tr><td>現在、下次</td><td>AFI（Active Firmware Info）裡的 CAFS（Current Active Firmware Slot）、NAFS（Next Active Firmware Slot）</td><td>bits 2:0、bits 6:4</td></tr><tr><td>各位置的版本</td><td>FRS1（Firmware Revision for Slot 1）到 FRS7</td><td>每個 8 bytes 的文字</td></tr><tr><td>讀 512 bytes 的命令（自己算的例子）</td><td>CDW10=007F0003h</td><td>512 除以 4 是 128，減 1 是 007Fh</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><h2>想看規格原文，從哪裡找</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">照這張表找章節。中文詳細版另外逐張解釋了規格裡的圖表。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">要說明的觀念</th><th scope="col">Spec 閱讀位置</th></tr></thead><tbody><tr><td>更新前先問四件事</td><td>Base 2.4 §5.2.14.1</td></tr><tr><td>把映像檔分段送進去</td><td>Base 2.4 §5.2.10 · Base 2.4 §4.1.1, 5.2.10</td></tr><tr><td>放好，和換上</td><td>Base 2.4 §5.2.9</td></tr><tr><td>確認現在執行的是哪一版</td><td>Base 2.4 §4.1.1, 5.2.13 · Base 2.4 §5.2.13 · Base 2.4 §5.2.13.1.4 · Base 2.4 §5.2.14.1</td></tr></tbody></table></div>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-admin-fw-logs/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a></section>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:base-admin-fw-logs-download-activate -->
<details class="review-question" id="qa-base-admin-fw-logs-download-activate"><summary>1. 映像檔都傳完了，裝置就在執行新韌體了嗎？</summary>
<div data-qa-answer="base-admin-fw-logs-download-activate"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">還沒有。傳完只是控制器收到了；要用 Firmware Commit 放進位置，再換上，通常還要重設。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.10, 文件頁 205-206, PDF 頁 231-232</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.9, 文件頁 202-203, PDF 頁 228-229</p>
</details></details>
<!-- qa:base-admin-fw-logs-download-units -->
<details class="review-question" id="qa-base-admin-fw-logs-download-units"><summary>2. 這一段的長度填 255、起點填 256，實際是多少 bytes？</summary>
<div data-qa-answer="base-admin-fw-logs-download-units"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="06.02">06.02.</span><span class="paragraph-text">長度從 0 算起，255 代表 256 個 4 bytes，也就是 1,024 bytes。起點直接是個數，256 個 4 bytes，也是 1,024 bytes。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §4.1.1, 5.2.10, 文件頁 140-142, 205-206, PDF 頁 166-168, 231-232</p>
</details></details>
<!-- qa:base-admin-fw-logs-slot-version -->
<details class="review-question" id="qa-base-admin-fw-logs-slot-version"><summary>3. 2 號位置裡是新版本，能說新版正在執行嗎？</summary>
<div data-qa-answer="base-admin-fw-logs-slot-version"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="06.03">06.03.</span><span class="paragraph-text">不能。還要看現在用的是哪個位置。如果現在用的是 1 號，新版只是放著。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.4, 文件頁 226, PDF 頁 252</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.4, 文件頁 226, PDF 頁 252</p>
</details></details>
<!-- qa:base-admin-fw-logs-firmware-domain -->
<details class="review-question" id="qa-base-admin-fw-logs-firmware-domain"><summary>4. 只對一個控制器更新韌體，其他控制器會受影響嗎？</summary>
<div data-qa-answer="base-admin-fw-logs-firmware-domain"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="06.04">06.04.</span><span class="paragraph-text">會。同一個 domain 的控制器共用放韌體的位置，會一起換成新版。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.9, 文件頁 202, PDF 頁 228</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p><p>NVM Express NVMe over PCIe Transport Specification, Revision 1.4</p></details></footer>
</div>
